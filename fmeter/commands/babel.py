import subprocess
from flask_script import (
    Manager,
    prompt_bool
)


from .shared import print_header
from .shared import PROJECT_DIR

TRANSLATIONS_DIR = "fmeter/translations"
babel_commands = Manager(usage="manage.py static {build,install,init}")


@babel_commands.command
def extract():
    print_header("Extracting strings from source")
    subprocess.call(
        ["pybabel", "extract", "-F", "babel.cfg", "-o", "messages.pot", "."],
        cwd=PROJECT_DIR
    )


@babel_commands.command
def update():
    print_header("Update dictionary")
    subprocess.call(
        ["pybabel", "update", "-i", "messages.pot", "-d", TRANSLATIONS_DIR],
        cwd=PROJECT_DIR
    )


@babel_commands.command
def compile():
    print_header("Compiling changes in the dictionary")
    subprocess.call(
        ["pybabel", "compile", "-d", TRANSLATIONS_DIR],
        cwd=PROJECT_DIR
    )


@babel_commands.command
def translate():
    extract()
    update()

    print_header("Now translate the strings located in 'fmeter/translations'")

    if prompt_bool("Compile the changes in the dictionary?", default=True):
        compile()
