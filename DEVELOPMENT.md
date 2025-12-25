# 开发指南 - 基础设施模块使用

本文档说明如何使用 TestDoc Generator 的基础设施模块。

## 📦 可用模块

### 1. YAML 加载器 (`yaml_loader.py`)

用于加载和解析 YAML 文件。

**基本使用：**

```python
from scripts.yaml_loader import YAMLLoader

# 加载单个文件
data = YAMLLoader.load_file('data/01-test-plan/001-test-plan.yaml')

# 加载目录中的所有 YAML 文件
files = YAMLLoader.load_directory('data/01-test-plan')

# 递归加载所有 YAML 文件
all_files = YAMLLoader.load_recursive('data/')

# 获取必需字段（如果缺失则抛出异常）
title = YAMLLoader.get_required_field(data, '测试项名称')

# 获取可选字段（如果缺失则返回默认值）
priority = YAMLLoader.get_optional_field(data, '优先级', default='中')
```

**API 列表：**

- `load_file(file_path: str) -> Dict` - 加载单个文件
- `load_directory(directory_path: str, pattern: str) -> Dict` - 加载目录
- `load_recursive(directory_path: str, pattern: str) -> Dict` - 递归加载
- `get_required_field(data: Dict, field_name: str) -> Any` - 获取必需字段
- `get_optional_field(data: Dict, field_name: str, default: Any) -> Any` - 获取可选字段

---

### 2. 目录遍历器 (`directory_walker.py`)

递归遍历目录结构，解析模块元数据。

**基本使用：**

```python
from scripts.directory_walker import DirectoryWalker, ModuleMetadata, DataStructureAnalyzer

# 创建遍历器
walker = DirectoryWalker('data/01-test-plan')

# 遍历所有模块
modules = walker.walk_modules()

# 分析目录结构
analysis = DataStructureAnalyzer.analyze_test_plan_structure('data/01-test-plan')

print(f"总模块数: {analysis['total_modules']}")
for module_id, info in analysis['modules'].items():
    print(f"  - {module_id}: {info['name']} (级别 {info['level']})")
```

**主要类：**

- `ModuleMetadata` - 模块元数据类
  - 属性：`name`, `module_id`, `path`, `parent`, `children`, `items`
  - 方法：`get_level()`, `get_full_path()`

- `DirectoryWalker` - 目录遍历器
  - 方法：`walk_modules()` - 遍历并返回所有模块

- `DataStructureAnalyzer` - 数据结构分析器
  - 静态方法：`analyze_test_plan_structure()`, `analyze_test_case_structure()`

---

### 3. LaTeX 生成器 (`latex_generator.py`)

生成 LaTeX 代码的基础框架。

**基本使用：**

```python
from scripts.latex_generator import LaTeXBuilder, LaTeXEscaper

# 创建构建器
builder = LaTeXBuilder()

# 转义 LaTeX 特殊字符
escaped_text = LaTeXEscaper.escape("测试 & 验证 (100%)")

# 构建 LaTeX 代码
builder.add_command("documentclass", "article")
builder.add_command("usepackage", "ctex")
builder.add_blank_line()
builder.add_environment_begin("document")
builder.add_section(1, "简介")
builder.add_line("这是一个示例文档。")
builder.add_environment_end("document")

# 生成 LaTeX 代码
latex_code = builder.build()

# 写入文件
builder.write_to_file('output/example.tex')
```

**主要方法：**

- `add_line(content, escaped=False)` - 添加一行
- `add_blank_line()` - 添加空行
- `add_command(command, *args)` - 添加命令
- `add_environment_begin(env_name, *args)` - 环境开始
- `add_environment_end(env_name)` - 环境结束
- `add_section(level, title)` - 添加章节
- `add_table_begin(columns, bordered=True)` - 表格开始
- `add_table_row(*cells)` - 表格行
- `add_table_end()` - 表格结束
- `add_list_item(content, level=1)` - 列表项
- `build()` - 构建代码
- `write_to_file(file_path)` - 写入文件

**LaTeX 转义器：**

```python
# 自动转义特殊字符
text = "Test $100 & Success 50%"
escaped = LaTeXEscaper.escape(text)
# 结果: Test \$100 \& Success 50\%
```

---

### 4. 模板渲染器 (`template_renderer.py`)

使用 Jinja2 渲染 LaTeX 模板。

**基本使用：**

```python
from scripts.template_renderer import LaTeXTemplateRenderer, TemplateContext

# 创建渲染器
renderer = LaTeXTemplateRenderer(template_dirs=['common', 'template/00-plan'])

# 构建上下文
context = (TemplateContext()
    .set('document_title', '软件测试大纲')
    .set('author', '测试团队')
    .set('version', 'v1.0.0')
    .build())

# 渲染模板
output = renderer.render_template('main.tex', context)

# 渲染到文件
renderer.render_to_file('main.tex', context, 'output/plan.tex')

# 渲染字符串模板
template_string = "作者：{{ author }}，版本：{{ version }}"
result = renderer.render_string(template_string, context)
```

**主要方法：**

- `add_template_dir(directory)` - 添加模板目录
- `render_template(template_name, context)` - 渲染模板
- `render_string(template_string, context)` - 渲染字符串
- `render_to_file(template_name, context, output_file)` - 渲染到文件
- `list_templates()` - 列出所有模板
- `template_exists(template_name)` - 检查模板是否存在

**上下文构建器：**

```python
context = (TemplateContext()
    .set('key1', 'value1')
    .set('key2', 'value2')
    .set_dict({'key3': 'value3'})
    .build())
```

---

## 🔧 常见使用场景

### 场景 1：加载和分析测试项结构

```python
from scripts.yaml_loader import YAMLLoader
from scripts.directory_walker import DirectoryWalker, DataStructureAnalyzer

# 分析测试项结构
analysis = DataStructureAnalyzer.analyze_test_plan_structure('data/01-test-plan')

# 遍历并加载每个模块的测试项
walker = DirectoryWalker('data/01-test-plan')
modules = walker.walk_modules()

for module_path, module in modules.items():
    print(f"模块: {module.name} ({module.module_id})")
    print(f"  级别: {module.get_level()}")
    print(f"  测试项数: {len(module.items)}")

    for item in module.items:
        title = item.get('测试项名称', 'Unknown')
        print(f"    - {title}")
```

### 场景 2：生成 LaTeX 测试表格

```python
from scripts.latex_generator import LaTeXBuilder, LaTeXEscaper

builder = LaTeXBuilder()

builder.add_table_begin("l|c|r")
builder.add_table_row("测试项", "优先级", "状态")

test_items = [
    ("登录功能", "高", "通过"),
    ("用户管理", "中", "进行中"),
    ("权限控制", "高", "未测试")
]

for name, priority, status in test_items:
    builder.add_table_row(name, priority, status)

builder.add_table_end()

print(builder.build())
```

### 场景 3：使用模板生成测试报告

```python
from scripts.template_renderer import LaTeXTemplateRenderer, TemplateContext
from scripts.directory_walker import DirectoryWalker

# 收集测试用例数据
walker = DirectoryWalker('data/02-test-case')
modules = walker.walk_modules()

test_cases = []
for module_path, module in modules.items():
    for item in module.items:
        test_cases.append({
            'name': item.get('测试用例名称'),
            'result': item.get('测试用例执行结果', '未执行')
        })

# 构建上下文
context = (TemplateContext()
    .set('document_title', '测试报告')
    .set('test_cases', test_cases)
    .set_dict({
        'total_cases': len(test_cases),
        'passed': sum(1 for tc in test_cases if tc['result'] == '通过'),
    })
    .build())

# 渲染模板
renderer = LaTeXTemplateRenderer(template_dirs=['common', 'template/02-report'])
renderer.render_to_file('report_template.tex', context, 'output/report.tex')
```

---

## 📝 最佳实践

1. **文件编码** - 所有 YAML 和 LaTeX 文件都使用 UTF-8 编码

2. **字符转义** - 在生成 LaTeX 时始终使用 `LaTeXEscaper.escape()` 处理用户输入

3. **模板组织** -
   - 公共模板放在 `common/` 目录
   - 文档特定模板放在 `template/` 对应目录

4. **错误处理** - 所有模块都会在出错时抛出异常，请正确捕获处理

5. **链式调用** - LaTeXBuilder 和 TemplateContext 支持链式调用，可以简化代码

---

## 🚀 性能建议

- 使用 `load_recursive()` 加载大量文件时，可能会比较慢
- 优先使用特定的目录路径，而不是从根目录加载
- 缓存已解析的模块元数据，避免重复遍历

---

## 🐛 故障排查

**问题：导入模块失败**
```
ModuleNotFoundError: No module named 'scripts'
```
解决方案：确保从项目根目录运行脚本，或将 scripts 目录添加到 Python 路径

**问题：Jinja2 未安装**
```
ImportError: Jinja2 not installed
```
解决方案：运行 `pip install Jinja2`

**问题：LaTeX 编译失败**
确保使用了 `LaTeXEscaper.escape()` 处理所有用户输入的文本

---

## 📚 参考资源

- [LaTeX 官网](https://www.latex-project.org/)
- [Jinja2 文档](https://jinja.palletsprojects.com/)
- [PyYAML 文档](https://pyyaml.org/)

