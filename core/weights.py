"""Submit weights with v11 intents.

`bt.SetWeights` normalizes, clips to max_weight_limit, quantizes to u16, and picks
the commit-reveal (drand timelock) path automatically when the subnet has it on.
`client.execute` returns an ExtrinsicResult; check `.success` / `.error`.
"""

from __future__ import annotations

import logging

import bittensor as bt

log = logging.getLogger(__name__)


async def set_weights(
    client: bt.Subtensor,
    wallet: bt.Wallet,
    netuid: int,
    weights: dict[int, float],
    version_key: int = 0,
    mechid: int = 0,
) -> bool:
    if not weights:
        log.info("no non-zero scores yet; skipping set_weights")
        return False
    uids = sorted(weights)
    intent = bt.SetWeights(
        netuid=netuid,
        uids=uids,
        weights=[float(weights[u]) for u in uids],
        mechid=mechid,
        version_key=version_key,
    )
    try:
        result = await client.execute(intent, wallet)
    except Exception as exc:  # preflight failures (rate limit, not registered) may raise
        log.warning("set_weights failed: %s", exc)
        return False
    if not result.success:
        err = result.error
        code = getattr(err, "code", None)
        hint = getattr(err, "remediation", None)
        log.warning("set_weights rejected: %s %s %s", code, result.message, hint or "")
        return False
    log.info("weights set on netuid %s for %d uids (%s)", netuid, len(uids), result.explorer_url or result.block_hash)
    return True
