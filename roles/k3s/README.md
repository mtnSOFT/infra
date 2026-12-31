# k3s

Installs a k3s Kubernetes cluster and bootstraps ArgoCD behind the bundled Traefik with Let's Encrypt certificates.

## What it does

- Installs k3s; the first node is the **master** (hostname default `k3s-1` or defined by k3s_master variable), the rest join as agents
- Master runs with `--cluster-init --flannel-backend=host-gw`; agents join via the master IP + node token
- Configures the bundled Traefik (via `HelmChartConfig`) with a `letsencrypt` ACME resolver: DNS-01 over the Infomaniak API, `acme.json` on a persistent volume
- Deploys ArgoCD (stable) with a Traefik `IngressRoute` using the `letsencrypt` resolver
- Installs kubectl aliases/helpers in `/etc/profile.d`

## Key variables

- `k3s_master` — inventory host that is the master (default `k3s-1`)
- `k3s_acme_email` — Let's Encrypt account email
- `k3s_infomaniak_api_token` — Infomaniak API token (vault), needs `domain:read`, `dns:read`, `dns:write`
- `k3s_acme_dns_resolvers` — resolvers for the DNS-01 propagation check (default `1.1.1.1:53`, `8.8.8.8:53`)
- `kubeconfig` — path to kubeconfig (default `/etc/rancher/k3s/k3s.yaml`)
- `argocd_hostname` — host for the ArgoCD ingress (define in inventory)

## Usage

`ansible-playbook -i inventories/production/hosts playbooks/k3s.yml`

Targets the `k3s` inventory group. The initial ArgoCD admin password is printed during the run.
