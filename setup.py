from setuptools import setup

APP = ['main.py']
APP_NAME = 'AutoClicker'

OPTIONS = {
    'argv_emulation': True,
    'packages': ['requests', 'pynput'],
    'plist': {
        'CFBundleName': APP_NAME,
        'CFBundleDisplayName': APP_NAME,
        'CFBundleIdentifier': 'com.lulu.autoclicker',
        'CFBundleVersion': '0.1.0',
    },
}

setup(
    app=APP,
    name=APP_NAME,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)