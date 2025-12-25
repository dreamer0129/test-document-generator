"""
LaTeX 模板渲染器模块

使用 Jinja2 模板引擎渲染 LaTeX 模板。
提供模板加载、环境配置和渲染功能。
"""

import os
from typing import Dict, Any, Optional, List
from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader, Template, select_autoescape
except ImportError:
    raise ImportError(
        "Jinja2 not installed. "
        "Please install it with: pip install Jinja2"
    )

from .latex_generator import LaTeXEscaper


class LaTeXTemplateRenderer:
    """LaTeX 模板渲染器"""

    def __init__(self, template_dirs: Optional[List[str]] = None):
        """
        初始化模板渲染器

        Args:
            template_dirs: 模板目录列表
        """
        if template_dirs is None:
            template_dirs = []

        # 确保所有目录存在
        valid_dirs = [d for d in template_dirs if os.path.isdir(d)]

        # 创建 Jinja2 环境
        if valid_dirs:
            self.env = Environment(
                loader=FileSystemLoader(valid_dirs),
                autoescape=select_autoescape(
                    enabled_extensions=('tex', 'jinja2'),
                    default_for_string=False,
                    default=False
                ),
                trim_blocks=True,
                lstrip_blocks=True,
            )
        else:
            # 如果没有有效的目录，创建一个空环境
            self.env = Environment()

        # 添加自定义过滤器
        self._register_filters()

    def _register_filters(self) -> None:
        """注册自定义 Jinja2 过滤器"""
        self.env.filters['escape_latex'] = LaTeXEscaper.escape
        self.env.filters['unescape_latex'] = LaTeXEscaper.unescape
        self.env.filters['latex_safe'] = self._latex_safe_filter

    def _latex_safe_filter(self, text: str) -> str:
        """
        标记文本为 LaTeX 安全（不需要转义）

        Args:
            text: 文本

        Returns:
            标记后的文本
        """
        # 在 Jinja2 中，我们通常使用 Markup 来标记安全的 HTML
        # 但在这里我们直接返回文本，因为 LaTeX 没有等效的概念
        return str(text)

    def add_template_dir(self, directory: str) -> None:
        """
        添加模板目录

        Args:
            directory: 模板目录路径
        """
        if os.path.isdir(directory):
            if isinstance(self.env.loader, FileSystemLoader):
                # 向现有的 FileSystemLoader 添加目录
                if directory not in self.env.loader.searchpath:
                    self.env.loader.searchpath.append(directory)
            else:
                # 重新创建 Environment，包含新目录
                loader = FileSystemLoader(
                    list(self.env.loader.searchpath if hasattr(self.env.loader, 'searchpath') else []) + [directory]
                )
                self.env = Environment(loader=loader)
                self._register_filters()

    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """
        渲染模板

        Args:
            template_name: 模板文件名
            context: 模板上下文字典

        Returns:
            渲染后的内容

        Raises:
            jinja2.TemplateNotFound: 模板不存在
            jinja2.TemplateError: 模板错误
        """
        try:
            template = self.env.get_template(template_name)
            return template.render(context)
        except Exception as e:
            raise Exception(f"渲染模板 '{template_name}' 失败: {e}")

    def render_string(self, template_string: str, context: Dict[str, Any]) -> str:
        """
        渲染字符串模板

        Args:
            template_string: 模板字符串
            context: 模板上下文字典

        Returns:
            渲染后的内容
        """
        try:
            template = self.env.from_string(template_string)
            return template.render(context)
        except Exception as e:
            raise Exception(f"渲染模板字符串失败: {e}")

    def render_to_file(
        self,
        template_name: str,
        context: Dict[str, Any],
        output_file: str
    ) -> None:
        """
        渲染模板到文件

        Args:
            template_name: 模板文件名
            context: 模板上下文字典
            output_file: 输出文件路径
        """
        content = self.render_template(template_name, context)

        os.makedirs(os.path.dirname(output_file), exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)

    def list_templates(self) -> List[str]:
        """
        列出所有可用的模板

        Returns:
            模板名称列表
        """
        if hasattr(self.env.loader, 'list_templates'):
            return self.env.loader.list_templates(self.env)
        return []

    def template_exists(self, template_name: str) -> bool:
        """
        检查模板是否存在

        Args:
            template_name: 模板文件名

        Returns:
            模板是否存在
        """
        try:
            self.env.get_template(template_name)
            return True
        except Exception:
            return False


class TemplateContext:
    """模板上下文构建器"""

    def __init__(self):
        """初始化模板上下文"""
        self.context: Dict[str, Any] = {}

    def set(self, key: str, value: Any) -> 'TemplateContext':
        """
        设置上下文值

        Args:
            key: 键
            value: 值

        Returns:
            self，支持链式调用
        """
        self.context[key] = value
        return self

    def set_dict(self, data: Dict[str, Any]) -> 'TemplateContext':
        """
        设置字典数据

        Args:
            data: 数据字典

        Returns:
            self，支持链式调用
        """
        self.context.update(data)
        return self

    def get(self, key: str) -> Any:
        """获取上下文值"""
        return self.context.get(key)

    def build(self) -> Dict[str, Any]:
        """构建最终的上下文字典"""
        return self.context.copy()


class InlineTemplateRenderer:
    """内联模板渲染器 - 用于动态渲染小段模板"""

    @staticmethod
    def render_condition(
        text: str,
        condition: bool,
        if_true: str = "",
        if_false: str = ""
    ) -> str:
        """
        条件渲染

        Args:
            text: 原始文本
            condition: 条件
            if_true: 为真时使用的模板
            if_false: 为假时使用的模板

        Returns:
            渲染后的文本
        """
        if condition:
            return if_true if if_true else text
        else:
            return if_false if if_false else ""

    @staticmethod
    def render_list(
        items: List[str],
        separator: str = ",",
        prefix: str = "",
        suffix: str = ""
    ) -> str:
        """
        列表渲染

        Args:
            items: 项目列表
            separator: 分隔符
            prefix: 前缀
            suffix: 后缀

        Returns:
            渲染后的字符串
        """
        if not items:
            return ""

        rendered_items = [LaTeXEscaper.escape(str(item)) for item in items]
        result = separator.join(rendered_items)

        return prefix + result + suffix

    @staticmethod
    def render_key_value_pairs(
        data: Dict[str, Any],
        key_suffix: str = ": ",
        pair_separator: str = "\n"
    ) -> str:
        """
        键值对渲染

        Args:
            data: 数据字典
            key_suffix: 键后缀
            pair_separator: 对分隔符

        Returns:
            渲染后的字符串
        """
        pairs = []

        for key, value in data.items():
            escaped_value = LaTeXEscaper.escape(str(value))
            pairs.append(f"{key}{key_suffix}{escaped_value}")

        return pair_separator.join(pairs)
