import os
import threading
import platform
import datetime
import time
import psutil

from .base import FlaskExtension


class HostDiagnostics(FlaskExtension):
    DEFAULT_INTERVAL = 5
    SOCKETIO_CHANNEL = 'host_diagnostics'

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.thread = threading.Thread(
            target=self.work,
            name=f"Thread[<{self.__class__.__name__}>]",
            daemon=True
        )
        self.thread.start()

    @property
    def services(self) -> dict:
        from fmeter.service_requests import get_service_state
        return {
            'db_cleanup': get_service_state('db_cleanup'),
            'is_working': get_service_state('is_working'),
            'db_replication': get_service_state('db_replication'),
            'export': get_service_state('export')
        }

    @property
    def interval(self) -> int:
        return self.DEFAULT_INTERVAL

    @property
    def disks(self) -> list:
        disks = []

        for part in psutil.disk_partitions(all=False):
            if os.name == 'nt':
                if 'cdrom' in part.opts or part.fstype == '':
                    # skip cd-rom drives with no disk in it; they may raise
                    # ENOENT, pop-up a Windows GUI error for a non-ready
                    # partition or just hang.
                    continue
            usage = psutil.disk_usage(part.mountpoint)
            if (usage.total / (1024.0 ** 3)) > 50:  # Only consider disk larger than 50GB
                disks.append({
                   'device':        part.device,
                   'total':         self.bytes2human(usage.total),
                   'used':          self.bytes2human(usage.used),
                   'free':          self.bytes2human(usage.free),
                   'usage_percent': int(usage.percent),
                   'fs_type':       part.fstype,
                   'mountpoint':    part.mountpoint
                })

        return disks

    @property
    def cpu(self) -> dict:
        return {
            'core_count':   psutil.cpu_count(),
            'load_percent': psutil.cpu_percent(),
            'load_freq':    round(psutil.cpu_freq().current / 1000, 2)
        }

    @property
    def os(self) -> dict:
        boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
        running_since = boot_time.isoformat(sep=" ")
        uptime_in_seconds = int(round(time.time() - psutil.boot_time()))
        uptime_formatted = "{:0>8}".format(str(datetime.timedelta(seconds=uptime_in_seconds)))

        operating_system, name, version, _, _, _ = platform.uname()
        version = version.split('-')[0]
        return {
            'type':          operating_system,
            'version':       version,
            'name':          name,
            'uptime':        uptime_formatted,
            'running_since': running_since
        }

    @property
    def memory(self) -> dict:
        memory = psutil.virtual_memory()
        used = memory.used >> 30
        total = memory.total >> 30
        return {
            'used':    used,
            'total':   total,
            'percent': round(used / total * 100, 2)  # memory.percent
        }

    @property
    def db(self) -> dict:
        return self.app.extensions['db_handler'].state

    @property
    def state(self) -> dict:
        """
        Endpoint provide information about the server, polled by <fmeter-workstation-info>
        :return:
        """
        return {
            'os':                self.os,
            'cpu':               self.cpu,
            'memory':            self.memory,
            'disks':             self.disks,
            'db':                self.db,
            'services':          self.services
        }

    def work(self):
        while True:
            """
            Pushing Workstation state to Frontend over SocketIO.
            """
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, self.state)
            except BaseException as ex:
                self.logger.error(f"Unable to emit message ({ex}) on SocketIO")

            time.sleep(self.interval)

    @staticmethod
    def bytes2human(n):
        # http://code.activestate.com/recipes/578019
        # >>> bytes2human(10000)
        # '9.8K'
        # >>> bytes2human(100001221)
        # '95.4M'
        symbols = ('K', 'M', 'G', 'T', 'P', 'E', 'Z', 'Y')
        prefix = {}
        for i, s in enumerate(symbols):
            prefix[s] = 1 << (i + 1) * 10
        for s in reversed(symbols):
            if n >= prefix[s]:
                value = float(n) / prefix[s]
                return '%.1f %sB' % (value, s)
        return "%s B" % n