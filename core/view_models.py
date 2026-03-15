from dataclasses import dataclass


@dataclass(frozen=True)
class StaticMonitorView:
    system_info: dict
    cpu_info: dict
    gpu_names: list
    gpu_mode: str


@dataclass(frozen=True)
class PillowStatusView:
    icon_data: bytes | None
    icon_size: tuple[int, int] | None
    text: str


@dataclass(frozen=True)
class RuntimeMonitorView:
    cpu_percents: list
    memory: dict
    disk: dict | None
    gpu_stats: list | None
    pillow_status: PillowStatusView
