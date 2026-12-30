#pragma once

#include <cstdint>
#include <vector>

namespace reserve {

using Money = std::int64_t;

struct Pack {
    int quantity;
    Money price;
    std::vector<Money> period_prices;
};

struct Item {
    int initial_stock;
    int capacity;
    int minimum_final_stock = 0;
    std::vector<Pack> packs;
    std::vector<int> demand;
};

struct Scenario {
    Money initial_cash;
    std::vector<Money> credits;
    std::vector<Item> items;
};

enum class Status { optimal, infeasible, limit, invalid };

struct Period {
    Money cost;
    Money remaining_cash;
    std::vector<std::vector<int>> purchases;
    std::vector<int> stock;
};

struct Result {
    Status status;
    Money cost;
    int failed_period;
    std::vector<Period> periods;
};

Result solve(const Scenario& scenario);
bool valid(const Scenario& scenario);

} // namespace reserve
