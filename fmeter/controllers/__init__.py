from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from fmeter.kernel import Kernel

import fmeter
from flask_classful import FlaskView


class BaseView(FlaskView):

    @property
    def logger(self):
        return self.kernel.app.logger

    @property
    def kernel(self) -> 'Kernel':
        return fmeter.get_kernel()

    @property
    def app(self):
        return self.kernel.app


def register_base_views(app):

    from .eventlog import EventLogView
    from .measurements.measurements import (
        MeasureView,
        # MeasureRunView
    )

    EventLogView.register(app, base_class=BaseView)
    MeasureView.register(app, base_class=BaseView)
    # MeasureRunView.register(app, base_class=BaseView)

    app.logger.info(f'BaseViews registered')
