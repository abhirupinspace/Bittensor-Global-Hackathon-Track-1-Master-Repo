"""Settings loaded from environment variables (and a local .env file, if present).

Bittensor 11 dropped `bt.Config` / argparse plumbing. We use plain env vars so the
same values work for btcli (`BT_NETWORK`, `BT_WALLET`, `BT_WALLET_HOTKEY`), Docker,
and systemd/pm2 without any CLI flag parsing.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:  # real env vars always win; ENV_FILE picks the file (.env.local for localnet)
    from dotenv import load_dotenv

    load_dotenv(Path.cwd() / os.environ.get("ENV_FILE", ".env"), override=False)
except ImportError:  # pragma: no cover
    pass


def _env(name: str, default: str | None = None) -> str | None:
    value = os.environ.get(name)
    return value if value not in (None, "") else default


def _int(name: str, default: int) -> int:
    return int(_env(name, str(default)))


def _float(name: str, default: float) -> float:
    return float(_env(name, str(default)))


def _bool(name: str, default: bool) -> bool:
    return str(_env(name, "1" if default else "0")).lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    # chain
    network: str = field(default_factory=lambda: _env("BT_NETWORK", "local"))
    netuid: int = field(default_factory=lambda: _int("NETUID", 2))
    # wallet (hotkey signs requests + weights; coldkey is never needed at runtime)
    wallet_name: str = field(default_factory=lambda: _env("BT_WALLET", "default"))
    wallet_hotkey: str = field(default_factory=lambda: _env("BT_WALLET_HOTKEY", "default"))
    wallet_path: str = field(
        default_factory=lambda: _env("BT_WALLET_PATH", str(Path.home() / ".bittensor" / "wallets"))
    )
    # miner HTTP server
    host: str = field(default_factory=lambda: _env("HOST", "0.0.0.0"))
    port: int = field(default_factory=lambda: _int("PORT", 8091))
    external_ip: str | None = field(default_factory=lambda: _env("EXTERNAL_IP"))  # "auto" = detect LAN IP
    auto_serve_axon: bool = field(default_factory=lambda: _bool("AUTO_SERVE_AXON", True))
    # caller policy for miners: who may query us
    require_validator_permit: bool = field(default_factory=lambda: _bool("REQUIRE_VALIDATOR_PERMIT", True))
    min_validator_stake_tao: float = field(default_factory=lambda: _float("MIN_VALIDATOR_STAKE_TAO", 0.0))
    # validator loop
    sample_size: int = field(default_factory=lambda: _int("SAMPLE_SIZE", 16))
    step_seconds: float = field(default_factory=lambda: _float("STEP_SECONDS", 12.0))
    query_timeout: float = field(default_factory=lambda: _float("QUERY_TIMEOUT", 12.0))
    ema_alpha: float = field(default_factory=lambda: _float("EMA_ALPHA", 0.1))
    weights_power: float = field(default_factory=lambda: _float("WEIGHTS_POWER", 2.0))
    metagraph_refresh_seconds: float = field(default_factory=lambda: _float("METAGRAPH_REFRESH_SECONDS", 60.0))
    state_path: str = field(default_factory=lambda: _env("STATE_PATH", ".state/validator_scores.json"))
    # bump when validator logic changes; owner can raise `weights_version` on chain to force upgrades
    spec_version: int = field(default_factory=lambda: _int("SPEC_VERSION", 0))
    # logging
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO"))


def detect_ip() -> str:
    """Outbound interface IP (no packets are sent). The chain rejects 127.0.0.1,
    so local runs publish the LAN IP instead."""
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]


def load_settings(**overrides) -> Settings:
    settings = Settings()
    for key, value in overrides.items():
        setattr(settings, key, value)
    if settings.external_ip == "auto":
        settings.external_ip = detect_ip()
    return settings
