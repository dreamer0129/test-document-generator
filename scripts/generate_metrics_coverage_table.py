#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
该脚本用于自动生成年度指标与测试项覆盖关系表格
表格分为三个部分：
1. 序号，从1开始递增
2. 指标内容，从data/00-test-metrics文件夹中获取，文件名格式为XX-metric.yaml，每个文件中的指标内容作为一行
3. 测试项，从data/01-test-data文件夹中获取，从文件夹000开始，一直递归获取所有子文件夹中的文件，直到找到plan.yaml文件，该文件中的内容作为一个测试项

每个指标内容对应多个测试项，若某个测试项的metrics字段包含该指标文件名，则表示该测试项覆盖该指标。
"""

import sys
import yaml
from pathlib import Path
from typing import Dict, List
import re


class MetricsCoverageGenerator:
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.data_dir = self.project_root / "data"
        self.metrics_dir = self.data_dir / "00-test-metrics"
        self.test_data_dir = self.data_dir / "01-test-data"
        self.metrics: Dict[str, Dict] = {}
        self.test_items: List[Dict] = []

    def _normalize_yaml_content(self, content: str) -> str:
        """标准化YAML内容，修复常见的格式问题"""
        # 替换中文冒号为英文冒号
        content = content.replace('：', ':')

        lines = []
        for line in content.split('\n'):
            # 修复列表项格式：-X 转换为 - X
            if line.strip().startswith('-') and not line.strip().startswith('- '):
                indent = len(line) - len(line.lstrip())
                rest = line.lstrip()[1:].lstrip()
                line = ' ' * indent + '- ' + rest

            # 修复冒号后缺少空格的问题
            # 确保冒号后面有空格（但不是在列表项 - 后面）
            if ':' in line and not line.strip().startswith('-'):
                # 找到冒号的位置，确保后面有空格
                parts = line.split(':', 1)
                if len(parts) == 2:
                    key_part = parts[0]
                    value_part = parts[1]
                    # 如果值部分不是以空格开头，加上空格
                    if value_part and not value_part[0].isspace():
                        value_part = ' ' + value_part
                    line = key_part + ':' + value_part

            lines.append(line)

        return '\n'.join(lines)

    def load_metrics(self):
        """从00-test-metrics目录加载所有指标"""
        if not self.metrics_dir.exists():
            print(f"Warning: Metrics directory not found: {self.metrics_dir}")
            return

        for metric_file in sorted(self.metrics_dir.glob("*-metric.yaml")):
            try:
                with open(metric_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 标准化YAML内容
                    content = self._normalize_yaml_content(content)
                    metric_data = yaml.safe_load(content)
                    if metric_data:
                        # 使用文件名（去掉.yaml）作为key
                        metric_key = metric_file.stem
                        self.metrics[metric_key] = metric_data
            except Exception as e:
                print(f"Error loading metric file {metric_file}: {e}")

    def find_plan_files(self, directory: Path = None) -> List[Path]:
        """递归查找所有plan.yaml文件"""
        if directory is None:
            directory = self.test_data_dir

        plan_files = []

        if not directory.exists():
            return plan_files

        # 递归遍历目录
        for item in directory.rglob("plan.yaml"):
            plan_files.append(item)

        return sorted(plan_files)

    def load_test_items(self):
        """从01-test-data目录加载所有测试项"""
        plan_files = self.find_plan_files()

        for plan_file in plan_files:
            try:
                with open(plan_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 标准化YAML内容
                    content = self._normalize_yaml_content(content)
                    test_item = yaml.safe_load(content)
                    if test_item:
                        test_item['_file_path'] = str(plan_file)
                        test_item['_dir_path'] = str(plan_file.parent)
                        self.test_items.append(test_item)
            except Exception as e:
                print(f"Error loading test item file {plan_file}: {e}")

    def get_test_items_for_metric(self, metric_key: str) -> List[Dict]:
        """获取与指定指标相关联的测试项"""
        related_items = []

        for test_item in self.test_items:
            # 从plan.yaml中获取metrics字段
            metrics_field = test_item.get('metrics', '')

            # metrics字段可能是单个文件名或多个文件名
            if isinstance(metrics_field, str):
                metrics_list = [m.strip() for m in metrics_field.split(',')]
            elif isinstance(metrics_field, list):
                metrics_list = metrics_field
            else:
                metrics_list = []

            # 检查metric_key是否在metrics列表中
            for m in metrics_list:
                # 移除.yaml扩展名进行比较
                m_clean = m.replace('.yaml', '').strip()
                if m_clean == metric_key.replace('.yaml', ''):
                    related_items.append(test_item)
                    break

        return related_items

    def generate_latex_table(self) -> str:
        """生成LaTeX表格"""
        latex_lines = []

        # 添加表格开始
        latex_lines.append("\\begin{table}[htbp]")
        latex_lines.append("\\centering")
        latex_lines.append("\\caption{XXXX与测试项覆盖性对照表}")
        # 表格列定义：序号列居中，其他列左对齐
        latex_lines.append("\\begin{tabularx}{\\textwidth}{|c|X|X|}")
        latex_lines.append("\\hline")
        # 表头行：所有列都居中对齐并加粗
        latex_lines.append("\\multicolumn{1}{|>{\\centering\\arraybackslash}c|}{\\textbf{序号}} & \\multicolumn{1}{|>{\\centering\\arraybackslash}X|}{\\textbf{合同/补充协议}} & \\multicolumn{1}{|>{\\centering\\arraybackslash}X|}{\\textbf{测试项}} \\\\")
        latex_lines.append("\\hline")

        # 按序号排序指标
        sorted_metrics = sorted(
            self.metrics.items(),
            key=lambda x: self._get_metric_index(x[1])
        )

        sequence_num = 1
        for metric_key, metric_data in sorted_metrics:
            # 获取指标内容
            metric_content = metric_data.get('content', '未命名指标')

            # 获取相关的测试项
            related_items = self.get_test_items_for_metric(metric_key)

            if not related_items:
                # 没有相关测试项的情况
                latex_lines.append(f"{sequence_num} & {metric_content} & 无 \\\\")
                latex_lines.append("\\hline")
            else:
                # 有多个测试项的情况，使用multirow合并指标列
                num_items = len(related_items)

                # 第一个测试项行，指标列使用multirow
                first_item = related_items[0]
                test_name = first_item.get('测试项名称', '未命名')
                test_id = first_item.get('标识', 'unknown')
                first_item_str = f"{test_name}({test_id})"

                if num_items == 1:
                    # 只有一个测试项，不需要multirow
                    latex_lines.append(f"{sequence_num} & {metric_content} & {first_item_str} \\\\")
                else:
                    # 多个测试项，使用multirow，并在测试项行之间添加边框
                    latex_lines.append(f"\\multirow{{{num_items}}}{{*}}{{{sequence_num}}} & \\multirow{{{num_items}}}{{*}}{{{metric_content}}} & {first_item_str} \\\\")
                    # 在第一个测试项后添加边框
                    latex_lines.append("\\cline{3-3}")

                    # 后续的测试项行，在测试项列添加边框
                    for i, item in enumerate(related_items[1:], 1):
                        test_name = item.get('测试项名称', '未命名')
                        test_id = item.get('标识', 'unknown')
                        item_str = f"{test_name}({test_id})"
                        latex_lines.append(f" &  & {item_str} \\\\")
                        # 在测试项列添加边框（除了最后一行，最后一行用\hline）
                        if i < num_items - 1:
                            latex_lines.append("\\cline{3-3}")

                latex_lines.append("\\hline")

            sequence_num += 1

        # 添加表格结束
        latex_lines.append("\\end{tabularx}")
        latex_lines.append("\\end{table}")

        return "\n".join(latex_lines)

    def _get_metric_index(self, metric_data: Dict) -> str:
        """获取指标的序号用于排序"""
        index = metric_data.get('index', '99')
        # 如果index有特殊格式，提取数字部分
        if isinstance(index, str):
            # 移除非数字字符
            numbers = re.findall(r'\d+', index)
            return numbers[0] if numbers else '99'
        return str(index)

    def _format_test_items(self, test_items: List[Dict]) -> str:
        """格式化测试项列表为LaTeX表格单元格内容"""
        if not test_items:
            return "无"

        formatted_items = []
        for item in test_items:
            test_name = item.get('测试项名称', '未命名')
            test_id = item.get('标识', 'unknown')
            formatted_items.append(f"{test_name}({test_id})")

        # 使用 \\ 换行，在LaTeX表格中
        return " \\\\ ".join(formatted_items)

    def generate(self) -> str:
        """执行完整的生成流程"""
        self.load_metrics()
        self.load_test_items()
        return self.generate_latex_table()


def main():
    # 获取项目根目录
    script_dir = Path(__file__).parent
    project_root = script_dir.parent

    # 创建生成器并执行
    generator = MetricsCoverageGenerator(str(project_root))
    latex_content = generator.generate()

    # 输出到标准输出
    print(latex_content)

    # 同时保存到输出文件
    output_file = project_root / "test_plan" / "chapters" / "01-scope-metrics-coverage.tex"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        # 添加文件头注释
        f.write("% 本部分内容采用python脚本自动从data目录下获取自动构建\n")
        f.write("% 该文件由 generate_metrics_coverage_table.py 自动生成\n")
        f.write("% 请勿手动编辑此文件\n\n")
        f.write(latex_content)

    print(f"\n✓ 表格已生成到: {output_file}", file=sys.stderr)


if __name__ == "__main__":
    main()
