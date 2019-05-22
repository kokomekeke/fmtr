from flask import render_template
from flask import current_app
from flask_login import current_user


def register_error_views(app):
    """
    Registering error views, if DEBUG config flag is enabled then these are disabled.
    :return:
    """

    @app.errorhandler(500)
    def page_internal_server_error(e):
        current_app.logger.error(e)
        return render_template('500.html'), 500

    @app.errorhandler(404)
    def page_not_found(e):
        current_app.logger.error("404 error")
        return render_template('404.html'), 404

    @app.errorhandler(403)
    def page_forbidden(e):
        if hasattr(current_user, 'username'):
            current_app.logger.error("Access forbidden for user %s" % current_user.username)
        return render_template('403.html'), 403
