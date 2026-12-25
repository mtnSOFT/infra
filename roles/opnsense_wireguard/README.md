# opnsense_wireguard

Runs a WireGuard VPN on [OPNsense](https://opnsense.org/) through its REST API,
from the controller, with the [oxlorg.opnsense](https://ansible-opnsense.oxl.app/)
collection. Every host in `opnsense_routers` gets its own VPN.

## What it does

1. **validate**: API credentials, key pair, tunnel address, `wg` on the
   controller
2. **clients**: [wireguard_clients](../wireguard_clients/README.md) creates or
   reads each client's keys and renders its configs into
   `<inventory>/wireguard_configs/<host>/clients/<name>/`
3. **peers**: one peer per client
4. **server**: the instance with all peers, and enables WireGuard

WireGuard is reloaded once at the end, if something changed.

## Gotchas

- **Keep the key pair.** Clients pin the server's public key. A new key pair
  means new configs for every client.
- **Keep the `.vaulted` client configs.** They hold the client keys. Without
  them, the next run generates new keys.
- **Keep `wireguard_company`.** Keys are found by filename
  (`vpn-<company>-all.conf.vaulted`). Use a different one per firewall.
- **The controller needs `wireguard-tools`.**
- **Firewall, NAT and DNS come from the other roles.** Without them, the
  handshake works but no traffic flows.
- **No peer purge.** A removed client is unlinked, but its peer stays in
  VPN › WireGuard › Peers.
- **`--tags peers` / `--tags server` also run the clients step.**

## Key variables

The API connection defaults to the `opnsense_router_*` variables. The API user
needs _VPN: WireGuard_.

- `opnsense_wireguard_private_key` / `_public_key`: key pair (vault, required)
- `opnsense_wireguard_name`: instance name (default `wg0`)
- `opnsense_wireguard_config_dir`: client configs (default
  `<inventory>/wireguard_configs/<host>`)
- `opnsense_wireguard_reload_timeout`: reload timeout (default `60`)
- `wireguard_internal_server_ip`: tunnel address with prefix (required)
- `wireguard_port`: listen port (default `51820`)
- `wireguard_mtu`: MTU (default OPNsense's 1420)
- `wireguard_client_peers` and the client-config variables of
  [wireguard_clients](../wireguard_clients/README.md)

## Usage

Configure each firewall in `host_vars/<host>/`:

```yaml
# vars.yml
opnsense_wireguard_private_key: "{{ vault_opnsense_wireguard_private_key }}"
opnsense_wireguard_public_key: "{{ vault_opnsense_wireguard_public_key }}"

wireguard_company: acme
wireguard_subnet: 10.10.0.0/24
wireguard_internal_server_ip: 10.10.0.1/24
wireguard_endpoint: vpn.example.com
wireguard_allowed_lan_ips: "10.10.0.1/32, 10.0.0.0/24"
wireguard_dns_servers: [10.10.0.1] # Unbound on the tunnel address
wireguard_client_peers:
  - name: alice
    ip: 10.10.0.2/32

opnsense_router_rules:
  - description: WireGuard from internet
    interface: [wan]
    protocol: UDP
    destination_port: "{{ wireguard_port }}"
  - description: WireGuard clients to anywhere
    interface: [wireguard] # interface group, see Interfaces › Groups
    source_net: "{{ wireguard_subnet }}"

opnsense_router_nat_source: # needs Firewall › NAT › Source NAT › Mode: hybrid
  - description: WireGuard clients to internet
    interface: wan
    source_net: "{{ wireguard_subnet }}"
    target: wanip

opnsense_dns_acls:
  - name: wireguard
    action: allow
    networks: ["{{ wireguard_subnet }}"]

# vault.yml
vault_opnsense_wireguard_private_key: "..."
vault_opnsense_wireguard_public_key: "..."
```

Unbound has to listen on the tunnel: leave `opnsense_dns_general.interfaces`
unset, or include the WireGuard interface.

### New server

1. Bootstrap the firewall as in
   [opnsense_router](../opnsense_router/README.md#bootstrap-manual-once).
2. Generate the key pair and put it into `host_vars/<host>/vault.yml`:

   ```sh
   priv=$(wg genkey); echo "$priv"; echo "$priv" | wg pubkey; unset priv
   ```

3. Write `host_vars/<host>/vars.yml` as above, with its own subnet and
   `wireguard_company`.
4. Run the playbooks for that host. The first `opnsense_wireguard` run can't
   use `--check`, as it generates the client keys:

   ```sh
   ansible-playbook -i inventories/production/hosts playbooks/opnsense_wireguard.yml --limit <host>
   ansible-playbook -i inventories/production/hosts playbooks/opnsense_router.yml --limit <host>
   ansible-playbook -i inventories/production/hosts playbooks/opnsense_dns.yml --limit <host>
   ```

5. Point `wireguard_endpoint` at the firewall, forwarding UDP `wireguard_port`
   if needed.
6. Test a client, e.g. via QR code:

   ```sh
   ansible-vault view wireguard_configs/<host>/clients/alice/vpn-acme-lan.conf.vaulted | qrencode -t ansiutf8
   ```

7. Commit `host_vars/<host>/` and `wireguard_configs/<host>/`.
