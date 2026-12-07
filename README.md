# Caff

A menu bar app that toggles `caffeinate` and `pmset disablesleep`, and shows their state.

| Menu bar | Meaning |
|---|---|
| ☕ | caffeinate is running (the Mac stays awake) |
| 💻 | `pmset disablesleep` is on (the Mac stays awake even with the lid closed) |
| 💤 | Neither: normal sleep |

The menu has these toggles:

- **Keep awake (caffeinate)** starts or stops `caffeinate -i`, so the Mac and its apps keep running.
- **Keep screen on too** (off by default) adds `-d`, so the screen also stays on. Leave it off to let the screen sleep as usual while apps keep running.
- **Disable sleep, even with lid closed (pmset)** runs `pmset -a disablesleep 1` or `0`.
- **Allow sleep again at ≤15% on battery** is on by default. When the battery is at 15% or lower and the Mac is not plugged in, Caff stops caffeinate and runs `pmset -a disablesleep 0`. It checks every 30 seconds.
- **Open at login** (only in Caff.app) adds Caff to System Settings → General → Login Items, so it is always in the menu bar.

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

`pmset disablesleep` needs root. Run this once to let your user run exactly `pmset -a disablesleep 0` and `pmset -a disablesleep 1` without a password, and nothing else. It asks for your password and checks the rule with `visudo` before installing it:

```bash
./setup_sudoers.sh
```

Caff never asks for your password itself, so the battery check also works while you are away with the lid closed.

## Build and install Caff.app

```bash
.venv/bin/python setup.py py2app
```

This makes `dist/Caff.app`, a standalone app with its own Python inside. Quit Caff if it is running, then install it:

```bash
ditto dist/Caff.app /Applications/Caff.app && open /Applications/Caff.app
```

The app is signed only for this Mac (ad hoc). On another Mac, macOS will block it the first time: allow it in System Settings → Privacy & Security → Open Anyway. It is built for Apple silicon.

To run from source without building: `.venv/bin/python caff.py`.

## Safety

- Quitting Caff, logging out or shutting down stops caffeinate and turns `disablesleep` back off, so the Mac is never left unable to sleep.
- caffeinate is started with `-w <Caff's pid>`, so it exits by itself if Caff crashes or is killed.
- Commands run by absolute path with no shell, and no user input reaches them.
- Caff only stops the caffeinate process it started, never other ones.

## Uninstall

Turn off **Open at login** in Caff's menu, quit it, then:

```bash
sudo rm /etc/sudoers.d/caff
```

```bash
rm -rf /Applications/Caff.app
```
