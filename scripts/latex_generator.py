"""
LaTeX 生成基础框架模块

提供 LaTeX 代码生成的基础功能和通用方法。
支持特殊字符转义、格式化等。
"""

import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pathlib import Path


class LaTeXEscaper:
    """LaTeX 特殊字符转义器"""

    # 需要转义的字符映射
    ESCAPE_MAP = {
        '\\': r'\textbackslash{}',
        '{': r'\{',
        '}': r'\}',
        '&': r'\&',
        '$': r'\$',
        '#': r'\#',
        '_': r'\_',
        '%': r'\%',
        '^': r'\textasciicircum{}',
        '~': r'\textasciitilde{}',
    }

    @staticmethod
    def escape(text: str) -> str:
        """
        转义 LaTeX 特殊字符

        Args:
            text: 需要转义的文本

        Returns:
            转义后的文本
        """
        if text is None:
            return ""

        text = str(text)

        # 特殊处理 backslash，必须最先处理
        text = text.replace('\\', r'\textbackslash{}')

        # 处理其他特殊字符
        for char, escape_seq in LaTeXEscaper.ESCAPE_MAP.items():
            if char != '\\':
                text = text.replace(char, escape_seq)

        return text

    @staticmethod
    def unescape(text: str) -> str:
        """
        反转义 LaTeX 特殊字符

        Args:
            text: 需要反转义的文本

        Returns:
            原始文本
        """
        if text is None:
            return ""

        text = str(text)

        # 反向映射
        reverse_map = {v: k for k, v in LaTeXEscaper.ESCAPE_MAP.items()}

        for escape_seq, char in reverse_map.items():
            text = text.replace(escape_seq, char)

        return text


class LaTeXBuilder:
    """LaTeX 代码构建器"""

    def __init__(self, encoding: str = 'utf-8'):
        """
        初始化 LaTeX 构建器

        Args:
            encoding: 文本编码
        """
        self.lines: List[str] = []
        self.encoding = encoding
        self.indent_level = 0
        self.indent_str = "    "  # 4 个空格

    def add_line(self, content: str = "", escaped: bool = False) -> 'LaTeXBuilder':
        """
        添加一行内容

        Args:
            content: 行内容
            escaped: 是否已转义

        Returns:
            self，支持链式调用
        """
        if not escaped:
            content = LaTeXEscaper.escape(content)

        if content:
            self.lines.append(self.indent_str * self.indent_level + content)
        else:
            self.lines.append("")

        return self

    def add_blank_line(self) -> 'LaTeXBuilder':
        """添加空行"""
        self.lines.append("")
        return self

    def add_command(self, command: str, *args: str, escaped: bool = False) -> 'LaTeXBuilder':
        """
        添加 LaTeX 命令

        Args:
            command: 命令名
            args: 命令参数
            escaped: 参数是否已转义

        Returns:
            self，支持链式调用

        Example:
            builder.add_command("documentclass", "article")
            # \\documentclass{article}
        """
        cmd = f"\\{command}"

        for arg in args:
            if not escaped:
                arg = LaTeXEscaper.escape(arg)
            cmd += f"{{{arg}}}"

        return self.add_line(cmd, escaped=True)

    def add_environment_begin(self, env_name: str, *args: str) -> 'LaTeXBuilder':
        """
        添加环境开始标签

        Args:
            env_name: 环境名
            args: 环境参数

        Returns:
            self，支持链式调用
        """
        begin_cmd = f"\\begin{{{env_name}}}"

        for arg in args:
            begin_cmd += f"[{arg}]"

        self.add_line(begin_cmd, escaped=True)
        self.indent_level += 1
        return self

    def add_environment_end(self, env_name: str) -> 'LaTeXBuilder':
        """
        添加环境结束标签

        Args:
            env_name: 环境名

        Returns:
            self，支持链式调用
        """
        self.indent_level = max(0, self.indent_level - 1)
        self.add_line(f"\\end{{{env_name}}}", escaped=True)
        return self

    def add_section(self, level: int, title: str) -> 'LaTeXBuilder':
        """
        添加章节标题

        Args:
            level: 章节级别 (1=section, 2=subsection, 3=subsubsection)
            title: 章节标题

        Returns:
            self，支持链式调用
        """
        section_map = {
            1: "section",
            2: "subsection",
            3: "subsubsection",
            4: "paragraph",
            5: "subparagraph"
        }

        section_name = section_map.get(level, "section")
        self.add_command(section_name, title)
        return self

    def add_table_begin(self, columns: str, bordered: bool = True) -> 'LaTeXBuilder':
        """
        添加表格开始

        Args:
            columns: 列格式字符串 (e.g., "l|c|r")
            bordered: 是否有边框

        Returns:
            self，支持链式调用
        """
        if bordered:
            columns = f"|{columns}|"

        self.add_environment_begin("tabular", columns)
        self.add_line(r"\hline", escaped=True)
        return self

    def add_table_end(self) -> 'LaTeXBuilder':
        """添加表格结束"""
        self.add_line(r"\hline", escaped=True)
        self.add_environment_end("tabular")
        return self

    def add_table_row(self, *cells: str) -> 'LaTeXBuilder':
        """
        添加表格行

        Args:
            cells: 单元格内容

        Returns:
            self，支持链式调用
        """
        row = " & ".join(LaTeXEscaper.escape(str(cell)) for cell in cells)
        self.add_line(row + r" \\", escaped=True)
        return self

    def add_list_item(self, content: str, level: int = 1) -> 'LaTeXBuilder':
        """
        添加列表项

        Args:
            content: 项目内容
            level: 列表级别 (1-5)

        Returns:
            self，支持链式调用
        """
        indent = "  " * (level - 1)
        self.add_line(f"{indent}\\item {LaTeXEscaper.escape(content)}", escaped=True)
        return self

    def build(self) -> str:
        """
        构建最终的 LaTeX 代码

        Returns:
            完整的 LaTeX 代码字符串
        """
        return "\n".join(self.lines)

    def write_to_file(self, file_path: str) -> None:
        """
        将代码写入文件

        Args:
            file_path: 输出文件路径
        """
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, 'w', encoding=self.encoding) as f:
            f.write(self.build())


class LaTeXDocumentGenerator(ABC):
    """LaTeX 文档生成器基类"""

    def __init__(self, output_dir: str):
        """
        初始化文档生成器

        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    @abstractmethod
    def generate(self) -> None:
        """生成文档的抽象方法，子类必须实现"""
        pass

    def create_builder(self) -> LaTeXBuilder:
        """创建 LaTeX 代码构建器"""
        return LaTeXBuilder()

    def add_preamble(self, builder: LaTeXBuilder, title: str = "", author: str = "") -> None:
        """
        添加文档前导部分

        Args:
            builder: LaTeX 构建器
            title: 文档标题
            author: 文档作者
        """
        builder.add_command("documentclass", "article")
        builder.add_blank_line()
        builder.add_command("usepackage", "ctex")
        builder.add_command("usepackage", "amsmath")
        builder.add_command("usepackage", "amssymb")
        builder.add_command("usepackage", "graphicx")
        builder.add_command("usepackage", "hyperref")
        builder.add_blank_line()

        if title:
            builder.add_command("title", title)
        if author:
            builder.add_command("author", author)

        builder.add_blank_line()

    def add_document_begin(self, builder: LaTeXBuilder) -> None:
        """添加文档开始"""
        builder.add_environment_begin("document")

    def add_document_end(self, builder: LaTeXBuilder) -> None:
        """添加文档结束"""
        builder.add_environment_end("document")

    def add_title_page(self, builder: LaTeXBuilder, title: str) -> None:
        """添加标题页"""
        builder.add_line(r"\maketitle", escaped=True)
        builder.add_line(r"\newpage", escaped=True)
