"""
监控系统测试脚本
模拟高负载场景并测试监控功能
"""

import time
import numpy as np
from monitor import SystemMonitor, GPUMonitor, Dashboard


def simulate_cpu_load(duration: float = 5.0):
    """
    模拟CPU高负载

    Args:
        duration: 持续时间（秒）
    """
    print(f"\n[测试] 模拟CPU高负载 ({duration}秒)...")
    end_time = time.time() + duration

    def cpu_intensive_task():
        result = 0
        for i in range(1000000):
            result += i ** 2
        return result

    while time.time() < end_time:
        cpu_intensive_task()

    print("[测试] CPU负载测试完成")


def simulate_memory_load(size_mb: int = 500):
    """
    模拟内存占用

    Args:
        size_mb: 占用内存大小（MB）
    """
    print(f"\n[测试] 模拟内存占用 ({size_mb} MB)...")

    # 创建大数组占用内存
    data = []
    for i in range(size_mb):
        # 每次分配1MB
        arr = np.random.random(1024 * 256)  # 256 * 1024 * 8 bytes ≈ 2MB
        data.append(arr)

    print(f"[测试] 已分配约 {size_mb * 2} MB 内存")
    return data


def simulate_gpu_load():
    """
    模拟GPU负载（如果可用）
    """
    print("\n[测试] 尝试模拟GPU负载...")

    try:
        import torch
        if torch.cuda.is_available():
            device = torch.device("cuda:0")
            print(f"[测试] 检测到CUDA设备: {torch.cuda.get_device_name(0)}")

            # 创建大矩阵进行计算
            size = 5000
            a = torch.randn(size, size, device=device)
            b = torch.randn(size, size, device=device)

            print("[测试] 执行矩阵乘法...")
            for i in range(5):
                c = torch.matmul(a, b)
                print(f"  迭代 {i+1}/5 完成")

            print(f"[测试] GPU显存使用: {torch.cuda.memory_allocated()/1024**3:.2f} GB")
            return a, b, c
        else:
            print("[测试] 未检测到CUDA设备")
            return None
    except ImportError:
        print("[测试] PyTorch未安装，跳过GPU负载测试")
        return None


def test_system_monitor():
    """测试系统监控器"""
    print("\n" + "="*80)
    print("测试 1: 系统监控器 (SystemMonitor)")
    print("="*80)

    monitor = SystemMonitor()

    # 测试CPU监控
    print("\n[测试] 获取CPU信息...")
    cpu_info = monitor.get_cpu_info()
    print(f"  CPU总利用率: {cpu_info['cpu_percent_total']}%")
    print(f"  CPU核心数: {cpu_info['cpu_count_logical']}")

    # 测试内存监控
    print("\n[测试] 获取内存信息...")
    mem_info = monitor.get_memory_info()
    print(f"  内存使用率: {mem_info['memory_percent']}%")
    print(f"  已用内存: {mem_info['memory_used_gb']} GB")

    # 测试进程监控
    print("\n[测试] 获取进程信息...")
    proc_info = monitor.get_process_info()
    print(f"  进程PID: {proc_info['pid']}")
    print(f"  进程内存: {proc_info['memory_rss_mb']} MB")


def test_gpu_monitor():
    """测试GPU监控器"""
    print("\n" + "="*80)
    print("测试 2: GPU监控器 (GPUMonitor)")
    print("="*80)

    monitor = GPUMonitor()

    if monitor.gpu_available:
        print(f"\n[测试] 检测到 {monitor.device_count} 个GPU设备")

        gpu_info = monitor.get_all_gpus_info()
        for gpu in gpu_info:
            if 'error' not in gpu:
                print(f"\nGPU {gpu['device_id']}: {gpu['name']}")
                print(f"  显存: {gpu['memory_used_gb']} / {gpu['memory_total_gb']} GB")
                print(f"  利用率: {gpu['gpu_utilization_percent']}%")
    else:
        print("\n[测试] GPU监控不可用")


def test_dashboard():
    """测试仪表板"""
    print("\n" + "="*80)
    print("测试 3: 监控仪表板 (Dashboard)")
    print("="*80)

    dashboard = Dashboard(log_file="monitor_test.log")

    print("\n[测试] 收集并显示监控指标...")
    metrics = dashboard.collect_metrics()
    dashboard.print_metrics(metrics)

    print("\n[测试] 导出监控摘要...")
    summary = dashboard.export_summary()
    print("摘要:")
    for key, value in summary.items():
        print(f"  {key}: {value}")


def test_load_monitoring():
    """测试负载监控"""
    print("\n" + "="*80)
    print("测试 4: 负载监控测试")
    print("="*80)

    dashboard = Dashboard()

    # 基线监控
    print("\n[测试] 1. 基线状态监控...")
    dashboard.print_metrics()

    # CPU负载测试
    print("\n[测试] 2. CPU负载监控...")
    simulate_cpu_load(duration=3.0)
    time.sleep(1)
    dashboard.print_metrics()

    # 内存负载测试
    print("\n[测试] 3. 内存负载监控...")
    mem_data = simulate_memory_load(size_mb=200)
    time.sleep(1)
    dashboard.print_metrics()

    # GPU负载测试
    print("\n[测试] 4. GPU负载监控...")
    gpu_data = simulate_gpu_load()
    if gpu_data is not None:
        time.sleep(1)
        dashboard.print_metrics()

    # 清理内存
    del mem_data
    if gpu_data is not None:
        del gpu_data


def test_continuous_monitoring():
    """测试连续监控"""
    print("\n" + "="*80)
    print("测试 5: 连续监控测试 (10秒)")
    print("="*80)

    dashboard = Dashboard(log_file="continuous_monitor.log")

    print("\n[提示] 连续监控将运行10秒，每2秒采集一次数据")
    print("[提示] 按 Ctrl+C 可以提前停止\n")

    dashboard.start_monitoring(interval=2.0, duration=10.0)

    print("\n[测试] 连续监控测试完成")
    print("[测试] 监控日志已保存到: continuous_monitor.log")


def main():
    """主测试函数"""
    print("\n" + "="*80)
    print("Python可观测性监控系统 - 完整测试")
    print("="*80)

    try:
        # 运行所有测试
        test_system_monitor()
        time.sleep(1)

        test_gpu_monitor()
        time.sleep(1)

        test_dashboard()
        time.sleep(1)

        test_load_monitoring()
        time.sleep(1)

        test_continuous_monitoring()

        print("\n" + "="*80)
        print("所有测试完成!")
        print("="*80)

    except KeyboardInterrupt:
        print("\n\n[中断] 测试被用户中断")
    except Exception as e:
        print(f"\n[错误] 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
