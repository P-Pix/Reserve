#include "reserve/planner.hpp"

#include <iostream>
#include <string>

namespace {

bool read_scenario(reserve::Scenario& scenario) {
    std::string version;
    int periods = 0;
    int items = 0;
    if (!(std::cin >> version >> periods >> items >> scenario.initial_cash) ||
        (version != "R1" && version != "R2") || periods < 1 || periods > 14 || items < 1 || items > 6) {
        return false;
    }
    scenario.credits.resize(periods);
    for (auto& value : scenario.credits) {
        if (!(std::cin >> value)) {
            return false;
        }
    }
    scenario.items.resize(items);
    for (auto& item : scenario.items) {
        int count = 0;
        if (!(std::cin >> item.initial_stock >> item.capacity >> count) ||
            count < 1 || count > 3) {
            return false;
        }
        if (version == "R2" && !(std::cin >> item.minimum_final_stock)) {
            return false;
        }

        item.packs.resize(count);
        for (auto& pack : item.packs) {
            if (!(std::cin >> pack.quantity >> pack.price)) {
                return false;
            }

            if (version == "R2") {
                pack.period_prices.resize(periods);

                for (auto& price : pack.period_prices) {
                    if (!(std::cin >> price)) {
                        return false;
                    }
                }
            }
        }
        item.demand.resize(periods);
        for (int& demand : item.demand) {
            if (!(std::cin >> demand)) {
                return false;
            }
        }
    }
    std::string extra;
    return !(std::cin >> extra);
}

void print_vector(const std::vector<int>& values) {
    std::cout << '[';
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i) {
            std::cout << ',';
        }
        std::cout << values[i];
    }
    std::cout << ']';
}

const char* status_name(reserve::Status status) {
    switch (status) {
        case reserve::Status::optimal: return "optimal";
        case reserve::Status::infeasible: return "infeasible";
        case reserve::Status::limit: return "limit";
        case reserve::Status::invalid: return "invalid";
    }
    return "invalid";
}

void print_result(const reserve::Result& result) {
    std::cout << "{\"status\":\"" << status_name(result.status) << "\""
              << ",\"failed_period\":" << result.failed_period
              << ",\"total_cost_cents\":";
    if (result.status == reserve::Status::optimal) {
        std::cout << result.cost;
    } else {
        std::cout << "null";
    }
    std::cout << ",\"periods\":[";
    for (std::size_t p = 0; p < result.periods.size(); ++p) {
        if (p) {
            std::cout << ',';
        }
        const auto& period = result.periods[p];
        std::cout << "{\"period\":" << p + 1 << ",\"cost_cents\":" << period.cost
                  << ",\"cash_cents\":" << period.remaining_cash << ",\"stock\":";
        print_vector(period.stock);
        std::cout << ",\"purchases\":[";
        for (std::size_t i = 0; i < period.purchases.size(); ++i) {
            if (i) {
                std::cout << ',';
            }
            print_vector(period.purchases[i]);
        }
        std::cout << "]}";
    }
    std::cout << "]}\n";
}

} // namespace

int main() {
    reserve::Scenario scenario;
    if (!read_scenario(scenario)) {
        print_result({reserve::Status::invalid, 0, 0, {}});
        return 2;
    }
    const auto result = reserve::solve(scenario);
    print_result(result);
    return result.status == reserve::Status::invalid ? 2 : 0;
}
