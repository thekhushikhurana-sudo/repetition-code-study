import random

import qsharp

from compare import compare, key, sample


def test_layout():
    row = (1, 0, 1, 0, 1, 1)
    assert key(row, False) == (1, 1, 1)
    assert key(row, True) == row[:-1]


def test_only_ancillas_differ():
    zero = (0, 0, 1, 0, 0, 0)
    one = (0, 1, 1, 1, 0, 0)
    training = [(0, zero), (1, one)]
    testing = [(0, zero), (1, one), (1, one[:-1] + (1,))]
    rows = list(compare(training, testing, random.Random(1)))
    assert [r[3] for r in rows] == [0, 0, 0]
    assert [r[4] for r in rows] == [0, 1, 1]


def test_unknown_and_tied_patterns_use_vote():
    row = (1, 0, 1, 1, 0, 0)
    for training in ([], [(0, row), (1, row)]):
        results = list(compare(training, [(0, row)] * 3, random.Random(1)))
        for _, _, vote, partial, full, unseen in results:
            assert vote == partial == full == 1
            assert unseen == (not training)


def test_even_distance_shares_tie_break():
    row = (1, 0, 1, 1, 0, 0, 0, 1)
    for _, _, vote, partial, full, _ in compare([], [(0, row)] * 10, random.Random(1)):
        assert vote == partial == full


def test_noiseless_circuit():
    qsharp.init(project_root=".")
    for d in range(3, 9):
        for bit, row in sample(d, 0, 0, 2):
            assert row == (bit, 0) * (d - 1) + (bit, bit)


def test_seeded_shots_vary_and_repeat():
    qsharp.init(project_root=".")
    qsharp.set_quantum_seed(42)
    rows = list(sample(3, 0.116, 0.116, 32))
    assert len(set(row for bit, row in rows if bit == 0)) > 1
    qsharp.set_quantum_seed(42)
    assert rows == list(sample(3, 0.116, 0.116, 32))
