from pathlib import Path

import pytest

CLIENT_DIR = Path("/tmp/molecule/wireguard_configs/testhost-ubuntu-24.04/clients")


@pytest.mark.parametrize("client", ["alice", "bob"])
@pytest.mark.parametrize("variant", ["all", "lan"])
def test_vaulted_client_config(client, variant):
    config = CLIENT_DIR / client / f"vpn-acme-{variant}.conf.vaulted"
    assert config.is_file(), f"{config} missing on controller"
    assert config.read_text().startswith("$ANSIBLE_VAULT"), f"{config} isn't vaulted"


@pytest.mark.parametrize("client", ["alice", "bob"])
def test_no_plaintext_left(client):
    assert not list((CLIENT_DIR / client).glob("*.conf")), "plaintext config left behind"
