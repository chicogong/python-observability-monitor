"""
仪表板模块：展示和记录监控数据
"""

import json
import time
from typing import Optional, Dict
from datetime import datetime
from .system_monitor import SystemMonitor
from .gpu_monitor import GPUMonitor


class Dashboard:
    """监控数据仪表板"""

    def __init__(self, log_file: Optional[str] = None):
        """
        初始化仪表板

        Args:
            log_file: 日志文件路径，如果为None则不记录到文件
        """
        self.system_monitor = SystemMonitor()
        self.gpu_monitor = GPUMonitor()
        self.log_file = log_file
        self.monitoring = False

    def collect_metrics(self) -> Dict:
        """
        收集所有监控指标

        Returns:
            包含所有指标的字典
        """
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "system": self.system_monitor.get_all_metrics(),
            "gpu": self.gpu_monitor.get_all_gpus_info()
        }
        return metrics

    def print_metrics(self, metrics: Optional[Dict] = None):
        """
        打印监控指标到控制台

        Args:
            metrics: 监控指标字典，如果为None则重新收集
        """
        if metrics is None:
            metrics = self.collect_metrics()

        print("\n" + "="*80)
        print(f"监控时间: {metrics['timestamp']}")
        print("="*80)

        # CPU信息
        cpu = metrics['system']['cpu']
        print(f"\n[CPU]")
        print(f"  总利用率: {cpu['cpu_percent_total']:.2f}%")
        print(f"  物理核心: {cpu['cpu_count_physical']} | 逻辑核心: {cpu['cpu_count_logical']}")
        if cpu['cpu_freq_current']:
            print(f"  频率: {cpu['cpu_freq_current']:.2f} MHz")

        # 内存信息
        mem = metrics['system']['memory']
        print(f"\n[内存]")
        print(f"  使用率: {mem['memory_percent']:.2f}%")
        print(f"  已用: {mem['memory_used_gb']} GB / 总计: {mem['memory_total_gb']} GB")
        print(f"  可用: {mem['memory_available_gb']} GB")
        if mem['swap_total_gb'] > 0:
            print(f"  交换分区: {mem['swap_used_gb']} GB / {mem['swap_total_gb']} GB ({mem['swap_percent']:.2f}%)")

        # 进程信息
        proc = metrics['system']['process']
        if 'error' not in proc:
            print(f"\n[当前进程]")
            print(f"  PID: {proc['pid']} | 名称: {proc['name']}")
            print(f"  CPU: {proc['cpu_percent']:.2f}% | 内存: {proc['memory_percent']:.2f}%")
            print(f"  RSS: {proc['memory_rss_mb']} MB | 线程数: {proc['num_threads']}")

        # GPU信息
        print(f"\n[GPU]")
        for gpu in metrics['gpu']:
            if 'error' in gpu:
                print(f"  {gpu['error']}")
            else:
                print(f"  GPU {gpu['device_id']}: {gpu['name']}")
                print(f"    显存使用率: {gpu['memory_percent']:.2f}%")
                print(f"    显存: {gpu['memory_used_gb']} GB / {gpu['memory_total_gb']} GB")
                print(f"    GPU利用率: {gpu['gpu_utilization_percent']}%")
                if gpu['temperature_c']:
                    print(f"    温度: {gpu['temperature_c']}°C")
                if gpu['power_usage_w']:
                    print(f"    功耗: {gpu['power_usage_w']} W / {gpu['power_limit_w']} W")

        print("="*80 + "\n")

    def log_to_file(self, metrics: Dict):
        """
        将监控指标记录到文件

        Args:
            metrics: 监控指标字典
        """
        if self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(metrics, ensure_ascii=False) + '\n')
            except Exception as e:
                print(f"写入日志文件失败: {e}")

    def start_monitoring(self, interval: float = 2.0, duration: Optional[float] = None):
        """
        开始持续监控

        Args:
            interval: 监控间隔（秒）
            duration: 监控持续时间（秒），None表示无限期
        """
        self.monitoring = True
        start_time = time.time()

        print(f"开始监控 (间隔: {interval}秒)")
        if duration:
            print(f"持续时间: {duration}秒")

        try:
            while self.monitoring:
                metrics = self.collect_metrics()
                self.print_metrics(metrics)
                self.log_to_file(metrics)

                if duration and (time.time() - start_time) >= duration:
                    break

                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n监控已停止")
        finally:
            self.monitoring = False

    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False

    def export_summary(self) -> Dict:
        """
        导出监控摘要

        Returns:
            监控摘要字典
        """
        metrics = self.collect_metrics()
        summary = {
            "timestamp": metrics['timestamp'],
            "cpu_usage": metrics['system']['cpu']['cpu_percent_total'],
            "memory_usage_percent": metrics['system']['memory']['memory_percent'],
            "memory_used_gb": metrics['system']['memory']['memory_used_gb'],
            "gpu_count": len([g for g in metrics['gpu'] if 'error' not in g]),
        }

        if metrics['gpu'] and 'error' not in metrics['gpu'][0]:
            summary['gpu_memory_usage'] = [
                {
                    "device": g['device_id'],
                    "used_gb": g['memory_used_gb'],
                    "percent": g['memory_percent']
                }
                for g in metrics['gpu'] if 'error' not in g
            ]

        return summary
