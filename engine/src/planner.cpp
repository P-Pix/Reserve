#include "reserve/planner.hpp"

#include <algorithm>
#include <cstddef>
#include <optional>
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

// For each possible total quantity, keep the cheapest combination of packs.
// This table depends on the item and period, not on the household state.
using QuantityTable = std::vector<std::optional<Choice>>;

QuantityTable build_quantity_table(const Item& item, std::size_t period) {
    QuantityTable table(item.capacity + 1);
    table[0] = Choice{0, 0, std::vector<int>(item.packs.size(), 0)};

    for (int quantity = 1; quantity <= item.capacity; ++quantity) {
        for (std::size_t i = 0; i < item.packs.size(); ++i) {
            const Pack& pack = item.packs[i];
            const Money price = pack.period_prices.empty()
                ? pack.price
                : pack.period_prices[period];

            // Zero in the native R2 schedule means unavailable.
            if (price == 0 || quantity < pack.quantity) {
                continue;
            }

            const auto& previous = table[quantity - pack.quantity];

            if (!previous) {
                continue;
            }

            const Money cost = previous->cost + price;

            if (table[quantity] && table[quantity]->cost <= cost) {
                continue;
            }

            Choice choice = *previous;
            choice.cost = cost;
            ++choice.counts[i];
            table[quantity] = std::move(choice);
        }
    }

    return table;
}

std::vector<Choice> choices(
    const Item& item,
    const QuantityTable& table,
    int stock,
    std::size_t period,
    bool last_period,
    Money budget,
    std::size_t& steps,
    bool& limited
) {
    std::vector<Choice> result;
    const int minimum = last_period ? item.minimum_final_stock : 0;
    const int demand = item.demand[period];
    const int first = std::max(0, demand + minimum - stock);

    for (int quantity = first; quantity <= item.capacity - stock; ++quantity) {
        if (++steps > MAX_STEPS) {
            limited = true;
            break;
        }

        if (!table[quantity] || table[quantity]->cost > budget) {
            continue;
        }

        Choice choice = *table[quantity];
        choice.stock = stock + quantity - demand;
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
            item.initial_stock > item.capacity || item.minimum_final_stock < 0 ||
            item.minimum_final_stock > item.capacity || item.packs.empty() ||
            item.packs.size() > 3 || item.demand.size() != scenario.credits.size()) {
            return false;
        }
        for (const Pack& pack : item.packs) {
            if (pack.quantity < 1 || pack.quantity > item.capacity ||
                pack.price < 1 || pack.price > MAX_MONEY) {
                return false;
            }

            if (!pack.period_prices.empty() && pack.period_prices.size() != scenario.credits.size()) {
                return false;
            }

            for (Money price : pack.period_prices) {
                if (price < 0 || price > MAX_MONEY) {
                    return false;
                }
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
        std::vector<QuantityTable> tables;
        const bool last_period = p + 1 == scenario.credits.size();

        for (const Item& item : scenario.items) {
            tables.push_back(build_quantity_table(item, p));
        }

        for (const auto& [stock, state] : states) {
            const Money budget = available - state.spent;
            std::vector<std::vector<Choice>> options;
            for (std::size_t i = 0; i < scenario.items.size(); ++i) {
                options.push_back(choices(
                    scenario.items[i],
                    tables[i],
                    stock[i],
                    p,
                    last_period,
                    budget,
                    steps,
                    limited
                ));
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
