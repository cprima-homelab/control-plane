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

## Notes

- No real hostnames, IPs, or secrets belong in this repo — see
  `cprima-homelab/soho-infra-model` for the schema and `docs/user-journey.md`
  for how this fits the broader pipeline.
- For a real deployment, swap `roots/` for gitfs remotes pointing at the
  relevant `cprima-homelab` state repos and a private instance repo's
  `pillar/`, and drop the `auto_accept` override.
