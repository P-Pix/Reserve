#include "reserve/planner.hpp"

#include <algorithm>
#include <cstddef>
#include <functional>
#include <map>
#include <memory>
#include <utility>

namespace reserve {
namespace {

constexpr std::size_t MAX_STATES = 25'000;
constexpr std::size_t MAX_STEPS = 1'000'000;
constexpr Money MAX_MONEY = 1'000'000;

struct Trace {
    Period period;
    std::shared_ptr<const Trace> previous;
};

struct State {
    Money spent;
    std::shared_ptr<const Trace> trace;
};

struct Choice {
    int stock;
    Money cost;
    std::vector<int> counts;
};

// For this stock and period, enumerate each reachable closing stock at
// its cheapest price. Buying more than capacity permits is impossible.
std::vector<Choice> choices(const Item& item, int stock, int demand,
                            Money budget, std::size_t& steps, bool& limited) {
    std::map<int, Choice> cheapest;
    std::vector<int> counts(item.packs.size(), 0);

    const auto visit = [&](auto&& self, std::size_t i, int quantity,
                           Money cost) -> void {
        if (limited) {
            return;
        }
        if (++steps > MAX_STEPS) {
            limited = true;
            return;
        }
        if (i == item.packs.size()) {
            const int closing = stock + quantity - demand;
            if (closing < 0) {
                return;
            }
            auto it = cheapest.find(closing);
            if (it == cheapest.end() || cost < it->second.cost) {
                cheapest.insert_or_assign(closing, Choice{closing, cost, counts});
            }
            return;
        }
        const Pack& pack = item.packs[i];
        const int max_by_space = (item.capacity - stock - quantity) / pack.quantity;
        const Money max_by_cash = (budget - cost) / pack.price;
        const int max_count = static_cast<int>(std::min<Money>(max_by_space, max_by_cash));
        for (int count = 0; count <= max_count && !limited; ++count) {
            counts[i] = count;
            self(self, i + 1, quantity + count * pack.quantity, cost + count * pack.price);
        }
    };
    visit(visit, 0, 0, 0);

    std::vector<Choice> result;
    for (auto& [closing, choice] : cheapest) {
        (void)closing;
        result.push_back(std::move(choice));
    }
    return result;
}

} // namespace

bool valid(const Scenario& scenario) {
    if (scenario.initial_cash < 0 || scenario.initial_cash > MAX_MONEY ||
        scenario.credits.empty() || scenario.credits.size() > 14 ||
        scenario.items.empty() || scenario.items.size() > 6) {
        return false;
    }
    for (Money credit : scenario.credits) {
        if (credit < 0 || credit > MAX_MONEY) {
            return false;
        }
    }
    for (const Item& item : scenario.items) {
        if (item.capacity < 1 || item.capacity > 60 || item.initial_stock < 0 ||
            item.initial_stock > item.capacity || item.packs.empty() ||
            item.packs.size() > 3 || item.demand.size() != scenario.credits.size()) {
            return false;
        }
        for (const Pack& pack : item.packs) {
            if (pack.quantity < 1 || pack.quantity > item.capacity ||
                pack.price < 1 || pack.price > MAX_MONEY) {
                return false;
            }
        }
        for (int demand : item.demand) {
            if (demand < 0 || demand > item.capacity) {
                return false;
            }
        }
    }
    return true;
}

Result solve(const Scenario& scenario) {
    if (!valid(scenario)) {
        return {Status::invalid, 0, 0, {}};
    }

    std::vector<int> initial;
    for (const Item& item : scenario.items) {
        initial.push_back(item.initial_stock);
    }
    std::map<std::vector<int>, State> states;
    states.emplace(initial, State{0, {}});
    Money available = scenario.initial_cash;
    std::size_t steps = 0;
    bool limited = false;

    for (std::size_t p = 0; p < scenario.credits.size(); ++p) {
        available += scenario.credits[p];
        std::map<std::vector<int>, State> next;
        for (const auto& [stock, state] : states) {
            const Money budget = available - state.spent;
            std::vector<std::vector<Choice>> options;
            for (std::size_t i = 0; i < scenario.items.size(); ++i) {
                options.push_back(choices(scenario.items[i], stock[i],
                                         scenario.items[i].demand[p], budget,
                                         steps, limited));
                if (limited) {
                    break;
                }
            }
            if (limited) {
                return {Status::limit, 0, static_cast<int>(p + 1), {}};
            }

            std::vector<int> closing(stock.size());
            std::vector<std::vector<int>> purchases(stock.size());
            const auto combine = [&](auto&& self, std::size_t i, Money cost) -> void {
                if (limited) {
                    return;
                }
                if (++steps > MAX_STEPS) {
                    limited = true;
                    return;
                }
                if (i == stock.size()) {
                    const Money spent = state.spent + cost;
                    const auto previous = next.find(closing);
                    if (previous != next.end() && previous->second.spent <= spent) {
                        return;
                    }
                    if (previous == next.end() && next.size() >= MAX_STATES) {
                        limited = true;
                        return;
                    }
                    auto trace = std::make_shared<Trace>(Trace{
                        Period{cost, available - spent, purchases, closing},
                        state.trace
                    });

                    next.insert_or_assign(closing, State{spent, std::move(trace)});
                    return;
                }
                for (const Choice& choice : options[i]) {
                    if (choice.cost <= budget - cost) {
                        closing[i] = choice.stock;
                        purchases[i] = choice.counts;
                        self(self, i + 1, cost + choice.cost);
                    }
                    if (limited) {
                        return;
                    }
                }
            };
            combine(combine, 0, 0);
            if (limited) {
                return {Status::limit, 0, static_cast<int>(p + 1), {}};
            }
        }
        if (next.empty()) {
            return {Status::infeasible, 0, static_cast<int>(p + 1), {}};
        }
        states = std::move(next);
    }

    const auto best = std::min_element(states.begin(), states.end(),
        [](const auto& a, const auto& b) { return a.second.spent < b.second.spent; });
    std::vector<Period> history;

    for (auto trace = best->second.trace; trace; trace = trace->previous) {
        history.push_back(trace->period);
    }

    std::reverse(history.begin(), history.end());

    return {Status::optimal, best->second.spent, 0, std::move(history)};
}

} // namespace reserve
