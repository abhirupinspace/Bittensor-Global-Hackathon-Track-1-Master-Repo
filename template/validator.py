"""Template validator. Run: python -m template.validator  (configure via .env)"""

import asyncio
import random
import secrets

from core.client import post_signed
from core.config import load_settings
from core.validator import BaseValidator

from .protocol import ROUTE, TaskRequest
from .reward import reward


class Validator(BaseValidator):
    async def evaluate(self, miners):
        timeout = self.settings.query_timeout

        async def one(neuron):
            # fresh, unpredictable task per miner per round: no caching, no answer sharing
            numbers = [random.randint(-10**6, 10**6) for _ in range(random.randint(10, 1000))]
            req = TaskRequest(task_id=secrets.token_hex(8), numbers=numbers)
            resp = await post_signed(self.http, self.wallet, neuron, ROUTE, req.model_dump(), timeout)
            return neuron.uid, reward(sum(numbers), resp.data if resp.ok else None, resp.latency, timeout)

        return dict(await asyncio.gather(*(one(n) for n in miners)))


if __name__ == "__main__":
    Validator(load_settings()).run()
