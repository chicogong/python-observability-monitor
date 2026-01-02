"""
高级功能示例：展示告警、报告生成和配置管理
"""

from monitor import Dashboard, AlertManager, Reporter, Config
import time


def alert_callback(alert):
    """告警回调函数"""
    print(f"\n🚨 告警触发: {alert}")


def example_1_basic_with_alerts():
    """示例1：基础监控 + 告警"""
    print("="*80)
    print("示例 1: 基础监控 + 告警功能")
    print("="*80)

    # 创建告警管理器
    alert_mgr = AlertManager()

    # 自定义告警阈值
    alert_mgr.set_threshold("cpu_percent", warning=20.0, critical=50.0)
    alert_mgr.set_threshold("memory_percent", warning=15.0, critical=25.0)

    # 添加告警回调
    alert_mgr.add_callback(alert_callback)

    # 创建仪表板
    dashboard = Dashboard()

    # 收集监控数据
    metrics = dashboard.collect_metrics()
    dashboard.print_metrics(metrics)

    # 检查告警
    alerts = alert_mgr.check_metrics(metrics)
    if alerts:
        print(f"\n⚠️  触发了 {len(alerts)} 个告警")
    else:
        print("\n✅ 所有指标正常，无告警")

    # 显示告警统计
    summary = alert_mgr.get_summary()
    print(f"\n告警统计: {summary}")


def example_2_monitoring_with_reports():
    """示例2：监控 + 自动生成报告"""
    print("\n" + "="*80)
    print("示例 2: 连续监控 + 自动生成报告")
    print("="*80)

    dashboard = Dashboard(log_file="monitoring_data.log")

    print("\n开始监控 10 秒...")
    dashboard.start_monitoring(interval=2.0, duration=10.0)

    # 从日志加载数据
    print("\n生成监控报告...")
    metrics_list = Reporter.load_metrics_from_log("monitoring_data.log")

    if metrics_list:
        # 生成HTML报告
        Reporter.generate_html_report(
            metrics_list,
            "monitoring_report.html",
            title="系统监控报告"
        )
        print(f"✅ HTML报告已生成: monitoring_report.html")

        # 生成CSV报告
        Reporter.export_to_csv(metrics_list, "monitoring_data.csv")
        print(f"✅ CSV报告已生成: monitoring_data.csv")

        # 显示统计
        print(f"\n📊 共收集 {len(metrics_list)} 条监控数据")


def example_3_config_management():
    """示例3：配置文件管理"""
    print("\n" + "="*80)
    print("示例 3: 配置文件管理")
    print("="*80)

    # 创建默认配置文件
    Config.create_default_config("my_config.json")

    # 加载配置
    config = Config("my_config.json")

    # 读取配置
    interval = config.get("monitoring.interval")
    cpu_warning = config.get("thresholds.cpu_percent.warning")

    print(f"\n当前配置:")
    print(f"  监控间隔: {interval} 秒")
    print(f"  CPU告警阈值: {cpu_warning}%")

    # 修改配置
    config.set("monitoring.interval", 5.0)
    config.set("thresholds.cpu_percent.warning", 60.0)

    # 保存配置
    config.save()
    print("\n✅ 配置已更新并保存")


def example_4_comprehensive():
    """示例4：综合示例 - 所有功能"""
    print("\n" + "="*80)
    print("示例 4: 综合示例 - 配置 + 监控 + 告警 + 报告")
    print("="*80)

    # 1. 加载配置
    config = Config("my_config.json")
    interval = config.get("monitoring.interval", 2.0)

    # 2. 创建告警管理器
    alert_mgr = AlertManager()
    alert_mgr.set_threshold("cpu_percent", warning=20.0, critical=80.0)
    alert_mgr.add_callback(lambda a: print(f"  [告警] {a.metric}: {a.value:.1f}% (阈值: {a.threshold}%)"))

    # 3. 创建仪表板
    dashboard = Dashboard(log_file="comprehensive_monitor.log")

    # 4. 监控循环
    print(f"\n开始综合监控 ({interval}秒间隔, 持续10秒)...\n")

    for i in range(5):
        metrics = dashboard.collect_metrics()

        # 检查告警
        alerts = alert_mgr.check_metrics(metrics)

        # 简化显示
        cpu = metrics['system']['cpu']['cpu_percent_total']
        mem = metrics['system']['memory']['memory_percent']
        print(f"[{i+1}/5] CPU: {cpu:5.1f}%  |  内存: {mem:5.1f}%  |  告警: {len(alerts)}")

        # 记录日志
        dashboard.log_to_file(metrics)

        if i < 4:
            time.sleep(interval)

    # 5. 生成报告
    print("\n生成综合报告...")
    metrics_list = Reporter.load_metrics_from_log("comprehensive_monitor.log")

    if metrics_list:
        Reporter.generate_html_report(
            metrics_list,
            "comprehensive_report.html",
            title="综合监控报告"
        )
        print(f"✅ 综合HTML报告: comprehensive_report.html")

    # 6. 显示告警摘要
    alert_summary = alert_mgr.get_summary()
    print(f"\n📊 告警统计: {alert_summary}")


def main():
    """主函数"""
    print("\n" + "="*80)
    print("Python 可观测性监控系统 - 高级功能演示")
    print("="*80)

    try:
        # 运行示例
        example_1_basic_with_alerts()
        time.sleep(1)

        example_2_monitoring_with_reports()
        time.sleep(1)

        example_3_config_management()
        time.sleep(1)

        example_4_comprehensive()

        print("\n" + "="*80)
        print("✅ 所有示例运行完成！")
        print("="*80)
        print("\n生成的文件:")
        print("  - monitoring_report.html (HTML监控报告)")
        print("  - monitoring_data.csv (CSV数据导出)")
        print("  - comprehensive_report.html (综合报告)")
        print("  - my_config.json (配置文件)")
        print("  - *.log (监控日志)")
        print()

    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
