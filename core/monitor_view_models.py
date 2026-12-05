from dataclasses import dataclass


@dataclass(frozen=True)
class StaticMonitorView:
    system_info: dict
    cpu_info: dict
    gpu_names: list
    gpu_mode: str


@dataclass(frozen=True)
class PillowStatusView:
    state: str
    text: str


@dataclass(frozen=True)
class RuntimeMonitorView:
    cpu_percents: list
    cpu_temperature: float | None
    memory: dict
    disk: dict | None
    gpu_stats: list | None
    pillow_status: PillowStatusView
    cpu_ids: list | None = None
