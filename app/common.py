import logging

import app


class LoggableMixin(object):

    loggers = []

    def __init__(self) -> None:
        super().__init__()
        self.logger = self.create_logger()

        if self.distinguised_name not in self.loggers:
            fh = self.create_file_handler()
            self.logger.addHandler(fh)
            self.loggers.append(self.distinguised_name)
        # app.kernel().app.logger.addHandler(fh)
        # app.kernel().app.logger.addHandler(self.logger)


    def create_logger(self, level=logging.DEBUG) -> logging.Logger:
        logger = logging.getLogger(self.distinguised_name)
        logger.setLevel(level=level)
        return logger

    def create_file_handler(self, level=logging.DEBUG) -> logging.FileHandler:
        fh = logging.FileHandler('%s/%s.log' % (app.kernel().app.config['LOG_FOLDER'], self.distinguised_name))
        fh.setLevel(level=level)
        formatter = logging.Formatter(self.formatter_string)
        fh.setFormatter(formatter)
        return fh

    @property
    def formatter_string(self) -> str:
        return '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

    @property
    def distinguised_name(self) -> str:
        """
        Textual id of the queue.
        :return:
        """
        return str(self)
