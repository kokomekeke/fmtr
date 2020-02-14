import urllib
from flask import (
    url_for,
    current_app
)
from flask_script import (
    Manager,
    prompt_bool
)


from .shared import print_header


debug_commands = Manager(usage="manage.py debug {routes}")


@debug_commands.command
def routes():
    print_header("Registered routes: ")

    output = []
    for rule in current_app.url_map.iter_rules():

        options = {}
        for arg in rule.arguments:
            options[arg] = "[{0}]".format(arg)

        methods = ','.join(rule.methods)
        url = url_for(rule.endpoint, **options)

        line = urllib.parse.unquote("{:50s} {:20s} {}".format(rule.endpoint, methods, url))
        output.append(line)

    for line in sorted(output):
        print(line)
