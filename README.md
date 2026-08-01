# control-plane

A reproducible Salt master, containerized. Purpose: testing, validation, and
exploration — spin up a disposable master to try states/pillars/formulas
before pointing it at real infrastructure.

Uses [`cdalvaro/docker-salt-master`](https://github.com/cdalvaro/docker-salt-master),
pinned to the LTS release `3008.2_1`.

## Usage

```
docker compose up -d
```

This starts a Salt master listening on 4505/4506, with:

- `./roots/salt` and `./roots/pillar` — states and pillar data (bind-mounted
  to `/home/salt/data/srv/{salt,pillar}` inside the container)
- `./keys` — minion/master keys (bind-mounted to `/home/salt/data/keys`)
- `./logs` — salt + supervisor logs
- `./config` — custom master config overrides, auto-included by the master
  (bind-mounted to `/home/salt/data/config`); `local.conf` sets
  `auto_accept: True`, fine for local exploration, **not** for anything
  reachable beyond your own machine

Drop states into `roots/salt/`, pillar data into `roots/pillar/`, then attach
a minion to test against it. Check master health with:

```
docker compose exec master salt-key -L
```

## Direct-connect test devices and DNS

A recurring fringe setup in this homelab: a USB/wired Ethernet adapter
connected directly to a single test device (no real uplink), where that
device runs its own DHCP/DNS (e.g. an OpenWrt router advertising itself via
dnsmasq). Windows will still assign that adapter's advertised DNS server
host-wide, and — depending on interface metric/priority — may end up routing
*all* of the host's DNS queries through that single test device instead of
your real network's resolver. This is easy to hit unintentionally whenever a
device like this gets plugged in for testing.

Don't fix this by changing host-wide DNS settings (easy to forget to revert,
affects everything on the machine). Instead, `docker-compose.proxy-test.yml`
takes an optional `TEST_DNS_SERVER` env var:

```
TEST_DNS_SERVER=10.38.20.1 docker compose -f docker-compose.yml -f docker-compose.proxy-test.yml up -d
```

Unset, it resolves to Docker's own embedded resolver (`127.0.0.11`) —
identical to not overriding `dns:` at all. Set, it points *only this
container's* DNS at whatever resolver you specify (e.g. the real uplink
router), leaving the host's network config untouched. Reverts automatically
on `docker compose down` — nothing to remember to undo.

## Notes

- No real hostnames, IPs, or secrets belong in this repo — see
  `cprima-homelab/infra-schema` for the schema and `docs/user-journey.md`
  for how this fits the broader pipeline.
- For a real deployment, swap `roots/` for gitfs remotes pointing at the
  relevant `cprima-homelab` state repos and a private instance repo's
  `pillar/`, and drop the `auto_accept` override.
