"""WTracker.items retries a copy that hits 'dictionary changed size during iteration'.

Run from this directory: python3 d356_items_retry_proof.py. Exits non-zero on failure.
"""
import sys

import share_admission as sa


class _Flaky(dict):
    calls = 0

    def items(self):
        _Flaky.calls += 1
        if _Flaky.calls <= 3:
            raise RuntimeError("dictionary changed size during iteration")
        return dict.items(self)


def main() -> int:
    w = sa.WTracker()
    t = sa.TYPES[0]
    w.on_submit("a", t, 10, background=False)
    w.on_submit("b", t, 5, background=True)
    base = w.items()
    assert base == (("a", t, 10, False), ("b", t, 5, True)), base
    w._per_request = _Flaky(w._per_request)
    assert w.items() == base and w.items_retries == 3, w.items_retries
    _Flaky.calls = -10 ** 6
    try:
        w.items()
    except RuntimeError:
        print("OK: retried 3 times to the same snapshot; bounded raise after %d" % sa._ITEMS_RETRIES)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
