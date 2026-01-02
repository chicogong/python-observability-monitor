"""
系统监控模块：监控CPU和内存使用情况
"""

import psutil
import time
from typing import Dict, Optional
from datetime import datetime


class SystemMonitor:
    """监控系统CPU和内存资源"""

    def __init__(self, interval: float = 1.0):
        """
        初始化系统监控器

        Args:
            interval: 监控间隔时间（秒）
        """
        self.interval = interval
        self.monitoring = False

    def get_cpu_info(self) -> Dict:
        """
        获取CPU使用信息

        Returns:
            包含CPU信息的字典
        """
        cpu_percent = psutil.cpu_percent(interval=0.1, percpu=True)
        cpu_freq = psutil.cpu_freq()

        return {
            "timestamp": datetime.now().isoformat(),
            "cpu_percent_total": psutil.cpu_percent(interval=0.1),
            "cpu_percent_per_core": cpu_percent,
            "cpu_count_logical": psutil.cpu_count(logical=True),
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "cpu_freq_current": cpu_freq.current if cpu_freq else None,
            "cpu_freq_min": cpu_freq.min if cpu_freq else None,
            "cpu_freq_max": cpu_freq.max if cpu_freq else None,
        }

    def get_memory_info(self) -> Dict:
        """
        获取内存使用信息

        Returns:
            包含内存信息的字典
        """
        virtual_mem = psutil.virtual_memory()
        swap_mem = psutil.swap_memory()

        return {
            "timestamp": datetime.now().isoformat(),
            "memory_total_gb": round(virtual_mem.total / (1024**3), 2),
            "memory_available_gb": round(virtual_mem.available / (1024**3), 2),
            "memory_used_gb": round(virtual_mem.used / (1024**3), 2),
            "memory_percent": virtual_mem.percent,
            "swap_total_gb": round(swap_mem.total / (1024**3), 2),
            "swap_used_gb": round(swap_mem.used / (1024**3), 2),
            "swap_percent": swap_mem.percent,
        }

    def get_process_info(self, pid: Optional[int] = None) -> Dict:
        """
        获取进程信息

        Args:
            pid: 进程ID，如果为None则获取当前进程信息

        Returns:
            包含进程信息的字典
        """
        try:
            process = psutil.Process(pid)
            with process.oneshot():
                mem_info = process.memory_info()
                cpu_percent = process.cpu_percent(interval=0.1)

                return {
                    "timestamp": datetime.now().isoformat(),
                    "pid": process.pid,
                    "name": process.name(),
                    "status": process.status(),
                    "cpu_percent": cpu_percent,
                    "memory_rss_mb": round(mem_info.rss / (1024**2), 2),
                    "memory_vms_mb": round(mem_info.vms / (1024**2), 2),
                    "memory_percent": round(process.memory_percent(), 2),
                    "num_threads": process.num_threads(),
                }
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            return {"error": str(e)}

    def get_all_metrics(self) -> Dict:
        """
        获取所有系统指标

        Returns:
            包含所有监控指标的字典
        """
        return {
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "process": self.get_process_info(),
        }
