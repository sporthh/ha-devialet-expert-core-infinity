# SPDX-License-Identifier: MIT
"""Constants for the Expert Core Infinity integration."""
DOMAIN = "devialet_expert_core_infinity"
VERSION = "1.3.4"
STATUS_PORT = 45454
COMMAND_PORT = 45455
DEFAULTS = {
    "host": "192.0.2.10",
    "name": "Devialet Expert",
    "volume_min": -96.0,
    "volume_max": -30.0,
    "stale_seconds": 5.0,
    "command_timeout": 4.0,
    "allow_commands": False,
    "capture_diagnostics": False,
    "accept_da_status": False,
    "confirmed_channels": {},
}
