# 文档自动编译脚本使用指南

## 功能概述

`build_documents.py` 是一个自动化构建系统，用于生成和编译测试文档。脚本执行以下步骤：

1. **生成LaTeX** - 调用对应的Python生成脚本生成LaTeX源文件
2. **编译PDF** - 使用xelatex编译LaTeX文件为PDF
3. **输出结果** - 将生成的PDF复制到result目录
4. **清理中间文件** - 删除编译过程中产生的中间文件（.aux, .log, .out, .toc等）

## 快速使用

### 方式1：使用Python直接运行

```bash
cd /home/dreamer/Project/test_document
python3 build_documents.py
```

### 方式2：使用Bash脚本包装（可选）

如果需要在生产环境中使用，可以创建一个bash脚本包装：

```bash
#!/bin/bash
cd /path/to/test_document
python3 build_documents.py
```

## 输出说明

### 结果文件位置

生成的PDF文件存储在 `result/` 目录中：
- `result/test_plan.pdf` - 测试大纲文档
- `result/test_case.pdf` - 测试细则文档
- `result/test_report.pdf` - 测试报告文档

### 编译日志

脚本会输出详细的编译进度：
- ✅ 表示成功
- ❌ 表示失败
- ⚠️ 表示警告（PDF已生成但有问题）

### 中间文件清理

编译完成后，以下中间文件会自动删除：
- `.aux` - LaTeX辅助文件
- `.log` - 编译日志
- `.out` - 书签信息
- `.toc` - 目录信息
- `.fls` - 文件列表
- `.fdb_latexmk` - latexmk数据库

## 脚本架构

### 核心类：DocumentBuilder

```python
class DocumentBuilder:
    def __init__(self, project_root)       # 初始化
    def generate_latex(doc_info)           # 生成LaTeX文件
    def compile_latex(doc_info)            # 编译为PDF
    def copy_pdf_to_result(doc_info)       # 复制到输出目录
    def cleanup_intermediate_files(doc_info) # 清理中间文件
    def build_document(doc_info)           # 完整构建流程
    def build_all()                        # 构建所有文档
```

### 处理流程

对于每个文档（test_plan/test_case/test_report）：

```
生成LaTeX ──> 编译PDF ──> 复制到result ──> 清理中间文件
     ↓           ↓           ↓                   ↓
  .tex文件    plan/case/  .pdf文件          清理.aux等
            report.pdf
```

## 错误处理

脚本包含以下错误处理机制：

1. **检查文件存在性** - 验证项目目录和生成的文件
2. **超时保护** - 单个操作超时设置：
   - 脚本执行：60秒
   - 编译执行：120秒
3. **异常捕获** - 捕获系统异常并输出错误信息
4. **非致命错误** - 即使LaTeX有警告，也会生成PDF（使用nonstopmode）

## 配置修改

### 添加新的文档类型

编辑 `build_documents.py` 中的 `self.documents` 列表：

```python
self.documents = [
    {
        "name": "document_name",
        "script": "generate_script.py",
        "main_file": "main.tex",
        "output_pdf": "output.pdf",
    },
    # ... 添加新文档类型
]
```

### 修改输出目录

脚本会自动在项目根目录下创建 `result` 目录。如需修改，编辑初始化部分：

```python
self.result_dir = self.project_root / "your_output_dir"
```

## 依赖要求

- Python 3.6+
- xelatex（LaTeX编译器）
- 生成脚本：
  - `scripts/generate_test_plan_main.py`
  - `scripts/generate_test_case_main.py`
  - `scripts/generate_test_report_main.py`

## 常见问题

### Q: 编译出现警告但PDF仍生成，这是正常的吗？

A: 是的，脚本使用 `nonstopmode` 模式，允许在有非致命错误的情况下继续编译。这通常是LaTeX格式或包的警告，不影响最终PDF。

### Q: 如何查看详细的编译日志？

A: 编译过程中的日志会被保存在各编译目录中（如 `test_plan/plan.log`）。如果编译失败，脚本会输出最后2000字节的日志。

### Q: 是否可以并行编译多个文档？

A: 当前脚本按顺序编译。如需并行，可以修改 `build_all()` 使用Python的 `multiprocessing` 或 `concurrent.futures`。

### Q: 编译失败了怎么办？

A: 按照以下步骤排查：
1. 检查生成脚本是否正确：`python scripts/generate_test_plan_main.py`
2. 检查LaTeX文件是否生成：查看 `test_plan/plan.tex` 等文件
3. 手动编译测试：`cd test_plan && xelatex plan.tex`
4. 查看编译日志：`cat test_plan/plan.log`

## 脚本版本

- 版本：1.0
- 创建日期：2025-12-25
- 支持文档类型：大纲、细则、报告

