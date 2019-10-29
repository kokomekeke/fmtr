import os
import subprocess
from flask_script import (
    Manager,
)

from .shared import print_header
from .shared import FMETER_DIR

STATIC_PATH = os.path.join(FMETER_DIR, "static")

static_commands = Manager(usage="manage.py babel {fetch,add,compile}")


@static_commands.command
def build():
    print_header("Building static assets")
    subprocess.call(
        ["npm", "run", "rollup:linux"],
        cwd=STATIC_PATH
    )


@static_commands.command
def install():
    print_header("Fetching static assets from NPM")
    subprocess.call(
        ["npm", "install"],
        cwd=STATIC_PATH
    )


@static_commands.command
def init():
    install()
    build()
