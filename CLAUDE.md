# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**TestDoc Generator** is a Python-based system that automatically generates professional testing documentation in LaTeX format from structured YAML data. The system supports hierarchical test organization and produces three document types: test plans (大纲), test cases (细则), and test reports (报告).

Core concept: Transform structured test data (YAML) → Python processing → LaTeX Source File → PDF documents.

## Essential Commands

### Running Document Generators

```bash
# Generate test plan (大纲) document from YAML test data
python scripts/generate_test_plan_main.py

# Generate test case (细则) document from YAML test data
python scripts/generate_test_case_main.py

# Generate test report (报告) document from YAML test data
python scripts/generate_test_report_main.py
```

### LaTeX Compilation to PDF

```bash
# Compile generated LaTeX to PDF (must run from output directory)
cd test_plan && xelatex -interaction=nonstopmode plan.tex
cd test_case && xelatex -interaction=nonstopmode case.tex
cd test_report && xelatex -interaction=nonstopmode report.tex
```

## High-Level Architecture

The system uses a modular chapter-based approach where each document section is generated as an independent LaTeX file, then combined using LaTeX's `\input` command for final compilation.

### Data Flow Pipeline

```text
YAML Test Data (data/)
    ↓
YAMLLoader (loads & parses YAML files)
    ↓
DirectoryWalker (builds hierarchical module structure with metadata)
    ↓
Chapter Generator (generates individual LaTeX chapter files)
    ├─ Common Chapters (cover, toc, revision_history, etc.)
    ├─ Data Chapters (section 4: test items/cases content)
    └─ Traceability Chapters (requirements traceability tables)
    ↓
Main Document Generator (combines chapters using \input)
    ↓
Complete LaTeX Document (TEST_PLAN/, TEST_CASE/, TEST_REPORT/)
    ↓
xelatex (compiles to PDF)
```

### Directory Organization

- **`data/00-test-metrics/`** - Acceptance criteria YAML files (XX-metric-name.yaml format)
- **`data/01-test-data/`** - Hierarchical test modules with metadata.yaml, plan.yaml, and test_case/ subdirectories
- **`scripts/`** - Python modules for YAML loading, directory traversal, chapter generation, and main entry points
- **`template/`** - Document-specific chapter templates (00-plan, 01-case, 02-report subdirectories)
- **`common/`** - Shared LaTeX components (styles.tex, cover.tex, toc.tex, revision_history.tex, attachment.tex)
- **`TEST_PLAN/, TEST_CASE/, TEST_REPORT/`** - Output directories containing:
  - Individual chapter files (\*.tex) - common chapters, data chapters, and traceability chapters
  - Main document file using `\input` to combine chapters
  - Compiled PDF files

### Chapter-Based Generation

The system generates documents using a modular chapter approach:

**1. Common Chapters** - Standard sections for all document types:

- Cover page (from common/cover.tex)
- Table of contents (from common/toc.tex)
- Revision history (from common/revision_history.tex)
- Attachment/references (from common/attachment.tex)

**2. Data-Driven Chapters** - Generated from YAML test data:

- Section 4 content (test plans/cases/results based on plan.yaml and test_case/ data)
- Requirements traceability tables (section 5/7, mapped from metrics and test requirements)

**3. Document Assembly** - Main document combines chapters using LaTeX `\input`:

```latex
\input{common/cover.tex}
\input{common/toc.tex}
\input{chapters/section-04.tex}           % Data-driven content
\input{chapters/section-05-traceability.tex}  % Requirements traceability
\input{common/attachment.tex}
```

This modular approach enables:

- Independent chapter updates without regenerating entire documents
- Clear separation between static structure and dynamic content
- Flexible document assembly and future customization

### Module Hierarchy System

The `DirectoryWalker` parses test data using a metadata-based hierarchical structure:

1. Each directory level requires a `metadata.yaml` file with `MODULE_NAME` and `MODULE_ID` fields
2. Test items are defined in `plan.yaml` at each module level
3. Test cases reside in `test_case/` subdirectory alongside their parent `plan.yaml`
4. Supports unlimited nesting of submodules (subdirectories with metadata.yaml)
5. `ModuleMetadata` class tracks parent-child relationships and nesting level

## Test Data Schema

### Metrics (`data/00-test-metrics/XX-metric-name.yaml`)

```yaml
编号: 01
来源: 合同
内容: 系统响应时间不超过 500ms
```

### Test Plans (`data/01-test-data/*/plan.yaml`)

```yaml
测试项名称: 用户登录功能
标识: login_basic
测试要求: 验证用户能够成功登录系统
测试策略与方法:
  - 测试策略: 黑盒测试
  - 测试方法: 功能测试
假设与约束:
  - 假设: 系统正常运行
  - 约束: 需要网络连接
优先级: 高
测试终止条件: 所有测试用例执行完毕
需求追踪关系: REQ-001
指标追踪关系: 01-metrics
```

### Test Cases (`data/01-test-data/*/test_case/XXX-test-case.yaml`)

```yaml
测试用例名称: 正常用户登录
标识: TC-001-001
追踪关系: test_plan_001
测试用例综述: 测试正常用户使用正确的用户名密码登录系统
用例初始化: 系统已启动，用户未登录
前提与约束: 网络连接正常
测试用例类型: 有效类
测试步骤:
  - 序号: 1
    输入及操作: 输入用户名 admin
    期望结果: 用户名输入框显示 admin
  - 序号: 2
    输入及操作: 输入密码 password123
    期望结果: 密码输入框显示 ****
  - 序号: 3
    输入及操作: 点击登录按钮
    期望结果: 系统提示登录成功，跳转到首页
测试用例终止条件: 用户成功登录或出现错误提示
测试结果判定准则: 系统成功跳转到首页视为通过
测试用例执行结果: 通过
设计人员: 张三
操作人员: 李四
测试人员: 王五
测试时间: 2024-01-15
```

### Module Metadata (`data/01-test-data/*/metadata.yaml`)

```yaml
MODULE_NAME: 001-login-module
MODULE_ID: login-module
```

## Template System

### Template Organization Philosophy

- **Common templates** (`common/`): Reusable across all document types (page styling, headers, footers, document structure)
- **Document-specific templates** (`template/{00-plan,01-case,02-report}/`): Customized content layouts per document type
- Both use LaTeX and Jinja2 syntax for dynamic content generation

### Key Template Files

- `common/styles.tex` - Global LaTeX formatting (fonts, line spacing, colors)
- `common/cover.tex` - Cover page template
- `common/toc.tex` - Table of contents template
- `common/attachment.tex` - Attachment/references page
- `common/revision_history.tex` - Revision history page
