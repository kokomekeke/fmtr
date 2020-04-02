import subprocess
import os
from flask_script import (
    Manager,
    prompt_bool
)

from .static import init as init_static


from .shared import print_header
from .shared import PROJECT_DIR


build_commands = Manager(usage="manage.py build {linux,windows}")


def pyinstaller():
    print_header("Building package with PyInstaller")
    subprocess.call(
        ['pyinstaller', 'fmeter.spec', '-y'],
        cwd=PROJECT_DIR
    )


def create_deb_package():
    print_header("Creating .deb package for Linux distribution")
    subprocess.call(
        ['fakeroot', 'dpkg-deb', '-b', '.', 'fmeter.deb'],
        cwd=os.path.join(PROJECT_DIR, 'distribution')
    )


@build_commands.command
def linux():
    init_static()
    pyinstaller()
    create_deb_package()
