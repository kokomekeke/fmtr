from flask import (
    url_for,
    current_app
)
from flask_script import (
    Manager,
    prompt_bool
)


from .shared import print_header


test_commands = Manager(usage="manage.py test {}")
