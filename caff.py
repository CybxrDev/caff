#!/usr/bin/env python3
"""Caff: a menu bar toggle for `caffeinate` and `pmset disablesleep`."""
import os
import re
import subprocess
import sys

import rumps
from AppKit import NSApplication, NSApplicationActivationPolicyAccessory
from Foundation import NSActivityUserInitiatedAllowingIdleSystemSleep, NSProcessInfo
from ServiceManagement import SMAppService, SMAppServiceStatusEnabled

CAFF = "Keep awake (caffeinate)"
SCREEN = "Keep screen on too"
LID = "Disable sleep, even with lid closed (pmset)"
GUARD = "Allow sleep again at ≤15% on battery"
LOGIN = "Open at login"
LOW_BATTERY = 15
SETUP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "setup_sudoers.sh")


def run(*cmd):
    # Absolute paths and no shell, so nothing from PATH or user input gets executed.
    return subprocess.run(cmd, capture_output=True, text=True, timeout=10)


def sleep_disabled():
    return re.search(r"SleepDisabled\s+1", run("/usr/bin/pmset", "-g").stdout) is not None


def set_sleep_disabled(on):
    # -n: never prompt. Works only with the two-command sudoers rule from setup_sudoers.sh.
    cmd = ("/usr/bin/sudo", "-n", "/usr/bin/pmset", "-a", "disablesleep", "1" if on else "0")
    return run(*cmd).returncode == 0


def low_battery():
    out = run("/usr/bin/pmset", "-g", "batt").stdout
    pct = re.search(r"(\d+)%", out)
    return "'Battery Power'" in out and pct is not None and int(pct.group(1)) <= LOW_BATTERY


class Caff(rumps.App):
    def __init__(self):
        super().__init__("Caff", quit_button=None)
        items = [CAFF, SCREEN, LID, None, GUARD, None]
        if getattr(sys, "frozen", False):  # only inside Caff.app, never for a bare python run
            login = rumps.MenuItem(LOGIN, callback=self.toggle_login)
            login.state = SMAppService.mainAppService().status() == SMAppServiceStatusEnabled
            items.append(login)
        self.menu = items + ["Quit"]
        self.menu[GUARD].state = True
        self.proc = None
        # Stop App Nap from delaying the battery check. This does not prevent sleep.
        self.activity = NSProcessInfo.processInfo().beginActivityWithOptions_reason_(
            NSActivityUserInitiatedAllowingIdleSystemSleep, "battery check")
        self.timer = rumps.Timer(self.tick, 30)
        self.timer.start()
        self.tick()

    def caffeinated(self):
        return self.proc is not None and self.proc.poll() is None

    def start_caffeinate(self):
        # -i: no idle sleep. -d: no display sleep. -w: exits on its own when this app exits, even after a crash.
        flags = "-di" if self.menu[SCREEN].state else "-i"
        self.proc = subprocess.Popen(["/usr/bin/caffeinate", flags, "-w", str(os.getpid())])

    def stop_caffeinate(self):
        if self.caffeinated():
            self.proc.terminate()
            self.proc.wait(5)
        self.proc = None

    def allow_sleep(self):
        self.stop_caffeinate()
        if sleep_disabled():
            set_sleep_disabled(False)

    def tick(self, _=None):
        if self.menu[GUARD].state and low_battery():
            self.allow_sleep()
        caff, lid = self.caffeinated(), sleep_disabled()
        self.menu[CAFF].state = caff
        self.menu[LID].state = lid
        self.title = ("☕" if caff else "") + ("💻" if lid else "") or "💤"

    @rumps.clicked(CAFF)
    def toggle_caffeinate(self, _):
        if self.caffeinated():
            self.stop_caffeinate()
        else:
            self.start_caffeinate()
        self.tick()

    @rumps.clicked(SCREEN)
    def toggle_screen(self, sender):
        sender.state = not sender.state
        if self.caffeinated():  # restart with the new flags
            self.stop_caffeinate()
            self.start_caffeinate()
        self.tick()

    @rumps.clicked(LID)
    def toggle_lid(self, _):
        if not set_sleep_disabled(not sleep_disabled()):
            rumps.alert("Caff needs a one-time setup",
                        f"Run this in Terminal, then try again:\n\nsh {SETUP}")
        self.tick()

    @rumps.clicked(GUARD)
    def toggle_guard(self, sender):
        sender.state = not sender.state
        self.tick()

    def toggle_login(self, sender):
        app = SMAppService.mainAppService()
        if sender.state:
            app.unregisterAndReturnError_(None)
        else:
            app.registerAndReturnError_(None)
        sender.state = app.status() == SMAppServiceStatusEnabled

    @rumps.clicked("Quit")
    def quit(self, _):
        rumps.quit_application()

    @rumps.events.before_quit  # Quit menu item, logout and shutdown
    def cleanup(self):
        self.allow_sleep()  # never leave the Mac unable to sleep once Caff is gone


if __name__ == "__main__":
    # Menu bar only: no Dock icon.
    NSApplication.sharedApplication().setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    Caff().run()
