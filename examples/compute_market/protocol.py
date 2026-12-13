"""Compute-market wire protocol (two rounds: commit, then challenge).

Round 1  POST /compute    validator -> miner: a seed + size. The miner derives
                          A, B from the seed, computes C = A @ B (mod p), and
                          commits to C with a Merkle root over its rows.
Round 2  POST /challenge  validator -> miner: random row indices, chosen *after*
                          the commitment. The miner opens those rows + proofs.
"""

from pydantic import BaseModel, Field

PROTOCOL_VERSION = 1
MODULUS = 65_521  # largest prime < 2**16; keeps n*(p-1)^2 < 2**53 for n <= 1024 (float64-exact)
MAX_N = 1024


class ComputeRequest(BaseModel):
    version: int = PROTOCOL_VERSION
    job_id: str = Field(..., max_length=64)
    seed: str = Field(..., max_length=128)
    n: int = Field(..., ge=8, le=MAX_N)
    modulus: int = MODULUS


class ComputeResponse(BaseModel):
    job_id: str
    merkle_root: str


class ChallengeRequest(BaseModel):
    job_id: str
    rows: list[int] = Field(..., max_length=64)


class RowOpening(BaseModel):
    index: int
    values: list[int]
    proof: list[str]


class ChallengeResponse(BaseModel):
    job_id: str
    openings: list[RowOpening]
