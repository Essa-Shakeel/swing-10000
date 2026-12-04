"""Hand-worked checks for the engine. Run: python tests/test_engine.py  (or python -m pytest tests)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

O = np.array([100, 100, 101, 103, 99, 100, 102, 104.0])
C = np.array([100, 101, 102, 98, 100, 101, 103, 105.0])


def test_target_hit_on_close():
    ex, net = E.exit_table(O, C, None, target=0.015, stop=None, hold=5, cost_in=0, cost_out=0)
    # signal day 0 -> buy open of day 1 at 100; closes 101, 102 -> +2% on day 2 clears the 1.5% target
    assert ex[0] == 2 and np.isclose(net[0], 0.02)


def test_stop_and_costs():
    ex, net = E.exit_table(O, C, None, target=None, stop=0.02, hold=5, cost_in=1e-4, cost_out=5e-5)
    # signal day 1 -> buy at 101; closes 102, 98: 98/101 - 1 = -2.97% breaks the 2% stop on day 3
    assert ex[1] == 3 and np.isclose(net[1], 98 / 101 - 1 - 1.5e-4)


def test_time_stop_and_signal_exit():
    ex, _ = E.exit_table(O, C, None, target=None, stop=None, hold=3, cost_in=0, cost_out=0)
    assert ex[0] == 3                                   # held 3 closes: days 1, 2, 3
    sig = np.zeros(len(C), dtype=bool)
    sig[2] = True
    ex, _ = E.exit_table(O, C, sig, target=None, stop=None, hold=3, cost_in=0, cost_out=0)
    assert ex[0] == 2                                   # signal exit on day 2's close comes first
    assert ex[-1] == -1                                 # no next open: cannot trade


def test_walk_skips_overlap():
    ex = np.array([3, 3, 4, 5, 6, 7, -1, -1])
    taken = E.walk(np.array([0, 1, 2, 3, 5]), ex)
    # 0 exits day 3; 1 and 2 arrive while open; 3 may enter (signal on exit day); exits 5; 5 enters
    assert taken.tolist() == [0, 3, 5]


def test_win_rate_ci():
    lo, hi = E.win_rate_ci(75, 100)
    assert 0.65 < lo < 0.75 < hi < 0.84


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("engine tests ok")
