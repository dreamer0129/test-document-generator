"""
YAML 文件加载工具模块

提供 YAML 文件的读取、解析和验证功能。
支持 UTF-8 编码的 YAML 文件。
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional


class YAMLLoader:
    """YAML 文件加载器"""

    @staticmethod
    def load_file(file_path: str) -> Dict[str, Any]:
        """
        加载单个 YAML 文件

        Args:
            file_path: YAML 文件路径

        Returns:
            解析后的字典

        Raises:
            FileNotFoundError: 文件不存在
            yaml.YAMLError: YAML 格式错误
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"YAML 文件不存在: {file_path}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                return data if data is not None else {}
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"YAML 解析错误 ({file_path}): {e}")
        except Exception as e:
            raise Exception(f"读取 YAML 文件失败 ({file_path}): {e}")

    @staticmethod
    def load_directory(directory_path: str, pattern: str = "*.yaml") -> Dict[str, Dict[str, Any]]:
        """
        加载目录下的所有 YAML 文件

        Args:
            directory_path: 目录路径
            pattern: 文件匹配模式，默认 "*.yaml"

        Returns:
            {文件路径: 文件内容} 的字典
        """
        if not os.path.isdir(directory_path):
            raise NotADirectoryError(f"目录不存在: {directory_path}")

        result = {}
        directory = Path(directory_path)

        for yaml_file in sorted(directory.glob(pattern)):
            if yaml_file.is_file():
                try:
                    result[str(yaml_file)] = YAMLLoader.load_file(str(yaml_file))
                except Exception as e:
                    print(f"警告: 跳过文件 {yaml_file}: {e}")
                    continue

        return result

    @staticmethod
    def load_recursive(directory_path: str, pattern: str = "*.yaml") -> Dict[str, Dict[str, Any]]:
        """
        递归加载目录和子目录下的所有 YAML 文件

        Args:
            directory_path: 目录路径
            pattern: 文件匹配模式，默认 "*.yaml"

        Returns:
            {文件路径: 文件内容} 的字典
        """
        if not os.path.isdir(directory_path):
            raise NotADirectoryError(f"目录不存在: {directory_path}")

        result = {}
        directory = Path(directory_path)

        for yaml_file in sorted(directory.rglob(pattern)):
            if yaml_file.is_file():
                try:
                    result[str(yaml_file)] = YAMLLoader.load_file(str(yaml_file))
                except Exception as e:
                    print(f"警告: 跳过文件 {yaml_file}: {e}")
                    continue

        return result

    @staticmethod
    def get_required_field(data: Dict[str, Any], field_name: str) -> Any:
        """
        获取必需的字段，如果不存在则抛出异常

        Args:
            data: 数据字典
            field_name: 字段名

        Returns:
            字段值

        Raises:
            KeyError: 字段不存在
        """
        if field_name not in data:
            raise KeyError(f"必需字段缺失: {field_name}")
        return data[field_name]

    @staticmethod
    def get_optional_field(data: Dict[str, Any], field_name: str, default: Any = None) -> Any:
        """
        获取可选字段，如果不存在则返回默认值

        Args:
            data: 数据字典
            field_name: 字段名
            default: 默认值

        Returns:
            字段值或默认值
        """
        return data.get(field_name, default)
