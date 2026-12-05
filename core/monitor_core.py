"""Embeddable monitoring service; no QWidget or window dependencies."""
from copy import copy
from dataclasses import replace
from PySide6.QtCore import QObject, QThread, QTimer, Signal, Slot

from core.monitor_session_logic import MonitorSessionLogic
from core.monitor_runtime_worker_logic import RuntimeWorker
from core.monitor_history import MonitorHistory


class MonitorCore(QObject):
    runtime_changed = Signal(object)
    language_changed = Signal(str)
    theme_changed = Signal(str)
    error = Signal(str)
    closed = Signal()
    request_sample = Signal()
    worker_language_changed = Signal(str)

    def __init__(self, parent=None, *, session=None, interval_ms=1500):
        super().__init__(parent)
        self.session = session if session is not None else MonitorSessionLogic()
        self.history = MonitorHistory()
        self.latest = None
        self._thread = None
        self._worker = None
        self._pending = False
        self._closing = False
        self._timer = QTimer(self)
        self._timer.setInterval(max(250, int(interval_ms)))
        self._timer.timeout.connect(self.refresh)

    @property
    def strings(self):
        return self.session.strings

    @property
    def current_theme(self):
        return self.session.current_theme

    @property
    def current_language(self):
        return self.session.current_language

    def get_static_view(self):
        return self.session.get_static_view()

    def get_language_options(self):
        return self.session.get_language_options()

    def set_theme(self, code):
        if code != self.current_theme:
            self.session.set_theme(code)
            self.theme_changed.emit(self.current_theme)

    def set_language(self, code):
        if code != self.current_language:
            self.session.set_language(code)
            self.worker_language_changed.emit(self.current_language)
            self.language_changed.emit(self.current_language)
            if self._timer.isActive():
                self.refresh()

    def _ensure_worker(self):
        if self._thread is not None:
            return
        thread = QThread(self)
        # Separate language/tick state, but reuse the single initialized
        # engine and static topology. Only the worker samples that engine.
        sampler = copy(self.session.controller)
        worker = RuntimeWorker(self.current_language, logic=sampler)
        worker.moveToThread(thread)
        self._thread, self._worker = thread, worker
        self.request_sample.connect(worker.sample)
        self.worker_language_changed.connect(worker.update_language)
        worker.runtime_ready.connect(self._receive)
        worker.sample_failed.connect(self._failed)
        thread.finished.connect(worker.deleteLater)
        thread.finished.connect(self._thread_finished)
        thread.start()

    @Slot()
    def start(self):
        if self._closing:
            return
        self._timer.start()
        self.refresh()

    @Slot()
    def stop(self):
        """Pause scheduled sampling; an in-flight sample may finish."""
        self._timer.stop()

    @Slot()
    def refresh(self):
        if self._closing or self._pending:
            return
        self._ensure_worker()
        self._pending = True
        self.request_sample.emit()

    @Slot(object)
    def _receive(self, view):
        self._pending = False
        if self._closing:
            return
        # Record raw readings once, not once per attached view.
        self.history.append(view, self.get_static_view().gpu_mode)
        if self.latest is not None:
            view = replace(view,
                           disk=self.latest.disk if view.disk is None else view.disk,
                           gpu_stats=self.latest.gpu_stats if view.gpu_stats is None else view.gpu_stats)
        self.latest = view
        self.runtime_changed.emit(view)

    @Slot(str)
    def _failed(self, message):
        self._pending = False
        if not self._closing:
            self.error.emit(message)

    def can_close(self):
        return self._thread is None or not self._thread.isRunning()

    def shutdown(self):
        """Terminal, cooperative shutdown. Return False if close must wait."""
        self.stop()
        self._closing = True
        if self._thread is None:
            return True
        self._thread.quit()
        # Do not terminate a worker sampling a device. Finished is delivered
        # to the owning event loop and allows the host to close safely.
        return not self._thread.isRunning()

    @Slot()
    def _thread_finished(self):
        thread = self._thread
        if thread is not None:
            thread.wait()
            self._thread = None
            self._worker = None
            thread.deleteLater()
        self._pending = False
        self.closed.emit()
