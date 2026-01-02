"""
报告生成模块：生成HTML和CSV格式的监控报告
"""

import json
import csv
from typing import List, Dict
from datetime import datetime
from pathlib import Path


class Reporter:
    """监控报告生成器"""

    @staticmethod
    def export_to_csv(metrics_list: List[Dict], output_file: str):
        """
        导出监控数据到CSV文件

        Args:
            metrics_list: 监控数据列表
            output_file: 输出文件路径
        """
        if not metrics_list:
            return

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # 写入表头
            writer.writerow([
                'Timestamp',
                'CPU %',
                'Memory %',
                'Memory Used (GB)',
                'Memory Total (GB)',
                'Process PID',
                'Process Memory (MB)',
                'GPU Count',
                'GPU Memory %',
                'GPU Utilization %'
            ])

            # 写入数据
            for metrics in metrics_list:
                cpu_percent = metrics.get('system', {}).get('cpu', {}).get('cpu_percent_total', 0)
                mem = metrics.get('system', {}).get('memory', {})
                proc = metrics.get('system', {}).get('process', {})

                gpu_mem_percent = 0
                gpu_util_percent = 0
                gpu_count = 0

                if 'gpu' in metrics and metrics['gpu']:
                    valid_gpus = [g for g in metrics['gpu'] if 'error' not in g]
                    gpu_count = len(valid_gpus)
                    if valid_gpus:
                        gpu_mem_percent = sum(g.get('memory_percent', 0) for g in valid_gpus) / len(valid_gpus)
                        gpu_util_percent = sum(g.get('gpu_utilization_percent', 0) for g in valid_gpus) / len(valid_gpus)

                writer.writerow([
                    metrics.get('timestamp', ''),
                    f"{cpu_percent:.2f}",
                    f"{mem.get('memory_percent', 0):.2f}",
                    f"{mem.get('memory_used_gb', 0):.2f}",
                    f"{mem.get('memory_total_gb', 0):.2f}",
                    proc.get('pid', ''),
                    f"{proc.get('memory_rss_mb', 0):.2f}",
                    gpu_count,
                    f"{gpu_mem_percent:.2f}",
                    f"{gpu_util_percent:.2f}"
                ])

    @staticmethod
    def generate_html_report(metrics_list: List[Dict], output_file: str, title: str = "监控报告"):
        """
        生成HTML格式的监控报告

        Args:
            metrics_list: 监控数据列表
            output_file: 输出文件路径
            title: 报告标题
        """
        if not metrics_list:
            return

        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{ font-size: 32px; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; font-size: 14px; }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .summary-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .summary-card h3 {{ color: #666; font-size: 14px; margin-bottom: 10px; }}
        .summary-card .value {{ font-size: 32px; font-weight: bold; color: #667eea; }}
        .summary-card .unit {{ font-size: 14px; color: #999; margin-left: 5px; }}
        .content {{ padding: 30px; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e0e0e0;
        }}
        th {{
            background: #f5f5f5;
            font-weight: 600;
            color: #333;
        }}
        tr:hover {{ background: #f9f9f9; }}
        .status-good {{ color: #10b981; }}
        .status-warning {{ color: #f59e0b; }}
        .status-critical {{ color: #ef4444; }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #999;
            font-size: 12px;
            border-top: 1px solid #e0e0e0;
        }}
        .chart-placeholder {{
            background: #f5f5f5;
            padding: 40px;
            text-align: center;
            color: #999;
            border-radius: 8px;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
            <p>生成时间: {generation_time}</p>
        </div>

        <div class="summary">
            {summary_cards}
        </div>

        <div class="content">
            <h2>详细监控数据</h2>
            <table>
                <thead>
                    <tr>
                        <th>时间</th>
                        <th>CPU %</th>
                        <th>内存 %</th>
                        <th>已用内存 (GB)</th>
                        <th>进程内存 (MB)</th>
                        <th>GPU数量</th>
                        <th>状态</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows}
                </tbody>
            </table>
        </div>

        <div class="footer">
            <p>Python 可观测性监控系统 | Generated by python-observability-monitor</p>
        </div>
    </div>
</body>
</html>
"""

        # 计算摘要统计
        cpu_values = []
        mem_values = []
        for m in metrics_list:
            cpu_values.append(m.get('system', {}).get('cpu', {}).get('cpu_percent_total', 0))
            mem_values.append(m.get('system', {}).get('memory', {}).get('memory_percent', 0))

        avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else 0
        avg_mem = sum(mem_values) / len(mem_values) if mem_values else 0
        max_cpu = max(cpu_values) if cpu_values else 0
        max_mem = max(mem_values) if mem_values else 0

        # 获取总内存
        total_mem = metrics_list[0].get('system', {}).get('memory', {}).get('memory_total_gb', 0) if metrics_list else 0

        # 生成摘要卡片
        summary_cards = f"""
            <div class="summary-card">
                <h3>平均 CPU 使用率</h3>
                <div class="value">{avg_cpu:.1f}<span class="unit">%</span></div>
            </div>
            <div class="summary-card">
                <h3>峰值 CPU 使用率</h3>
                <div class="value">{max_cpu:.1f}<span class="unit">%</span></div>
            </div>
            <div class="summary-card">
                <h3>平均内存使用率</h3>
                <div class="value">{avg_mem:.1f}<span class="unit">%</span></div>
            </div>
            <div class="summary-card">
                <h3>总内存</h3>
                <div class="value">{total_mem:.1f}<span class="unit">GB</span></div>
            </div>
            <div class="summary-card">
                <h3>监控数据点</h3>
                <div class="value">{len(metrics_list)}<span class="unit">条</span></div>
            </div>
        """

        # 生成表格行
        table_rows = ""
        for m in metrics_list[-50:]:  # 只显示最近50条
            timestamp = m.get('timestamp', '')[:19]
            cpu = m.get('system', {}).get('cpu', {}).get('cpu_percent_total', 0)
            mem = m.get('system', {}).get('memory', {})
            proc = m.get('system', {}).get('process', {})

            mem_percent = mem.get('memory_percent', 0)
            mem_used = mem.get('memory_used_gb', 0)
            proc_mem = proc.get('memory_rss_mb', 0)

            gpu_count = 0
            if 'gpu' in m:
                gpu_count = len([g for g in m['gpu'] if 'error' not in g])

            # 状态判断
            status_class = "status-good"
            status_text = "正常"
            if cpu > 90 or mem_percent > 90:
                status_class = "status-critical"
                status_text = "严重"
            elif cpu > 70 or mem_percent > 75:
                status_class = "status-warning"
                status_text = "警告"

            table_rows += f"""
                <tr>
                    <td>{timestamp}</td>
                    <td>{cpu:.1f}%</td>
                    <td>{mem_percent:.1f}%</td>
                    <td>{mem_used:.2f}</td>
                    <td>{proc_mem:.2f}</td>
                    <td>{gpu_count}</td>
                    <td class="{status_class}">{status_text}</td>
                </tr>
            """

        # 生成最终HTML
        html_content = html_template.format(
            title=title,
            generation_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            summary_cards=summary_cards,
            table_rows=table_rows
        )

        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

    @staticmethod
    def load_metrics_from_log(log_file: str) -> List[Dict]:
        """
        从日志文件加载监控数据

        Args:
            log_file: 日志文件路径

        Returns:
            监控数据列表
        """
        metrics_list = []
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        metrics_list.append(json.loads(line))
        except Exception as e:
            print(f"加载日志文件失败: {e}")

        return metrics_list
