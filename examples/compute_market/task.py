"""Task generation, reference compute, Merkle commitments, and verification.

Everything here is a *spec*: miners in any language can reimplement it.

- Matrix derivation: SHAKE-256(seed || tag) stream -> little-endian uint32 -> mod p.
  (Hash-based, so it is identical across numpy versions and languages.)
- Leaf   = sha256(0x00 || row as little-endian uint32 bytes)
- Node   = sha256(0x01 || left || right); an odd level duplicates its last node.
"""

from __future__ import annotations

import hashlib

import numpy as np

from .protocol import MODULUS


# ---------------------------------------------------------------- matrices
def derive_matrix(seed: str, tag: bytes, n: int, modulus: int = MODULUS) -> np.ndarray:
    stream = hashlib.shake_256(seed.encode() + tag).digest(n * n * 4)
    return (np.frombuffer(stream, dtype="<u4") % modulus).astype(np.int64).reshape(n, n)


def derive_inputs(seed: str, n: int, modulus: int = MODULUS) -> tuple[np.ndarray, np.ndarray]:
    return derive_matrix(seed, b"A", n, modulus), derive_matrix(seed, b"B", n, modulus)


def matmul_mod(a: np.ndarray, b: np.ndarray, modulus: int = MODULUS) -> np.ndarray:
    """Reference miner compute. float64 BLAS is exact here (all partial sums < 2**53),
    which is ~100x faster than numpy's integer matmul. Faster miners (GPU, Strassen,
    native code) earn more — that's the competition."""
    c = a.astype(np.float64) @ b.astype(np.float64)
    return np.mod(c, modulus).astype(np.int64)


def expected_row(a: np.ndarray, b: np.ndarray, i: int, modulus: int = MODULUS) -> np.ndarray:
    """Validator's O(n^2) check of a single row: exact int64 arithmetic."""
    return (a[i] @ b) % modulus


# ------------------------------------------------------------------ merkle
def row_bytes(values) -> bytes:
    return np.asarray(values, dtype="<u4").tobytes()


def leaf_hash(values) -> bytes:
    return hashlib.sha256(b"\x00" + row_bytes(values)).digest()


def _node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def build_tree(leaves: list[bytes]) -> list[list[bytes]]:
    levels = [leaves]
    while len(levels[-1]) > 1:
        cur = levels[-1]
        if len(cur) % 2:
            cur = cur + [cur[-1]]
        levels.append([_node(cur[i], cur[i + 1]) for i in range(0, len(cur), 2)])
    return levels


def merkle_root(levels: list[list[bytes]]) -> str:
    return levels[-1][0].hex()


def merkle_proof(levels: list[list[bytes]], index: int) -> list[str]:
    proof = []
    for level in levels[:-1]:
        sibling = index ^ 1
        proof.append((level[sibling] if sibling < len(level) else level[index]).hex())
        index //= 2
    return proof


def tree_depth(n_leaves: int) -> int:
    return max(0, (n_leaves - 1).bit_length())


def verify_proof(root_hex: str, values, index: int, proof: list[str], n_leaves: int) -> bool:
    if not 0 <= index < n_leaves or len(proof) != tree_depth(n_leaves):
        return False
    h = leaf_hash(values)
    for sibling_hex in proof:
        sibling = bytes.fromhex(sibling_hex)
        h = _node(h, sibling) if index % 2 == 0 else _node(sibling, h)
        index //= 2
    return h.hex() == root_hex


# --------------------------------------------------------------- one-shot
def commit(c: np.ndarray) -> list[list[bytes]]:
    return build_tree([leaf_hash(row) for row in c])


def verify_openings(seed: str, n: int, root: str, openings: list[dict], rows: list[int], modulus: int = MODULUS) -> bool:
    """True iff every challenged row is opened, correct, and consistent with `root`."""
    by_index = {o["index"]: o for o in openings}
    if set(by_index) != set(rows):
        return False
    a, b = derive_inputs(seed, n, modulus)
    for i in rows:
        o = by_index[i]
        values = o["values"]
        if len(values) != n or any((not isinstance(v, int)) or v < 0 or v >= modulus for v in values):
            return False
        if not np.array_equal(np.asarray(values, dtype=np.int64), expected_row(a, b, i, modulus)):
            return False
        if not verify_proof(root, values, i, o["proof"], n):
            return False
    return True
