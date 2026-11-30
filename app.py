"""
OptiFolio - a small portfolio selection project for learning DAA.

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""

from time import perf_counter
import math


SAMPLE_ASSETS = [
    # Hypothetical teaching data chosen to show that Greedy can be suboptimal.
    {"Asset": "NVIDIA", "Expected return (%)": 23.0, "Risk cost": 9},
    {"Asset": "Microsoft", "Expected return (%)": 22.0, "Risk cost": 4},
    {"Asset": "Apple", "Expected return (%)": 16.0, "Risk cost": 9},
    {"Asset": "Amazon", "Expected return (%)": 22.0, "Risk cost": 11},
    {"Asset": "Google", "Expected return (%)": 14.0, "Risk cost": 5},
    {"Asset": "Tesla", "Expected return (%)": 29.0, "Risk cost": 11},
    {"Asset": "Infosys", "Expected return (%)": 22.0, "Risk cost": 11},
    {"Asset": "TCS", "Expected return (%)": 27.0, "Risk cost": 11},
]

def _result(assets, chosen_indices, elapsed, explored):
    chosen = [assets[i] for i in chosen_indices]
    return {
        "selected": [asset["Asset"] for asset in chosen],
        "return": round(sum(asset["Expected return (%)"] for asset in chosen), 4),
        "risk": sum(int(asset["Risk cost"]) for asset in chosen),
        "time_ms": elapsed * 1000,
        "states": explored,
    }


def dynamic_programming(assets, budget):
    """0/1 knapsack using a table of the best return for each risk budget."""
    start = perf_counter()
    dp = [(0.0, []) for _ in range(budget + 1)]
    explored = 0

    for index, asset in enumerate(assets):
        cost = int(asset["Risk cost"])
        value = float(asset["Expected return (%)"])
        for remaining in range(budget, cost - 1, -1):
            explored += 1
            previous_value, previous_items = dp[remaining - cost]
            candidate = previous_value + value
            if candidate > dp[remaining][0]:
                dp[remaining] = (candidate, previous_items + [index])

    best_value, best_items = max(dp, key=lambda item: item[0])
    return _result(assets, best_items, perf_counter() - start, explored)


def greedy(assets, budget):
    """Choose assets by highest expected return per unit of risk."""
    start = perf_counter()
    order = sorted(
        range(len(assets)),
        key=lambda i: (
            float(assets[i]["Expected return (%)"]) / max(1, int(assets[i]["Risk cost"])),
            float(assets[i]["Expected return (%)"]),
        ),
        reverse=True,
    )
    chosen = []
    used_risk = 0
    explored = 0

    for index in order:
        explored += 1
        asset = assets[index]
        cost = int(asset["Risk cost"])
        if float(asset["Expected return (%)"]) > 0 and used_risk + cost <= budget:
            chosen.append(index)
            used_risk += cost

    return _result(assets, chosen, perf_counter() - start, explored)


def backtracking(assets, budget):
    """Try every include/exclude combination and keep the best valid one."""
    start = perf_counter()
    best_value = 0.0
    best_items = []
    explored = 0

    def search(index, used_risk, total_return, chosen):
        nonlocal best_value, best_items, explored
        explored += 1

        if used_risk > budget:
            return
        if index == len(assets):
            if total_return > best_value:
                best_value = total_return
                best_items = chosen[:]
            return

        # Option 1: do not select this asset.
        search(index + 1, used_risk, total_return, chosen)

        # Option 2: select this asset if it fits the budget.
        asset = assets[index]
        value = float(asset["Expected return (%)"])
        cost = int(asset["Risk cost"])
        if value > 0 and used_risk + cost <= budget:
            chosen.append(index)
            search(index + 1, used_risk + cost, total_return + value, chosen)
            chosen.pop()

    search(0, 0, 0.0, [])
    return _result(assets, best_items, perf_counter() - start, explored)


def branch_and_bound(assets, budget):
    """Use a fractional-knapsack upper bound to skip unpromising branches."""
    start = perf_counter()
    order = sorted(
        range(len(assets)),
        key=lambda i: (
            float(assets[i]["Expected return (%)"]) / max(1, int(assets[i]["Risk cost"])),
            float(assets[i]["Expected return (%)"]),
        ),
        reverse=True,
    )
    best_value = 0.0
    best_items = []
    explored = 0

    def upper_bound(position, used_risk, current_return):
        remaining = budget - used_risk
        bound = current_return

        for offset in range(position, len(order)):
            asset = assets[order[offset]]
            value = max(0.0, float(asset["Expected return (%)"]))
            cost = int(asset["Risk cost"])

            if cost == 0:
                bound += value
            elif cost <= remaining:
                bound += value
                remaining -= cost
            else:
                bound += value * (remaining / cost)
                remaining = 0

        return bound

    def search(position, used_risk, total_return, chosen):
        nonlocal best_value, best_items, explored
        explored += 1

        if used_risk > budget:
            return
        if position == len(order):
            if total_return > best_value:
                best_value = total_return
                best_items = chosen[:]
            return

        if upper_bound(position, used_risk, total_return) <= best_value:
            return

        asset_index = order[position]
        asset = assets[asset_index]
        value = float(asset["Expected return (%)"])
        cost = int(asset["Risk cost"])

        # Explore selecting the asset first to find a good solution early.
        if value > 0 and used_risk + cost <= budget:
            chosen.append(asset_index)
            search(position + 1, used_risk + cost, total_return + value, chosen)
            chosen.pop()

        # Also explore the option of leaving it out.
        search(position + 1, used_risk, total_return, chosen)

    search(0, 0, 0.0, [])
    return _result(assets, best_items, perf_counter() - start, explored)


def run_app():
    import pandas as pd
    import streamlit as st

    st.set_page_config(page_title="OptiFolio", page_icon="📊", layout="wide")
    st.title("📊 OptiFolio")
    st.caption("A learning project that compares four DAA techniques on a portfolio-selection problem. Sample figures are hypothetical.")

    with st.sidebar:
        st.header("How it works")
        st.write("Choose assets and set the maximum risk you are willing to take. OptiFolio compares four algorithms solving the same 0/1 knapsack problem.")
        st.info("This is an educational algorithm demo. Returns and risk values are sample inputs, not investment advice.")

    st.subheader("1. Choose your assets")
    st.write("Edit the sample values below or add your own assets. Return is entered as a percentage; risk is a whole-number cost.")
    edited = st.data_editor(
        pd.DataFrame(SAMPLE_ASSETS),
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Asset": st.column_config.TextColumn("Asset name", required=True),
            "Expected return (%)": st.column_config.NumberColumn("Expected return (%)", min_value=-100.0, max_value=1000.0, step=0.5, format="%.2f"),
            "Risk cost": st.column_config.NumberColumn("Risk cost", min_value=0, max_value=10000, step=1, format="%d"),
        },
    )

    st.subheader("2. Set your risk budget")
    budget = st.number_input("Maximum total risk", min_value=0, max_value=10000, value=15, step=1)

    if st.button("Compare algorithms", type="primary", use_container_width=True):
        assets = []
        errors = []
        for row_number, row in edited.iterrows():
            name = str(row.get("Asset", "")).strip()
            try:
                value = float(row["Expected return (%)"])
                raw_risk = float(row["Risk cost"])
                if not name:
                    errors.append(f"Row {row_number + 1}: asset name is required.")
                elif not math.isfinite(value) or not math.isfinite(raw_risk) or raw_risk < 0 or not raw_risk.is_integer():
                    errors.append(f"Row {row_number + 1}: enter a finite return and a non-negative whole-number risk.")
                else:
                    assets.append({"Asset": name, "Expected return (%)": value, "Risk cost": int(raw_risk)})
            except (TypeError, ValueError, KeyError):
                errors.append(f"Row {row_number + 1}: enter a valid return and whole-number risk.")

        if errors:
            for error in errors:
                st.error(error)
        elif not assets:
            st.warning("Add at least one valid asset.")
        elif len(assets) > 18:
            st.error("Use 18 assets or fewer so Backtracking and Branch & Bound finish quickly.")
        elif budget > 2000:
            st.error("For this learning demo, keep the risk budget at 2,000 or below.")
        else:
            results = {
                "Dynamic Programming": dynamic_programming(assets, int(budget)),
                "Greedy": greedy(assets, int(budget)),
                "Backtracking": backtracking(assets, int(budget)),
                "Branch & Bound": branch_and_bound(assets, int(budget)),
            }

            st.subheader("3. Results")
            st.info(
                "Important: Dynamic Programming, Backtracking and Branch & Bound are exact "
                "methods for this same 0/1 knapsack problem, so they should find the same "
                "maximum return (their selected asset order may differ). Greedy is a "
                "heuristic, so it can produce a lower return. Compare execution time and "
                "states explored as well as the final return."
            )
            columns = st.columns(4)
            for column, (name, result) in zip(columns, results.items()):
                column.metric(name, f'{result["return"]:.2f}% return')
                column.caption(f'Risk used: {result["risk"]} / {budget}')

            st.markdown("#### Algorithm comparison")
            comparison = pd.DataFrame([
                {
                    "Algorithm": name,
                    "Expected return (%)": result["return"],
                    "Risk used": result["risk"],
                    "Execution time (ms)": round(result["time_ms"], 4),
                    "States explored": result["states"],
                }
                for name, result in results.items()
            ])
            st.dataframe(comparison, use_container_width=True, hide_index=True)
            st.bar_chart(comparison.set_index("Algorithm")["Expected return (%)"])

            st.markdown("#### Selected assets")
            for name, result in results.items():
                with st.expander(f'{name} — {result["return"]:.2f}% expected return'):
                    if result["selected"]:
                        st.write(", ".join(result["selected"]))
                    else:
                        st.write("No assets selected.")

            st.success(
                "Dynamic Programming gives the optimal answer for this 0/1 knapsack model. "
                "Greedy is a faster heuristic and may produce a different result."
            )

    st.divider()
    st.subheader("Understand the four algorithms")
    explanations = [
        ("Dynamic Programming", "Builds the best answer for smaller risk budgets, then reuses those answers. Time: O(n × budget)."),
        ("Greedy", "Picks the available asset with the best return-to-risk ratio first. Fast, but not always optimal. Time: O(n log n)."),
        ("Backtracking", "Explores include and exclude choices for every asset. It guarantees the best answer but can be slow. Time: O(2ⁿ)."),
        ("Branch & Bound", "Uses an optimistic upper bound to stop exploring branches that cannot beat the current best answer. Worst case: O(2ⁿ)."),
    ]
    for heading, explanation in explanations:
        with st.expander(heading):
            st.write(explanation)


if __name__ == "__main__":
    run_app()
