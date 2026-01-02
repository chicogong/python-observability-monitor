# Python 可观测性监控系统

一个功能强大的Python系统资源监控工具，用于实时监控CPU、内存、GPU和显存使用情况。

## 功能特性

### 核心监控
- **CPU监控**: 实时监控CPU利用率、频率、核心数等信息
- **内存监控**: 监控系统内存和交换分区使用情况
- **GPU监控**: 支持NVIDIA GPU的显存、利用率、温度、功耗监控
- **进程监控**: 监控当前进程的资源占用

### 高级功能 (v2.0+)
- **智能告警**: 自定义阈值告警，支持WARNING和CRITICAL级别
- **报告生成**: 自动生成HTML和CSV格式的监控报告
- **配置管理**: JSON配置文件支持，灵活配置监控参数
- **数据导出**: 支持JSON日志、CSV表格、HTML可视化报告
- **回调机制**: 告警触发时自动执行自定义回调函数

## 项目结构

```
python-observability-monitor/
├── monitor/                    # 监控模块
│   ├── __init__.py            # 包初始化
│   ├── system_monitor.py      # 系统监控（CPU、内存）
│   ├── gpu_monitor.py         # GPU监控（显存、利用率）
│   ├── dashboard.py           # 仪表板（数据展示和记录）
│   ├── alerts.py              # 告警管理（NEW）
│   ├── reporter.py            # 报告生成（NEW）
│   └── config.py              # 配置管理（NEW）
├── test_monitor.py            # 完整测试脚本
├── example.py                 # 简单使用示例
├── example_advanced.py        # 高级功能示例（NEW）
├── requirements.txt           # 依赖包列表
└── README.md                  # 项目文档
```

## 安装

### 1. 克隆仓库

```bash
git clone <repository-url>
cd python-observability-monitor
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 依赖说明

- **psutil**: 系统和进程监控
- **numpy**: 数值计算（用于测试）
- **pynvml**: NVIDIA GPU监控
- **torch**: （可选）用于GPU负载测试

## 快速开始

### 基础使用

```python
from monitor import Dashboard

# 创建监控仪表板
dashboard = Dashboard(log_file="monitor.log")

# 单次监控
metrics = dashboard.collect_metrics()
dashboard.print_metrics(metrics)

# 持续监控（每2秒采集一次，持续30秒）
dashboard.start_monitoring(interval=2.0, duration=30.0)
```

### 运行示例

```bash
# 简单示例
python3 example.py

# 高级功能示例（告警、报告、配置）
python3 example_advanced.py

# 完整测试（包含负载模拟）
python3 test_monitor.py
```

## v2.0 新功能快速入门

### 智能告警

```python
from monitor import Dashboard, AlertManager

# 创建告警管理器
alert_mgr = AlertManager()

# 自定义阈值
alert_mgr.set_threshold("cpu_percent", warning=70.0, critical=90.0)
alert_mgr.set_threshold("memory_percent", warning=75.0, critical=90.0)

# 添加告警回调
def on_alert(alert):
    print(f"⚠️ {alert.metric}: {alert.value}% (阈值: {alert.threshold}%)")

alert_mgr.add_callback(on_alert)

# 检查告警
dashboard = Dashboard()
metrics = dashboard.collect_metrics()
alerts = alert_mgr.check_metrics(metrics)
```

### HTML/CSV 报告生成

```python
from monitor import Dashboard, Reporter

# 收集监控数据
dashboard = Dashboard(log_file="data.log")
dashboard.start_monitoring(interval=2.0, duration=60.0)

# 生成报告
metrics_list = Reporter.load_metrics_from_log("data.log")
Reporter.generate_html_report(metrics_list, "report.html", title="系统监控报告")
Reporter.export_to_csv(metrics_list, "data.csv")
```

### 配置文件管理

```python
from monitor import Config

# 创建默认配置
Config.create_default_config("config.json")

# 加载配置
config = Config("config.json")

# 读取配置
interval = config.get("monitoring.interval")
cpu_threshold = config.get("thresholds.cpu_percent.warning")

# 修改并保存
config.set("monitoring.interval", 5.0)
config.save()
```

## 详细使用

### 1. 系统监控 (SystemMonitor)

监控CPU和内存资源：

```python
from monitor import SystemMonitor

monitor = SystemMonitor()

# 获取CPU信息
cpu_info = monitor.get_cpu_info()
print(f"CPU利用率: {cpu_info['cpu_percent_total']}%")

# 获取内存信息
mem_info = monitor.get_memory_info()
print(f"内存使用: {mem_info['memory_used_gb']} GB")

# 获取进程信息
proc_info = monitor.get_process_info()
print(f"进程内存: {proc_info['memory_rss_mb']} MB")
```

### 2. GPU监控 (GPUMonitor)

监控NVIDIA GPU资源：

```python
from monitor import GPUMonitor

monitor = GPUMonitor()

# 获取单个GPU信息
gpu_info = monitor.get_gpu_info(device_id=0)
print(f"GPU显存: {gpu_info['memory_used_gb']} / {gpu_info['memory_total_gb']} GB")

# 获取所有GPU信息
all_gpus = monitor.get_all_gpus_info()
for gpu in all_gpus:
    print(f"GPU {gpu['device_id']}: {gpu['name']}")

# 获取GPU进程信息
processes = monitor.get_gpu_processes(device_id=0)
```

### 3. 仪表板 (Dashboard)

统一的监控界面：

```python
from monitor import Dashboard

# 创建仪表板（可选日志文件）
dashboard = Dashboard(log_file="monitor.log")

# 收集所有指标
metrics = dashboard.collect_metrics()

# 打印到控制台
dashboard.print_metrics(metrics)

# 导出摘要
summary = dashboard.export_summary()

# 持续监控
dashboard.start_monitoring(
    interval=2.0,      # 每2秒采集一次
    duration=60.0      # 持续60秒（None表示无限期）
)
```

## 监控数据格式

### CPU信息

```json
{
  "timestamp": "2024-01-01T12:00:00",
  "cpu_percent_total": 45.2,
  "cpu_percent_per_core": [42.0, 48.5, 43.1, 47.8],
  "cpu_count_logical": 8,
  "cpu_count_physical": 4,
  "cpu_freq_current": 2400.0,
  "cpu_freq_min": 800.0,
  "cpu_freq_max": 3600.0
}
```

### 内存信息

```json
{
  "timestamp": "2024-01-01T12:00:00",
  "memory_total_gb": 16.0,
  "memory_available_gb": 8.5,
  "memory_used_gb": 7.5,
  "memory_percent": 46.9,
  "swap_total_gb": 8.0,
  "swap_used_gb": 0.0,
  "swap_percent": 0.0
}
```

### GPU信息

```json
{
  "timestamp": "2024-01-01T12:00:00",
  "device_id": 0,
  "name": "NVIDIA GeForce RTX 3090",
  "memory_total_gb": 24.0,
  "memory_used_gb": 12.5,
  "memory_free_gb": 11.5,
  "memory_percent": 52.08,
  "gpu_utilization_percent": 75,
  "memory_utilization_percent": 60,
  "temperature_c": 65,
  "power_usage_w": 280.5,
  "power_limit_w": 350.0
}
```

## 测试说明

运行完整测试套件：

```bash
python test_monitor.py
```

测试包括：
1. 系统监控器测试
2. GPU监控器测试
3. 仪表板功能测试
4. 负载监控测试（CPU、内存、GPU）
5. 连续监控测试

## 日志文件

监控数据会以JSON格式保存到日志文件（如果指定）：

```bash
# 查看日志
cat monitor.log

# 格式化查看
cat monitor.log | python -m json.tool
```

每行是一个完整的监控快照JSON对象。

## 使用场景

- **性能分析**: 分析程序运行时的资源占用
- **负载测试**: 监控系统在高负载下的表现
- **资源优化**: 识别资源瓶颈
- **GPU训练监控**: 监控深度学习训练过程中的GPU使用
- **系统健康检查**: 定期检查系统资源状态

## 注意事项

1. **GPU监控**: 需要安装NVIDIA驱动和`pynvml`库
2. **权限要求**: 某些监控功能可能需要管理员权限
3. **性能影响**: 频繁监控会消耗一定系统资源，建议间隔不小于0.5秒
4. **日志文件**: 长时间监控会产生较大日志文件，注意磁盘空间

## 常见问题

### Q: GPU监控不可用？
A: 确保已安装NVIDIA驱动和`pynvml`库，并且系统有NVIDIA GPU。

### Q: 监控数据不准确？
A: CPU和内存监控需要一定时间采样，建议设置合适的监控间隔。

### Q: 如何监控特定进程？
A: 使用`SystemMonitor.get_process_info(pid)`指定进程ID。

## 贡献

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 支持CPU、内存、GPU监控
- 支持数据记录和展示
- 完整的测试套件
