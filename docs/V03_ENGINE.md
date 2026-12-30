# V0.3 — Planning contract

## Domain rules

All money is integer cents and all quantities are integer units. Periods are ordered. Credits arrive before purchases; purchases occur before consumption. The stock before consumption cannot exceed capacity. The closing stock cannot be negative. The last closing stock must additionally satisfy the user's minimum. The demand is immutable. No price is inferred from a retailer, no guarantee of future availability.

## Additive API v1 fields

| Field | Type | Default / semantics |
|---|---|---|
| `Scenario.period_dates` | array of ISO YYYY-MM-DD strings or null | absent/null: numbered periods. If present, one strictly increasing civil date per period. Dates label periods; unequal date intervals do not scale demand. |
| `Item.minimum_final_stock` | strict integer 0..capacity | 0 when absent; extra stock required after the last consumption |
| `Pack.period_prices_cents` | array of strict positive integers (1..1,000,000) or null entries, or null array | absent/null array: `price_cents` in every period. Array: exactly one value per period, null entry means the pack cannot be bought then. Zero is rejected as a JSON price. |

Existing JSON inputs remain accepted without a database migration. Saved JSON is serialized with `exclude_unset=True` so omitted fields remain omitted. Response shape and paths are unchanged. Update the frontend and backend together: an older frontend cannot accurately render extended scenarios with variable prices. Do not downgrade while using extended scenarios without a backup and explicit conversion. The comparison checks the calendar, declared needs, initial stock, minimum final stock and achieved closing stocks. It reports simulated differences, not causal savings.

## Native protocol R2

```text
R2 periods items initial_cash_cents
credit_1 ... credit_n
initial_stock capacity pack_count minimum_final_stock
quantity regular_price price_1 ... price_n
... (one line per pack)
demand_1 ... demand_n
... (one block per item)
```

Each R2 pack has an explicit per-period price; zero is the native sentinel for unavailable (not a free product). R1 remains readable with the original fixed price and zero final minimum. The API expands a missing price schedule to the regular price before passing it to R2. Failed period is 1-based when the search exhausts feasible states; the last period may fail due to the extra final stock constraint. `limit` is not a proof of infeasibility.

## Exact bounded algorithm

For each product and period, compute the minimum cost of buying an exact quantity q between 0 and capacity. The recurrence takes a reachable predecessor q minus the pack size and adds the available pack price. A positive pack size makes the table acyclic. Every optimal multiset of packs has a predecessor of this kind. Given the same bought quantity, stock and period, a cheaper combination dominates a costlier one because it leaves identical stock and more cash; the model has no pack-count restrictions or other pack-specific future effects.

The global DP retains the minimum cumulative spent amount for each vector of closing stocks. For the last period the reachable quantity must also cover the minimum final stock. Trace backpointers reconstruct purchases. Bounds on states and search steps remain 25,000 and 1,000,000 respectively; the API additionally limits concurrent calls and has an eight-second timeout. Ties are not guaranteed to preserve the same pack mix or final stock as a prior version. No partial plan is certified as optimal after limits.

The comparison implementation in `scripts/benchmark_engine.py` builds a separate integer linear formulation with cumulative spend, consumption and capacity constraints (SciPy/HiGHS, optional research dependency only). It checks rounded integral solutions against constraints and compares objective/status. No MILP backend is deployed in V0.3. Five cases do not establish that one solver is globally better. More representative data and a hard-case policy are needed.

## Demo

`examples/promotion.json`: 3.00 EUR now, 2.00 EUR in the next period, two units needed each period, two required at the end. Four-pack costs 2.50 EUR only in period 1 and is unavailable in period 2; two-pack costs 2.00 EUR. Exact plan: buy the four-pack in period 1, then two-pack in period 2. Cost 4.50 EUR, remaining cash 0.50 EUR, closing stock 2. These are fictitious prices, not savings evidence.
