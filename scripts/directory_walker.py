"""
目录遍历和元数据解析模块

提供递归遍历目录结构、解析模块元数据的功能。
支持层级模块结构的解析。
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from .yaml_loader import YAMLLoader


@dataclass
class ModuleMetadata:
    """模块元数据类"""
    name: str  # 模块名称 (MODULE_NAME)
    module_id: str  # 模块ID (MODULE_ID)
    path: str  # 模块路径
    parent: Optional['ModuleMetadata'] = None  # 父模块
    children: List['ModuleMetadata'] = None  # 子模块
    items: List[Dict[str, Any]] = None  # 该模块下的项

    def __post_init__(self):
        if self.children is None:
            self.children = []
        if self.items is None:
            self.items = []

    def get_level(self) -> int:
        """获取模块级别"""
        level = 0
        current = self.parent
        while current is not None:
            level += 1
            current = current.parent
        return level

    def get_full_path(self) -> str:
        """获取完整的模块路径"""
        if self.parent is None:
            return self.module_id
        return f"{self.parent.get_full_path()}/{self.module_id}"


class DirectoryWalker:
    """目录遍历器"""

    def __init__(self, root_path: str):
        """
        初始化目录遍历器

        Args:
            root_path: 根目录路径
        """
        if not os.path.isdir(root_path):
            raise NotADirectoryError(f"目录不存在: {root_path}")
        self.root_path = root_path

    def walk_modules(self) -> Dict[str, ModuleMetadata]:
        """
        遍历目录结构，解析所有模块的元数据

        Returns:
            {模块路径: 模块元数据} 的字典
        """
        modules = {}
        self._walk_recursive(self.root_path, None, modules)
        return modules

    def _walk_recursive(
        self,
        current_path: str,
        parent_module: Optional[ModuleMetadata],
        modules: Dict[str, ModuleMetadata]
    ) -> None:
        """
        递归遍历目录树

        Args:
            current_path: 当前目录路径
            parent_module: 父模块元数据
            modules: 模块字典（用于保存结果）
        """
        # 检查当前目录是否有 metadata.yaml
        metadata_path = os.path.join(current_path, "metadata.yaml")

        if os.path.exists(metadata_path):
            # 当前目录是模块目录
            module_meta = self._parse_metadata(metadata_path, current_path, parent_module)
            modules[current_path] = module_meta

            # 继续遍历子目录（仅遍历子模块）
            self._walk_sub_modules(current_path, module_meta, modules)
        else:
            # 当前目录不是模块，继续遍历子目录
            for item in sorted(os.listdir(current_path)):
                item_path = os.path.join(current_path, item)
                if os.path.isdir(item_path) and not item.startswith('.'):
                    self._walk_recursive(item_path, parent_module, modules)

    def _walk_sub_modules(
        self,
        parent_path: str,
        parent_module: ModuleMetadata,
        modules: Dict[str, ModuleMetadata]
    ) -> None:
        """
        遍历模块的直接子目录，寻找子模块和数据项

        Args:
            parent_path: 父模块目录路径
            parent_module: 父模块元数据
            modules: 模块字典
        """
        for item in sorted(os.listdir(parent_path)):
            item_path = os.path.join(parent_path, item)

            if not os.path.isdir(item_path) or item.startswith('.'):
                continue

            # 检查是否是子模块
            sub_metadata_path = os.path.join(item_path, "metadata.yaml")
            if os.path.exists(sub_metadata_path):
                # 这是子模块
                sub_module = self._parse_metadata(
                    sub_metadata_path, item_path, parent_module
                )
                parent_module.children.append(sub_module)
                modules[item_path] = sub_module

                # 递归处理子模块的子模块
                self._walk_sub_modules(item_path, sub_module, modules)
            else:
                # 这是数据项（YAML 文件）或其他文件
                self._load_items_in_directory(item_path, parent_module)

    def _load_items_in_directory(self, item_path: str, module: ModuleMetadata) -> None:
        """
        加载目录中的所有数据项（YAML 文件）

        Args:
            item_path: 项目目录路径
            module: 所属模块
        """
        for file_name in sorted(os.listdir(item_path)):
            if file_name.endswith('.yaml') or file_name.endswith('.yml'):
                file_path = os.path.join(item_path, file_name)
                try:
                    item_data = YAMLLoader.load_file(file_path)
                    item_data['__file_path__'] = file_path
                    item_data['__file_name__'] = file_name
                    module.items.append(item_data)
                except Exception as e:
                    print(f"警告: 无法解析文件 {file_path}: {e}")

    def _parse_metadata(
        self,
        metadata_path: str,
        module_path: str,
        parent_module: Optional[ModuleMetadata]
    ) -> ModuleMetadata:
        """
        解析模块元数据文件

        Args:
            metadata_path: metadata.yaml 文件路径
            module_path: 模块目录路径
            parent_module: 父模块

        Returns:
            模块元数据对象
        """
        metadata = YAMLLoader.load_file(metadata_path)

        module_name = YAMLLoader.get_required_field(metadata, 'MODULE_NAME')
        module_id = YAMLLoader.get_required_field(metadata, 'MODULE_ID')

        return ModuleMetadata(
            name=module_name,
            module_id=module_id,
            path=module_path,
            parent=parent_module
        )


class DataStructureAnalyzer:
    """数据结构分析器"""

    @staticmethod
    def analyze_test_plan_structure(root_path: str) -> Dict[str, Any]:
        """
        分析测试项目录结构

        Args:
            root_path: 测试项根目录路径

        Returns:
            分析结果字典
        """
        walker = DirectoryWalker(root_path)
        modules = walker.walk_modules()

        analysis = {
            'total_modules': len(modules),
            'modules': {},
            'structure': []
        }

        for path, module in modules.items():
            analysis['modules'][module.module_id] = {
                'name': module.name,
                'path': path,
                'level': module.get_level(),
                'full_path': module.get_full_path(),
                'items_count': len(module.items),
                'children_count': len(module.children)
            }

        return analysis

    @staticmethod
    def analyze_test_case_structure(root_path: str) -> Dict[str, Any]:
        """
        分析测试用例目录结构

        Args:
            root_path: 测试用例根目录路径

        Returns:
            分析结果字典
        """
        return DataStructureAnalyzer.analyze_test_plan_structure(root_path)
