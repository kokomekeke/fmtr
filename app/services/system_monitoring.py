import os
import time
import threading
import platform
import datetime
import time
import psutil

from datetime import datetime

from .base import FlaskService


class SystemDiagnosticsService(FlaskService):
    DEFAULT_INTERVAL = 10
    SOCKETIO_CHANNEL = 'system_diagnostics'

    def __init__(self, app=None):
        FlaskService.__init__(self, app=app)

        self.thread = threading.Thread(
            target=self.work,
            name=f"Thread[{ str(self) }]",
            daemon=True
        )
        self.thread.start()

    def __str__(self):
        return "<SystemDiagnosticsService>"

    @property
    def socketio(self):
        return self.app.extensions['socketio']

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
                disks.append(dict(
                    device=part.device,
                    total=self.bytes2human(usage.total),
                    used=self.bytes2human(usage.used),
                    free=self.bytes2human(usage.free),
                    usage_percent=int(usage.percent),
                    fs_type=part.fstype,
                    mountpoint=part.mountpoint
                ))

        return disks

    @property
    def cpu(self) -> dict:
        return dict(
            core_count=psutil.cpu_count(),
            load_percent=psutil.cpu_percent(),
            load_freq=round(psutil.cpu_freq().current / 1000, 2)
        )

    @property
    def os(self) -> dict:
        boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
        running_since = boot_time.isoformat(sep=" ")
        uptime_in_seconds = int(round(time.time() - psutil.boot_time()))
        uptime_formatted = "{:0>8}".format(str(datetime.timedelta(seconds=uptime_in_seconds)))

        operating_system, name, version, _, _, _ = platform.uname()
        version = version.split('-')[0]
        return dict(
            type=operating_system,
            version=version,
            name=name,
            uptime=uptime_formatted,
            running_since=running_since
        )

    @property
    def memory(self) -> dict:
        memory = psutil.virtual_memory()
        return dict(
            used=memory.used >> 30,
            total=memory.total >> 30,
            percent=memory.percentimport
        )

    @property
    def info(self) -> dict:
        """
        Endpoint provide information about the server, polled by <fmeter-workstation-info>
        :return:
        """
        return dict(
            os=self.os,
            cpu=self.cpu,
            memory=self.memory,
            disks=self.disks,
            db=self.app.extensions['<DbHandlerService>'].info
        )

    def work(self):
        while True:
            """
            Pushing SystemClock to Frontend over SocketIO.
            """
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, self.info)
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