import numpy as np
import qsharp
import pytest

from compare import compare, sample
from study import evaluate, features, probabilities


@pytest.mark.parametrize("bit", [0, 1])
def test_basis_order_and_reference(bit):
    p = probabilities(8, bit, 0.0, 0.0)
    assert p[int("10"*7 + "11", 2) * bit] == pytest.approx(1)
    noisy = probabilities(4, bit, 0.174)
    assert noisy[1-bit::2].sum() == pytest.approx(np.sin(3*.116*np.pi/2)**2)


def test_distribution_against_direct_measurements():
    for bit in (0, 1):
        p = probabilities(3, bit, 0.174)
        qsharp.set_quantum_seed(314)
        rows = [int("".join(map(str, row)), 2)
                for b, row in sample(3, .116, .174, 4096) if b == bit]
        rates = np.bincount(rows, minlength=64) / len(rows)
        assert np.abs(rates-p).sum()/2 < .06


@pytest.mark.parametrize("d", [3, 4, 8])
def test_fast_decoder_matches_original(d):
    rng = np.random.default_rng(231)
    rows = rng.integers(4**d, size=(2, 160), dtype=np.uint16)
    def unpack(values):
        return [(b, tuple(map(int, format(x, f"0{2*d}b"))))
                for b in (0, 1) for x in values[b]]
    class ZeroTie:
        def randrange(self, n):
            return 0
    expected = list(compare(unpack(rows[:, :100]), unpack(rows[:, 100:]), ZeroTie()))
    actual = list(evaluate(d, features(d), rows[:, :100], rows[:, 100:],
                           np.zeros((2, 60)), [100]))
    for bit in (0, 1):
        errors = [(r[-1] != b, v != b, a != b, f != b, u)
                  for b, r, v, a, f, u in expected if b == bit]
        np.testing.assert_allclose(actual[bit][2:7], np.mean(errors, axis=0))
    assert actual[2][7] == pytest.approx(actual[2][3] - actual[2][5])


def test_intervals():
    from analyze import interval
    assert interval([.25]*20) == (.25, .25, .25)
    mean, low, high = interval(range(20))
    assert low < mean < high
    with pytest.raises(ValueError):
        interval(range(19))
