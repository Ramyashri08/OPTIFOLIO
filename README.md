# OptiFolio

OptiFolio is a beginner-friendly Design and Analysis of Algorithms (DAA) project. It compares four ways to solve a portfolio selection problem.

## What the project does

You are given a list of assets. Each asset has:
- an expected return (a percentage)
- a risk cost (a whole number)

You also choose a maximum risk budget. The app selects assets whose total risk stays within that budget while maximizing the sum of expected returns.

This is the classic **0/1 Knapsack Problem**: each asset is either selected once or not selected.

## Algorithms included

| Algorithm | Main idea | Complexity |
|---|---|---|
| Dynamic Programming | Reuses answers to smaller subproblems | O(n × budget) |
| Greedy | Selects the best return-to-risk ratio first | O(n log n) |
| Backtracking | Tries include/exclude choices | O(2ⁿ) |
| Branch & Bound | Skips branches that cannot beat the best answer | Worst case O(2ⁿ) |

Dynamic Programming is the exact optimal solution for the model used here. Greedy is a heuristic and may not find the optimal answer.

## Run the project

Install Python 3.10 or newer. Open a terminal in this folder and run:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser. No database, login, C++ compiler, Docker, or API setup is required.

## How to use it

1. Edit the sample assets or add your own rows.
2. Enter a maximum risk budget.
3. Click **Compare algorithms**.
4. Compare total expected return, risk used, execution time, and explored states.
5. Expand the algorithm explanations to revise the concepts.

## Important notes

- Keep the number of assets at 18 or fewer because Backtracking and Branch & Bound can take exponential time.
- The risk budget is capped in the interface to keep the Dynamic Programming table manageable.
- The sample returns and risk values are made-up educational inputs. This app does not fetch live market data and is not investment advice.
- Execution times depend on the computer and input data. Very small examples may not show meaningful timing differences.

## Project structure

```text
OptiFolio/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```


## Understanding why some algorithms return the same answer

This is a 0/1 knapsack problem. Dynamic Programming, Backtracking, and Branch & Bound
are all exact algorithms, so they are supposed to find the same maximum expected return
for the same input. They differ in *how* they search and in their running time / number
of states explored. Greedy sorts assets by return-to-risk ratio and takes them in that
order; it is faster, but it is not guaranteed to find the best combination.

The default sample data is deliberately chosen so that, at the default risk budget of
15, the three exact methods return 51 while Greedy returns 36. This makes the limitation
of Greedy visible immediately. The sample company names are labels only; all numbers
are hypothetical teaching data, not real market data.

If you edit the data, it is normal for Greedy to sometimes match the exact methods.
