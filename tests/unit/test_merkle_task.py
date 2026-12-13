import random

import numpy as np

from examples.compute_market.task import (
    build_tree, commit, derive_inputs, expected_row, matmul_mod, merkle_proof, merkle_root, verify_openings,
    verify_proof, leaf_hash,
)


def _honest(seed, n, rows):
    a, b = derive_inputs(seed, n)
    c = matmul_mod(a, b)
    levels = commit(c)
    openings = [{"index": i, "values": c[i].tolist(), "proof": merkle_proof(levels, i)} for i in rows]
    return c, merkle_root(levels), openings


def test_derivation_is_deterministic():
    a1, b1 = derive_inputs("seed", 16)
    a2, b2 = derive_inputs("seed", 16)
    assert np.array_equal(a1, a2) and np.array_equal(b1, b2)
    assert not np.array_equal(a1, derive_inputs("other", 16)[0])


def test_float_matmul_is_exact():
    a, b = derive_inputs("exact", 1024)
    c = matmul_mod(a, b)
    for i in (0, 511, 1023):
        assert np.array_equal(c[i], expected_row(a, b, i))


def test_merkle_proofs_all_leaves_odd_sizes():
    for n in (1, 2, 3, 5, 8, 13):
        leaves = [leaf_hash([i, i + 1]) for i in range(n)]
        levels = build_tree(leaves)
        root = merkle_root(levels)
        for i in range(n):
            assert verify_proof(root, [i, i + 1], i, merkle_proof(levels, i), n)
        assert not verify_proof(root, [999, 0], 0, merkle_proof(levels, 0), n)


def test_honest_miner_passes():
    rows = random.sample(range(64), 8)
    _, root, openings = _honest("s1", 64, rows)
    assert verify_openings("s1", 64, root, openings, rows)


def test_lazy_miner_fails():
    """Miner commits to garbage rows it didn't compute: caught when challenged."""
    n, rows = 64, list(range(8))
    a, b = derive_inputs("s2", n)
    c = matmul_mod(a, b)
    c[3] = 0  # skipped row
    levels = commit(c)
    openings = [{"index": i, "values": c[i].tolist(), "proof": merkle_proof(levels, i)} for i in rows]
    assert not verify_openings("s2", n, merkle_root(levels), openings, rows)


def test_answer_from_other_seed_fails():
    """Copying another miner's result (different seed) fails verification."""
    rows = [1, 2, 3]
    _, root, openings = _honest("victim-seed", 32, rows)
    assert not verify_openings("my-seed", 32, root, openings, rows)


def test_correct_rows_but_wrong_root_fails():
    """Computing only the challenged rows after the fact can't match the earlier commitment."""
    rows = [4, 5]
    _, root, openings = _honest("s3", 32, rows)
    fake_root = "00" * 32
    assert not verify_openings("s3", 32, fake_root, openings, rows)


def test_missing_or_extra_openings_fail():
    rows = [1, 2]
    _, root, openings = _honest("s4", 32, rows)
    assert not verify_openings("s4", 32, root, openings[:1], rows)
    assert not verify_openings("s4", 32, root, openings, [1, 2, 3])


def test_out_of_range_values_fail():
    rows = [0]
    _, root, openings = _honest("s5", 16, rows)
    openings[0]["values"][0] += 65521
    assert not verify_openings("s5", 16, root, openings, rows)
