"""
简单使用示例
"""

from monitor import Dashboard

# 创建仪表板实例
dashboard = Dashboard(log_file="monitor.log")

# 单次监控
print("=== 单次监控 ===")
metrics = dashboard.collect_metrics()
dashboard.print_metrics(metrics)

# 导出摘要
print("\n=== 监控摘要 ===")
summary = dashboard.export_summary()
for key, value in summary.items():
    print(f"{key}: {value}")

# 持续监控（取消注释以启用）
# print("\n=== 持续监控 (30秒) ===")
# dashboard.start_monitoring(interval=2.0, duration=30.0)
