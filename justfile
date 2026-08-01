# Read-only recon of an OpenWrt device's salt-agent-ubus state.
# Password is read from the named env var, never passed on the CLI.
# Example: just probe-device 10.22.2.1 BORA_ROOT_PASSWORD
probe-device host password_env:
    uv run scripts/probe_device.py --host {{host}} --password-env {{password_env}}
