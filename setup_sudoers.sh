#!/bin/sh
# Lets the current user run exactly these two commands as root without a password:
#   /usr/bin/pmset -a disablesleep 0
#   /usr/bin/pmset -a disablesleep 1
# Nothing else is allowed. Undo with: sudo rm /etc/sudoers.d/caff
set -eu
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
printf '%s ALL=(root) NOPASSWD: /usr/bin/pmset -a disablesleep 0, /usr/bin/pmset -a disablesleep 1\n' "$(id -un)" > "$tmp"
sudo /usr/sbin/visudo -cf "$tmp"  # refuse to install anything sudo can't parse
sudo /usr/bin/install -m 0440 -o root -g wheel "$tmp" /etc/sudoers.d/caff
echo "Installed /etc/sudoers.d/caff"
