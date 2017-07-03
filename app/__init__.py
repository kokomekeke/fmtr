from flask import Flask, request, url_for
from app.kernel import Server, Shell
from app.dbseeder import DbSeeder


class KernelRegistry:
    commands = {}
    current_kernel = None

    def set_current_kernel(self, _kernel):
        self.current_kernel = _kernel

    def get_current_kernel(self):
        return self.current_kernel

kernel_registry = KernelRegistry()


def kernel():
    global kernel_registry
    return kernel_registry.get_current_kernel()


flask_app = Flask(__name__)
server = Server(flask_app, kernel_registry)
dbseed = DbSeeder(flask_app, kernel_registry)
shell = Shell(flask_app, kernel_registry, make_context=lambda: dict(flask_app=flask_app))


