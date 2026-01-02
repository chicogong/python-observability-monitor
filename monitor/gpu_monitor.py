"""
GPU监控模块：监控GPU和显存使用情况
"""

from typing import Dict, List, Optional
from datetime import datetime


class GPUMonitor:
    """监控GPU和显存资源"""

    def __init__(self):
        """初始化GPU监控器"""
        self.gpu_available = False
        self.pynvml = None
        self._initialize_gpu()

    def _initialize_gpu(self):
        """初始化GPU监控库"""
        try:
            import pynvml
            self.pynvml = pynvml
            pynvml.nvmlInit()
            self.gpu_available = True
            self.device_count = pynvml.nvmlDeviceGetCount()
        except (ImportError, Exception) as e:
            self.gpu_available = False
            self.error_message = f"GPU监控不可用: {str(e)}"

    def get_gpu_info(self, device_id: int = 0) -> Dict:
        """
        获取指定GPU的信息

        Args:
            device_id: GPU设备ID

        Returns:
            包含GPU信息的字典
        """
        if not self.gpu_available:
            return {
                "error": self.error_message,
                "gpu_available": False
            }

        try:
            handle = self.pynvml.nvmlDeviceGetHandleByIndex(device_id)

            # GPU名称
            name = self.pynvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):
                name = name.decode('utf-8')

            # 内存信息
            mem_info = self.pynvml.nvmlDeviceGetMemoryInfo(handle)

            # GPU利用率
            utilization = self.pynvml.nvmlDeviceGetUtilizationRates(handle)

            # 温度
            try:
                temperature = self.pynvml.nvmlDeviceGetTemperature(
                    handle,
                    self.pynvml.NVML_TEMPERATURE_GPU
                )
            except:
                temperature = None

            # 功耗
            try:
                power_usage = self.pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0
                power_limit = self.pynvml.nvmlDeviceGetPowerManagementLimit(handle) / 1000.0
            except:
                power_usage = None
                power_limit = None

            return {
                "timestamp": datetime.now().isoformat(),
                "device_id": device_id,
                "name": name,
                "memory_total_gb": round(mem_info.total / (1024**3), 2),
                "memory_used_gb": round(mem_info.used / (1024**3), 2),
                "memory_free_gb": round(mem_info.free / (1024**3), 2),
                "memory_percent": round((mem_info.used / mem_info.total) * 100, 2),
                "gpu_utilization_percent": utilization.gpu,
                "memory_utilization_percent": utilization.memory,
                "temperature_c": temperature,
                "power_usage_w": round(power_usage, 2) if power_usage else None,
                "power_limit_w": round(power_limit, 2) if power_limit else None,
            }
        except Exception as e:
            return {
                "error": f"获取GPU信息失败: {str(e)}",
                "device_id": device_id
            }

    def get_all_gpus_info(self) -> List[Dict]:
        """
        获取所有GPU的信息

        Returns:
            包含所有GPU信息的列表
        """
        if not self.gpu_available:
            return [{
                "error": self.error_message,
                "gpu_available": False
            }]

        gpu_list = []
        for i in range(self.device_count):
            gpu_list.append(self.get_gpu_info(i))

        return gpu_list

    def get_gpu_processes(self, device_id: int = 0) -> List[Dict]:
        """
        获取指定GPU上运行的进程信息

        Args:
            device_id: GPU设备ID

        Returns:
            包含进程信息的列表
        """
        if not self.gpu_available:
            return [{
                "error": self.error_message
            }]

        try:
            handle = self.pynvml.nvmlDeviceGetHandleByIndex(device_id)
            processes = self.pynvml.nvmlDeviceGetComputeRunningProcesses(handle)

            process_list = []
            for proc in processes:
                process_list.append({
                    "pid": proc.pid,
                    "used_memory_mb": round(proc.usedGpuMemory / (1024**2), 2)
                })

            return process_list
        except Exception as e:
            return [{
                "error": f"获取GPU进程信息失败: {str(e)}"
            }]

    def __del__(self):
        """清理资源"""
        if self.gpu_available and self.pynvml:
            try:
                self.pynvml.nvmlShutdown()
            except:
                pass
