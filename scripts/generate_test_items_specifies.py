#!/usr/bin/env python3
# -*- coding: utf-8 -*-

r"""
生成所有测试项表格的LaTeX代码，放入04-test-items-specifies.tex文件中

读取所有测试项的plan.yaml文件，按照文件夹名排序，按照000-***、001-***...的顺序递归处理
每个测试项表格的名字为测试项名称字段的值

data/01-test-data/下的测试项按照文件夹进行模块化组织：
  - 有metadata.yaml的文件夹为"模块"
  - 没有metadata.yaml但有plan.yaml的文件夹为"测试项"
  - 每个模块可包含子模块（子文件夹）

文档结构：
  - 每个模块从三级标题（\\subsubsection）开始，每个子模块从四级标题（\\paragraph）开始，子子模块从五级标题（\\subparagraph）开始
  - 每个测试项表格放在对应章节下
  - 章节标题格式：模块名 (模块ID)
  - 子章节标题格式：子模块名 (子模块ID)
  - 测试项作为最后一级标题，标题格式：测试项名 (测试项ID)
"""

import sys
import yaml
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re


class TestItemsSpecifiesGenerator:
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.data_dir = self.project_root / "data"
        self.test_data_dir = self.data_dir / "01-test-data"
        self.test_items: List[Dict] = []  # 所有测试项
        self.section_number = 0  # 章节编号计数器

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
            if ':' in line and not line.strip().startswith('-'):
                parts = line.split(':', 1)
                if len(parts) == 2:
                    key_part = parts[0]
                    value_part = parts[1]
                    if value_part and not value_part[0].isspace():
                        value_part = ' ' + value_part
                    line = key_part + ':' + value_part

            lines.append(line)

        return '\n'.join(lines)

    def _load_yaml_file(self, file_path: Path) -> Optional[Dict]:
        """加载YAML文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                content = self._normalize_yaml_content(content)
                return yaml.safe_load(content)
        except Exception as e:
            print(f"Error loading file {file_path}: {e}", file=sys.stderr)
            return None

    def _get_dir_sort_key(self, dir_path: Path) -> Tuple[int, str]:
        """获取目录排序键（用于按000、001...排序）"""
        dir_name = dir_path.name
        # 提取目录名前缀的数字部分
        match = re.match(r'(\d+)', dir_name)
        if match:
            prefix_num = int(match.group(1))
            return (prefix_num, dir_name)
        return (999, dir_name)

    def _is_module(self, dir_path: Path) -> bool:
        """检查目录是否为模块（是否有metadata.yaml）"""
        return (dir_path / "metadata.yaml").exists()

    def _is_test_item(self, dir_path: Path) -> bool:
        """检查目录是否为测试项（是否有plan.yaml）"""
        return (dir_path / "plan.yaml").exists()

    def _load_module_metadata(self, dir_path: Path) -> Optional[Dict]:
        """加载模块的metadata"""
        metadata_file = dir_path / "metadata.yaml"
        return self._load_yaml_file(metadata_file)

    def _format_field_value(self, value) -> str:
        """格式化字段值为LaTeX友好的字符串"""
        if value is None:
            return ""

        if isinstance(value, list):
            # 处理列表字段（如测试策略与方法）
            formatted_items = []
            for item in value:
                if isinstance(item, dict):
                    # 处理列表中的字典项
                    for k, v in item.items():
                        formatted_items.append(f"{k}：{v}")
                else:
                    formatted_items.append(str(item))
            # 在表格中使用 \newline 代替 \\ 来换行
            return "\\newline ".join(formatted_items)

        # 转义LaTeX特殊字符
        result = str(value)
        result = result.replace('\\', '\\textbackslash{}')
        result = result.replace('_', '\\_')
        result = result.replace('&', '\\&')
        result = result.replace('%', '\\%')
        result = result.replace('#', '\\#')
        result = result.replace('{', '\\{')
        result = result.replace('}', '\\}')
        result = result.replace('(', '\\textit{(}')
        result = result.replace(')', '\\textit{)}')
        return result

    def _generate_test_item_title(self, test_item: Dict, level: int) -> str:
        """生成测试项的标题

        Args:
            test_item: 测试项数据
            level: 标题层级
                -1: 独立测试项（三级标题 \\subsubsection）
                 0: 四级标题 \\paragraph
                 1: 五级标题 \\subparagraph
                >=2: 无编号粗体标题
        """
        test_name = test_item.get('测试项名称', '未命名')
        test_id = test_item.get('标识', '')

        # 清理标识中的中文冒号
        test_id = test_id.replace('：', '')

        # 转义测试项名称中的LaTeX特殊字符，但保留中文括号
        escaped_test_name = self._format_field_value(test_name)
        escaped_test_id = self._format_field_value(test_id)

        # 恢复括号（_format_field_value 将括号转义为 \textit{(} 和 \textit{)}）
        escaped_test_name = escaped_test_name.replace('\\textit{(}', '(').replace('\\textit{)}', ')')
        escaped_test_id = escaped_test_id.replace('\\textit{(}', '(').replace('\\textit{)}', ')')

        title = f"{escaped_test_name}（{escaped_test_id}）"

        # 根据层级选择标题命令
        if level == -1:
            # 独立测试项，作为三级标题
            return f"\\subsubsection[{title}]{{{title}}}"
        elif level == 0:
            # 测试项作为四级标题
            return f"\\paragraph[{title}]{{{title}}}"
        elif level == 1:
            # 测试项作为五级标题
            return f"\\subparagraph[{title}]{{{title}}}"
        else:
            # 测试项作为六级或更深，使用无编号粗体标题
            return f"\\noindent\\textbf{{{title}}}\\\\"

    def _generate_test_item_table(self, test_item: Dict, table_counter: int) -> str:
        """生成单个测试项的LaTeX表格"""
        latex_lines = []

        # 表格开始
        latex_lines.append("\\begin{table}[htbp]")
        latex_lines.append("\\centering")

        # 表格标题
        test_name = test_item.get('测试项名称', '未命名')
        test_id = test_item.get('标识', '')

        # 清理标识中的中文冒号
        test_id = test_id.replace('：', '')

        # 转义测试项名称中的LaTeX特殊字符
        escaped_test_name = self._format_field_value(test_name)

        caption = f"表 {table_counter} {escaped_test_name}测试"
        latex_lines.append(f"\\caption{{{caption}}}")

        # 使用 tabular 环境，4 列设计避免 tabularx 的兼容性问题
        # 列1: 字段名（固定宽度2.2cm）
        # 列2: 字段值区域1（可换行6cm）
        # 列3: 标识标签（固定宽度1.6cm）
        # 列4: 标识值区域（可换行4cm）
        # \small 设置小五号字体，宋体在全局styles.tex中已设置
        latex_lines.append("\\small")
        # 调整表格格式：增加左侧边框间距（解决左侧边框太近问题），增加行间距30%
        latex_lines.append("\\renewcommand{\\arraystretch}{1.4}")  # 行间距提高40%
        # 在第一列左侧添加3pt空白解决左侧边框太近问题，并微调列宽以避免过宽
        # 使用m{}列类型使所有单元格垂直居中
        latex_lines.append("\\begin{tabular}{|@{\\hspace{3pt}}m{2.9cm}|@{\\hspace{1pt}}m{6cm}|@{\\hspace{1pt}}m{1.6cm}|@{\\hspace{1pt}}m{4cm}|}")
        latex_lines.append("\\hline")

        # 第一行：4个独立的单元格（测试项名称、测试项名称值、标识、标识值），框架词语加粗
        formatted_test_name = self._format_field_value(test_name)
        formatted_test_id = self._format_field_value(test_id)
        latex_lines.append(f"\\textbf{{测试项名称}} & {formatted_test_name} & \\textbf{{标识}} & {formatted_test_id} \\\\")
        latex_lines.append("\\hline")

        # 定义要显示的字段
        fields = [
            ('测试要求', '测试要求'),
            ('测试策略与方法', '测试策略与方法'),
            ('假设与约束', '假设与约束'),
            ('优先级', '优先级'),
            ('测试终止条件', '测试终止条件'),
            ('需求追踪关系', '追踪关系'),
        ]

        # 生成表格行：字段名加粗 & multicolumn(3列合并) & 字段值
        for field_key, field_label in fields:
            value = test_item.get(field_key, '')
            formatted_value = self._format_field_value(value)

            # 字段名使用 \textbf{} 加粗，内容区域合并3列（宽度 6+1.6+4=11.6cm），使用m{}列类型垂直居中
            latex_lines.append(f"\\textbf{{{field_label}}} & \\multicolumn{{3}}{{m{{11.6cm}}|}}{{{formatted_value}}} \\\\")
            latex_lines.append("\\hline")

        latex_lines.append("\\end{tabular}")
        latex_lines.append("\\normalsize")  # 恢复字体大小
        latex_lines.append("\\end{table}")

        return "\n".join(latex_lines)

    def _process_directory(self, dir_path: Path, level: int = 0, in_module_level: int = -1) -> str:
        """递归处理目录，生成LaTeX内容

        Args:
            dir_path: 当前目录路径
            level: 递归深度（用于调试）
            in_module_level: 当前在模块中的层级，-1表示不在模块内
        """
        latex_lines = []

        if not dir_path.exists() or not dir_path.is_dir():
            return ""

        # 获取该目录下的所有子项（按数字前缀排序）
        sub_items = sorted(
            [item for item in dir_path.iterdir() if item.is_dir()],
            key=self._get_dir_sort_key
        )

        for item in sub_items:
            if self._is_module(item):
                # 该项是模块
                metadata = self._load_module_metadata(item)
                if metadata:
                    module_name = metadata.get('MODULE_NAME', item.name)
                    module_id = metadata.get('MODULE_ID', '')

                    # 为了避免PDF书签和目录中的括号问题，
                    # 使用统一的格式：模块名 模块ID（用破折号或其他分隔符）
                    # 两个标题都使用同样的格式
                    escaped_module_name = self._format_field_value(module_name)
                    escaped_module_id = self._format_field_value(module_id)
                    title = f"{escaped_module_name} {escaped_module_id}"

                    # 生成章节标题，使用[短标题]格式以确保目录中的特殊字符正确处理
                    if level == 0:
                        latex_lines.append(f"\\subsubsection[{title}]{{{title}}}")
                    elif level == 1:
                        latex_lines.append(f"\\paragraph[{title}]{{{title}}}")
                    else:
                        latex_lines.append(f"\\subparagraph[{title}]{{{title}}}")

                    # 递归处理模块下的子项，重置in_module_level=0（新的模块开始）
                    latex_lines.append(self._process_directory(item, level + 1, 0))

            elif self._is_test_item(item):
                # 该项是测试项（直接包含plan.yaml）
                plan_file = item / "plan.yaml"
                test_item_data = self._load_yaml_file(plan_file)

                if test_item_data:
                    # 生成测试项标题
                    # 如果不在模块内（in_module_level=-1），使用-1表示独立测试项（三级标题）
                    # 如果在模块内，使用in_module_level
                    title_level = -1 if in_module_level == -1 else in_module_level
                    title_content = self._generate_test_item_title(test_item_data, title_level)
                    latex_lines.append(title_content)

                    # 生成测试项表格
                    self.section_number += 1
                    table_content = self._generate_test_item_table(test_item_data, self.section_number)
                    latex_lines.append(table_content)
                    latex_lines.append("")  # 添加空行分隔

            else:
                # 既不是模块也不是测试项，可能是普通目录
                # 如果在模块内，保持in_module_level不变（不增加，因为不是模块也不是测试项）
                # 如果不在模块内，保持-1
                next_in_module_level = in_module_level
                if in_module_level >= 0:
                    # 在模块内，但这不是模块或测试项，所以不增加模块层级
                    pass
                latex_lines.append(self._process_directory(item, level + 1, next_in_module_level))

        return "\n".join(latex_lines)

    def generate(self) -> str:
        """执行完整的生成流程"""
        if not self.test_data_dir.exists():
            print(f"Error: Test data directory not found: {self.test_data_dir}", file=sys.stderr)
            return ""

        latex_content = self._process_directory(self.test_data_dir, level=0, in_module_level=-1)
        return latex_content


def main():
    # 获取项目根目录
    script_dir = Path(__file__).parent
    project_root = script_dir.parent

    # 创建生成器并执行
    generator = TestItemsSpecifiesGenerator(str(project_root))
    latex_content = generator.generate()

    # 输出到标准输出
    print(latex_content)

    # 同时保存到输出文件
    output_file = project_root / "test_plan" / "chapters" / "04-test-items-specifies.tex"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        # 添加文件头注释
        f.write("% 本部分内容采用python脚本自动从data目录下获取自动构建\n")
        f.write("% 该文件由 generate_test_items_specifies.py 自动生成\n")
        f.write("% 请勿手动编辑此文件\n\n")
        f.write(latex_content)

    print(f"\n✓ 测试项表格已生成到: {output_file}", file=sys.stderr)


if __name__ == "__main__":
    main()

