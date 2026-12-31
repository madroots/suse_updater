import os
import subprocess


def _distro_id(path="/etc/os-release"):
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                key, _, value = line.strip().partition("=")
                if key == "ID":
                    return value.strip("\"'")
    except OSError:
        pass
    return ""


def upgrade_verb(distro_id):
    # Leap gets package updates within its release; "dup" is meant for rolling
    # distributions and for moving to a new Leap release.
    return "update" if distro_id == "opensuse-leap" else "dup"


UPGRADE_VERB = upgrade_verb(_distro_id())

# Arguments must match the sudoers rule exactly, or sudo asks for a password.
REFRESH_ARGS = ["zypper", "--non-interactive", "ref"]
UPGRADE_ARGS = ["zypper", "--non-interactive", UPGRADE_VERB]
DRY_RUN_ARGS = UPGRADE_ARGS + ["--dry-run"]

SUDOERS_CHECK_RULE = (
    "ALL ALL=(root) NOPASSWD: "
    f"/usr/bin/{' '.join(DRY_RUN_ARGS)}, /usr/bin/{' '.join(REFRESH_ARGS)}"
)
SUDOERS_UPGRADE_RULE = (
    f"{SUDOERS_CHECK_RULE}, /usr/bin/{' '.join(UPGRADE_ARGS)}, "
    "/usr/bin/flatpak update -y --system*"
)


def c_locale_env():
    # zypper output is parsed as English text, and sudo passes the locale through.
    return {**os.environ, "LC_ALL": "C.UTF-8", "LANGUAGE": ""}


def sudo_rule_exists(args):
    """Ask sudo whether args may run without a password, without running them."""
    cmd = ["sudo", "-n", "-l", f"/usr/bin/{args[0]}", *args[1:]]
    return subprocess.run(cmd, capture_output=True, text=True).returncode == 0
