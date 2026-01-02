"""
Python Observability Monitor
监控系统资源：CPU、内存、GPU、显存
"""

from .system_monitor import SystemMonitor
from .gpu_monitor import GPUMonitor
from .dashboard import Dashboard

__version__ = "1.0.0"
__all__ = ["SystemMonitor", "GPUMonitor", "Dashboard"]
