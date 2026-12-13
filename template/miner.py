"""Template miner. Run: python -m template.miner  (configure via .env)"""

from fastapi import Depends, FastAPI

from core.config import load_settings
from core.miner import BaseMiner

from .protocol import ROUTE, TaskRequest, TaskResponse


class Miner(BaseMiner):
    def register_routes(self, app: FastAPI, auth) -> None:
        @app.post(ROUTE, dependencies=[Depends(auth)])
        async def task(req: TaskRequest) -> TaskResponse:
            # >>> your miner logic goes here <<<
            return TaskResponse(task_id=req.task_id, result=sum(req.numbers))


if __name__ == "__main__":
    Miner(load_settings()).run()
