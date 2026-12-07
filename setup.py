# Builds dist/Caff.app:  .venv/bin/python setup.py py2app
from setuptools import setup

setup(
    name="Caff",
    app=["caff.py"],
    data_files=["setup_sudoers.sh"],
    options={"py2app": {"iconfile": "Caff.icns", "plist": {
        "CFBundleName": "Caff",
        "CFBundleIdentifier": "local.caff",
        "CFBundleShortVersionString": "1.0",
        "LSUIElement": True,  # menu bar only, no Dock icon
        "LSMinimumSystemVersion": "13.0",  # for Open at login
    }}},
)
