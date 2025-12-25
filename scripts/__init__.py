"""
Test Document Generator - 测试文档生成系统

这是一个从结构化 YAML 数据自动生成专业的 LaTeX 测试文档的系统。

核心模块：
  - yaml_loader: YAML 文件加载和解析
  - directory_walker: 目录遍历和元数据解析
  - latex_generator: LaTeX 代码生成基础框架
  - template_renderer: Jinja2 模板渲染

使用示例：
    from yaml_loader import YAMLLoader
    from directory_walker import DirectoryWalker

    # 加载 YAML 文件
    data = YAMLLoader.load_file('data/test_plan.yaml')

    # 遍历目录结构
    walker = DirectoryWalker('data/01-test-plan')
    modules = walker.walk_modules()
"""

__version__ = "0.1.0"
__author__ = "Test Document Generator"

# 导入主要模块
from .yaml_loader import YAMLLoader
from .directory_walker import (
    DirectoryWalker,
    ModuleMetadata,
    DataStructureAnalyzer
)
from .latex_generator import (
    LaTeXEscaper,
    LaTeXBuilder,
    LaTeXDocumentGenerator
)
from .template_renderer import (
    LaTeXTemplateRenderer,
    TemplateContext,
    InlineTemplateRenderer
)

__all__ = [
    'YAMLLoader',
    'DirectoryWalker',
    'ModuleMetadata',
    'DataStructureAnalyzer',
    'LaTeXEscaper',
    'LaTeXBuilder',
    'LaTeXDocumentGenerator',
    'LaTeXTemplateRenderer',
    'TemplateContext',
    'InlineTemplateRenderer'
]
