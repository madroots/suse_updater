#!/bin/bash
SUDOERS_FILE="/etc/sudoers.d/suse-updater"
. /etc/os-release
[ "$ID" = "opensuse-leap" ] && UPGRADE=update || UPGRADE=dup
echo "ALL ALL=(root) NOPASSWD: /usr/bin/zypper --non-interactive $UPGRADE --dry-run, /usr/bin/zypper --non-interactive ref" > "$SUDOERS_FILE"
chmod 440 "$SUDOERS_FILE"
