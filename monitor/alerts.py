"""
告警模块：监控阈值告警
"""

from typing import Dict, List, Optional, Callable
from datetime import datetime
from enum import Enum


class AlertLevel(Enum):
    """告警级别"""
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class Alert:
    """告警对象"""

    def __init__(self, level: AlertLevel, metric: str, message: str, value: float, threshold: float):
        self.level = level
        self.metric = metric
        self.message = message
        self.value = value
        self.threshold = threshold
        self.timestamp = datetime.now().isoformat()

    def __str__(self):
        return f"[{self.level.value}] {self.timestamp} - {self.metric}: {self.message} (当前值: {self.value}, 阈值: {self.threshold})"

    def to_dict(self) -> Dict:
        return {
            "level": self.level.value,
            "metric": self.metric,
            "message": self.message,
            "value": self.value,
            "threshold": self.threshold,
            "timestamp": self.timestamp
        }


class AlertManager:
    """告警管理器"""

    def __init__(self):
        self.thresholds = {
            "cpu_percent": {"warning": 70.0, "critical": 90.0},
            "memory_percent": {"warning": 75.0, "critical": 90.0},
            "gpu_memory_percent": {"warning": 80.0, "critical": 95.0},
            "gpu_utilization": {"warning": 85.0, "critical": 95.0},
            "temperature": {"warning": 75.0, "critical": 85.0},
        }
        self.alerts_history: List[Alert] = []
        self.callbacks: List[Callable] = []

    def set_threshold(self, metric: str, warning: Optional[float] = None, critical: Optional[float] = None):
        """
        设置监控阈值

        Args:
            metric: 监控指标名称
            warning: 警告阈值
            critical: 严重告警阈值
        """
        if metric not in self.thresholds:
            self.thresholds[metric] = {}

        if warning is not None:
            self.thresholds[metric]["warning"] = warning
        if critical is not None:
            self.thresholds[metric]["critical"] = critical

    def add_callback(self, callback: Callable[[Alert], None]):
        """
        添加告警回调函数

        Args:
            callback: 告警触发时的回调函数
        """
        self.callbacks.append(callback)

    def check_metric(self, metric: str, value: float) -> Optional[Alert]:
        """
        检查单个指标是否超过阈值

        Args:
            metric: 指标名称
            value: 当前值

        Returns:
            如果触发告警则返回Alert对象，否则返回None
        """
        if metric not in self.thresholds:
            return None

        thresholds = self.thresholds[metric]
        alert = None

        if "critical" in thresholds and value >= thresholds["critical"]:
            alert = Alert(
                level=AlertLevel.CRITICAL,
                metric=metric,
                message=f"{metric} 达到严重告警级别",
                value=value,
                threshold=thresholds["critical"]
            )
        elif "warning" in thresholds and value >= thresholds["warning"]:
            alert = Alert(
                level=AlertLevel.WARNING,
                metric=metric,
                message=f"{metric} 达到警告级别",
                value=value,
                threshold=thresholds["warning"]
            )

        if alert:
            self.alerts_history.append(alert)
            self._trigger_callbacks(alert)

        return alert

    def check_metrics(self, metrics: Dict) -> List[Alert]:
        """
        检查所有监控指标

        Args:
            metrics: 监控指标字典

        Returns:
            触发的告警列表
        """
        alerts = []

        # 检查CPU
        if "system" in metrics and "cpu" in metrics["system"]:
            cpu = metrics["system"]["cpu"]
            alert = self.check_metric("cpu_percent", cpu.get("cpu_percent_total", 0))
            if alert:
                alerts.append(alert)

        # 检查内存
        if "system" in metrics and "memory" in metrics["system"]:
            mem = metrics["system"]["memory"]
            alert = self.check_metric("memory_percent", mem.get("memory_percent", 0))
            if alert:
                alerts.append(alert)

        # 检查GPU
        if "gpu" in metrics:
            for gpu in metrics["gpu"]:
                if "error" not in gpu:
                    # 检查显存
                    alert = self.check_metric("gpu_memory_percent", gpu.get("memory_percent", 0))
                    if alert:
                        alerts.append(alert)

                    # 检查GPU利用率
                    alert = self.check_metric("gpu_utilization", gpu.get("gpu_utilization_percent", 0))
                    if alert:
                        alerts.append(alert)

                    # 检查温度
                    if gpu.get("temperature_c"):
                        alert = self.check_metric("temperature", gpu["temperature_c"])
                        if alert:
                            alerts.append(alert)

        return alerts

    def _trigger_callbacks(self, alert: Alert):
        """触发所有回调函数"""
        for callback in self.callbacks:
            try:
                callback(alert)
            except Exception as e:
                print(f"告警回调执行失败: {e}")

    def get_alerts(self, level: Optional[AlertLevel] = None) -> List[Alert]:
        """
        获取告警历史

        Args:
            level: 筛选告警级别，None表示获取所有

        Returns:
            告警列表
        """
        if level is None:
            return self.alerts_history
        return [a for a in self.alerts_history if a.level == level]

    def clear_alerts(self):
        """清空告警历史"""
        self.alerts_history.clear()

    def get_summary(self) -> Dict:
        """获取告警统计摘要"""
        return {
            "total": len(self.alerts_history),
            "critical": len([a for a in self.alerts_history if a.level == AlertLevel.CRITICAL]),
            "warning": len([a for a in self.alerts_history if a.level == AlertLevel.WARNING]),
            "info": len([a for a in self.alerts_history if a.level == AlertLevel.INFO]),
        }
