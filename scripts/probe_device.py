"""Read-only recon of an OpenWrt device's salt-agent-ubus provisioning state.

Usage:
    uv run scripts/probe_device.py --host <ip> --password-env <ENV_VAR>

Connects as root over SSH (password from the given environment variable,
never as a CLI argument) and reports whether salt-agent-ubus is installed
and configured, without changing anything on the device.
"""

import argparse
import os
import sys

import paramiko

COMMANDS = [
    "cat /etc/openwrt_release",
    "opkg list-installed | grep -iE 'salt|rpcd'",
    "id salt-agent 2>/dev/null || echo 'salt-agent user not present'",
    "uci show rpcd 2>/dev/null",
    "grep '^salt-agent:' /etc/shadow | awk -F: '{print $1\": password set (len=\"length($2)\")\"}' "
    "|| echo 'salt-agent has no shadow entry'",
    "cat /etc/opkg/customfeeds.conf 2>/dev/null",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True, help="Device IP or hostname")
    parser.add_argument("--user", default="root", help="SSH user (default: root)")
    parser.add_argument(
        "--password-env",
        required=True,
        help="Name of the environment variable holding the SSH password",
    )
    args = parser.parse_args()

    password = os.environ.get(args.password_env)
    if not password:
        sys.exit(f"Environment variable {args.password_env} is not set")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        args.host,
        username=args.user,
        password=password,
        timeout=10,
        allow_agent=False,
        look_for_keys=False,
    )

    for cmd in COMMANDS:
        print(f"\n$ {cmd}")
        _, stdout, stderr = client.exec_command(cmd, timeout=15)
        out = stdout.read().decode(errors="replace").strip()
        err = stderr.read().decode(errors="replace").strip()
        if out:
            print(out)
        if err:
            print(f"[stderr] {err}")

    client.close()


if __name__ == "__main__":
    main()
