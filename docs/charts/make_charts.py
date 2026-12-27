"""Regenerates the README figure: python docs/charts/make_charts.py (no dependencies)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from chartlib import count_grid, load_logos  # noqa: E402
load_logos(HERE)

count_grid(
    HERE, "checks", "Where the runs fail: the posMax rule, not the visible bug",
    "Runs that passed each hidden check. A run passes the task only if it passes every row.",
    ["Issue examples render as code (2 tests)",
     "A longer run cut by posMax is not a closer",
     "A closer that ends past posMax is rejected",
     "All other tests still pass",
     "Whole task passed"],
    [("GPT-5.6 Sol", "xhigh, 10 runs", "openai"),
     ("Nemotron Super", "120B, 10 runs", "nvidia"),
     ("GPT-5.6 Terra", "medium, 1 run", "openai"),
     ("GPT-5.6 Luna", "medium, 1 run", "openai")],
    [[(10, 10), None, (1, 1), (1, 1)],
     [(4, 10), (0, 10), (0, 1), (0, 1)],
     [(8, 10), (10, 10), (1, 1), (1, 1)],
     [(10, 10), (10, 10), (1, 1), (1, 1)],
     [(3, 10), (0, 10), (0, 1), (0, 1)]],
    "Nemotron ran before the fixture tests were added: its first row was not graded and its fourth row covers 22 tests, not 289.",
)
