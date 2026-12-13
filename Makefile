# Bittensor 11 subnet starter. `make help` for targets.
PY      ?= .venv/bin/python
BIN     := .venv/bin
EXAMPLE ?= examples.compute_market   # or: template
LOCAL   := ENV_FILE=.env.local
export PATH := $(CURDIR)/.venv/bin:$(PATH)

.PHONY: help install test localnet localnet-stop bootstrap miner miners validator e2e clean-local

help:
	@echo "install        venv + deps (pip)"
	@echo "test           unit tests (no chain)"
	@echo "localnet       start local chain in Docker (FAST_BLOCKS=0 for 12s blocks)"
	@echo "bootstrap      wallets + subnet + miners on localnet -> .env.local"
	@echo "miner          one miner:  make miner HK=m1 PORT=8091 [EXAMPLE=template]"
	@echo "miners         m1+m2 in background (logs in .state/)"
	@echo "validator      validator on the owner hotkey (localnet)"
	@echo "e2e            end-to-end test on localnet (after bootstrap)"
	@echo "testnet-deploy OWNER_WALLET=.. OWNER_HOTKEY=.. (see docs/04-testnet-deploy.md)"
	@echo "testnet-miners / testnet-validator   run neurons against .env.testnet"

install:
	python3 -m venv .venv
	$(BIN)/pip install -U pip
	$(BIN)/pip install -r requirements-dev.txt -e .

test:
	$(PY) -m pytest -q

localnet:
	./scripts/localnet.sh

localnet-stop:
	docker rm -f bt-localnet

bootstrap:
	./scripts/bootstrap_local.sh

HK   ?= m1
PORT ?= 8091
miner:
	$(LOCAL) BT_WALLET=miners BT_WALLET_HOTKEY=$(HK) PORT=$(PORT) EXTERNAL_IP=auto REQUIRE_VALIDATOR_PERMIT=1 \
		$(PY) -m $(strip $(EXAMPLE)).miner

miners:
	@mkdir -p .state
	$(LOCAL) BT_WALLET=miners BT_WALLET_HOTKEY=m1 PORT=8091 EXTERNAL_IP=auto nohup $(PY) -m $(strip $(EXAMPLE)).miner > .state/m1.log 2>&1 &
	$(LOCAL) BT_WALLET=miners BT_WALLET_HOTKEY=m2 PORT=8092 EXTERNAL_IP=auto nohup $(PY) -m $(strip $(EXAMPLE)).miner > .state/m2.log 2>&1 &
	@echo "miners started; tail -f .state/m1.log .state/m2.log ; stop: pkill -f '$(strip $(EXAMPLE)).miner'"

validator:
	$(LOCAL) BT_WALLET=owner BT_WALLET_HOTKEY=validator STEP_SECONDS=3 METAGRAPH_REFRESH_SECONDS=5 STATE_PATH=.state/$(strip $(EXAMPLE))_scores.json \
		$(PY) -m $(strip $(EXAMPLE)).validator

e2e:
	$(LOCAL) $(PY) -m pytest -q -m e2e tests/e2e

clean-local:
	rm -rf .wallets .env.local .state

# ---- testnet --------------------------------------------------------------
.PHONY: testnet-deploy testnet-miners testnet-validator
testnet-deploy:   ## OWNER_WALLET=... OWNER_HOTKEY=... make testnet-deploy
	./scripts/testnet_deploy.sh
testnet-miners:
	./scripts/run_testnet.sh miners
testnet-validator:
	./scripts/run_testnet.sh validator
