"""
配置管理模块：管理监控系统配置
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class Config:
    """配置管理器"""

    DEFAULT_CONFIG = {
        "monitoring": {
            "interval": 2.0,
            "log_file": "monitor.log",
            "enable_alerts": True,
            "enable_logging": True
        },
        "thresholds": {
            "cpu_percent": {
                "warning": 70.0,
                "critical": 90.0
            },
            "memory_percent": {
                "warning": 75.0,
                "critical": 90.0
            },
            "gpu_memory_percent": {
                "warning": 80.0,
                "critical": 95.0
            },
            "gpu_utilization": {
                "warning": 85.0,
                "critical": 95.0
            },
            "temperature": {
                "warning": 75.0,
                "critical": 85.0
            }
        },
        "output": {
            "show_cpu_per_core": False,
            "show_swap": True,
            "show_gpu_processes": False,
            "color_output": True
        },
        "export": {
            "auto_export_html": False,
            "auto_export_csv": False,
            "export_interval": 100
        }
    }

    def __init__(self, config_file: Optional[str] = None):
        """
        初始化配置管理器

        Args:
            config_file: 配置文件路径，如果为None则使用默认配置
        """
        self.config_file = config_file
        self.config = self.DEFAULT_CONFIG.copy()

        if config_file and os.path.exists(config_file):
            self.load(config_file)

    def load(self, config_file: str):
        """
        从文件加载配置

        Args:
            config_file: 配置文件路径
        """
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                self._merge_config(user_config)
            self.config_file = config_file
        except Exception as e:
            print(f"加载配置文件失败: {e}，使用默认配置")

    def save(self, config_file: Optional[str] = None):
        """
        保存配置到文件

        Args:
            config_file: 配置文件路径，如果为None则使用初始化时的路径
        """
        file_path = config_file or self.config_file
        if not file_path:
            raise ValueError("未指定配置文件路径")

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置文件失败: {e}")

    def _merge_config(self, user_config: Dict):
        """递归合并用户配置到默认配置"""
        def merge(default, user):
            for key, value in user.items():
                if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                    merge(default[key], value)
                else:
                    default[key] = value

        merge(self.config, user_config)

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        获取配置值（支持点号路径）

        Args:
            key_path: 配置键路径，如 "monitoring.interval"
            default: 默认值

        Returns:
            配置值
        """
        keys = key_path.split('.')
        value = self.config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def set(self, key_path: str, value: Any):
        """
        设置配置值（支持点号路径）

        Args:
            key_path: 配置键路径，如 "monitoring.interval"
            value: 配置值
        """
        keys = key_path.split('.')
        config = self.config

        for key in keys[:-1]:
            if key not in config or not isinstance(config[key], dict):
                config[key] = {}
            config = config[key]

        config[keys[-1]] = value

    def get_all(self) -> Dict:
        """获取所有配置"""
        return self.config.copy()

    @staticmethod
    def create_default_config(output_file: str = "config.json"):
        """
        创建默认配置文件

        Args:
            output_file: 输出文件路径
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(Config.DEFAULT_CONFIG, f, indent=2, ensure_ascii=False)
        print(f"默认配置文件已创建: {output_file}")
