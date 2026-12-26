# ufw

Configures the UFW host firewall: default policies and rules.

## What it does

- Stops/disables the standalone `nftables` service (UFW manages the ruleset)
- Optionally disables IPv6 in `/etc/default/ufw`
- Resets UFW and sets default policies (in: deny, out: allow, routed: deny)
- Applies default, group and host rules, then enables UFW

## Key variables

- `ufw_enabled` / `ufw_reset` — enable UFW / reset before applying (default `true`)
- `ufw_default_policy_incoming|outgoing|routed` — default policies
- `ufw_logging_level` — `on|off|low|medium|high|full` (default `low`)
- `ufw_default_rules` / `ufw_group_rules` / `ufw_host_rules` — rule lists (see below)
- `ufw_applications` — UFW app profiles to allow
- `server_lan_cidr` / `lan_cidr` — network CIDRs used in rules

## Defining rules

Each rule entry supports: `rule` (`allow`/`deny`/`reject`/`limit`), `route` (bool —
apply to the FORWARD chain instead of INPUT, i.e. `ufw route ...`), `port`, `proto`,
`from_ip`, `to_ip` (alias: `dest`), `to_port`, `interface`, `direction`, `comment`.

Defaults live in `roles/ufw/defaults/main.yml`. Override per scope in your inventory:

**Group rules** — e.g. `inventories/production/group_vars/<group>/vars.yml`:

```yaml
ufw_group_rules:
  - rule: allow
    port: "443"
    proto: tcp
    interface: "lanbr0"
    direction: in
    from_ip: "{{ server_lan_cidr }}"
    comment: "HTTPS server LAN"
```

**Host rules** — e.g. `inventories/production/host_vars/myhost/vars.yml`:

```yaml
ufw_host_rules:
  - rule: allow
    port: "80"
    proto: tcp
    interface: "eth1"
    direction: in
    from_ip: "192.168.42.2"
    comment: "HTTP server LAN"
```

**Default rules for all hosts** — e.g. `inventories/production/group_vars/all/vars.yml`
(overrides this role's defaults):

```yaml
ufw_default_rules:
  - rule: allow
    port: "42"
    proto: tcp
    comment: "Special service access"
```

## Usage

`ansible-playbook -i inventories/production/hosts playbooks/ufw.yml`
