"""Wire protocol: plain pydantic models (Bittensor 11 has no `bt.Synapse`).

Rename/replace these for your subnet. Keep requests small and versioned.
"""

from pydantic import BaseModel, Field

PROTOCOL_VERSION = 1
ROUTE = "/task"


class TaskRequest(BaseModel):
    version: int = PROTOCOL_VERSION
    task_id: str
    numbers: list[int] = Field(..., max_length=10_000)


class TaskResponse(BaseModel):
    task_id: str
    result: int
