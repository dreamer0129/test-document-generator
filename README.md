# TestDoc Generator

> 🎯 **从结构化数据自动生成专业的软件测试文档** - 使用 YAML 数据定义测试信息，一键生成规范的测试大纲、细则和报告。

![Status](https://img.shields.io/badge/status-in%20progress-yellow)
![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ 核心特性

- **📋 模块化数据结构** - 采用层级目录结构组织测试数据，支持无限级子模块嵌套
- **🚀 自动化生成** - 从 YAML 配置一键生成 LaTeX 文档，无需手动排版
- **📐 规范化格式** - 内置专业测试文档格式规范，确保文档风格一致
- **🔗 追踪关联** - 支持测试需求、指标、用例之间的关联追踪
- **🎨 可定制模板** - 灵活的 LaTeX 模板系统，易于定制和扩展
- **📦 开箱即用** - 提供完整的模板示例和测试数据，快速上手

---

## 📚 快速开始

### 1️⃣ 项目结构概览

```
test-document/
├── data/                          # 测试数据（YAML 格式）
│   ├── 00-test-metrics/          # 验收指标
│   └── 01-test-data/             # 测试项与测试用例（支持层级结构）
│
├── scripts/                       # 生成脚本
│   ├── generate_test_plan_main.py      # 生成测试大纲
│   ├── generate_test_case_main.py      # 生成测试细则
│   └── generate_test_report_main.py    # 生成测试报告
│
├── template/                      # 文档特定模板
│   ├── 00-plan/                  # 测试大纲模板
│   ├── 01-case/                  # 测试细则模板
│   └── 02-report/                # 测试报告模板
│
├── common/                        # 公共 LaTeX 模板
│   ├── cover.tex                 # 封面
│   ├── toc.tex                   # 目录
│   └── styles.tex                # 样式定义
│
├── TEST_PLAN/                     # 输出：测试大纲
├── TEST_CASE/                     # 输出：测试细则
├── TEST_REPORT/                   # 输出：测试报告
│
└── README.md
```

### 2️⃣ 基本使用

```bash
# 生成测试大纲
python scripts/generate_test_plan_main.py

# 生成测试细则
python scripts/generate_test_case_main.py

# 生成测试报告
python scripts/generate_test_report_main.py

# 编译 LaTeX 生成最终 PDF
cd TEST_PLAN && xelatex -interaction=nonstopmode plan.tex
```

---

## 📖 详细使用指南

### 测试数据组织

#### 🏷️ 验收指标 (`data/00-test-metrics/`)

存储测试验收指标，每个指标一个 YAML 文件。

**文件命名规则**: `XX-metric-name.yaml`

- `XX`: 指标编号（两位数字）
- `metric-name`: 指标名称

**示例**: `01-response-time.yaml`

```yaml
编号: 01
来源: 合同
内容: 系统响应时间不超过 500ms
```

#### 🔍 测试项 (`data/01-test-data/`)

采用**层级目录结构**组织，支持模块嵌套。每个测试项用一个 `plan.yaml` 文件表示，测试项内的测试用例存放在同目录下的 `test_case/` 子目录中。

**目录结构示例**:

```
01-test-data/
├── 001-login-module/              # 父模块
│   ├── metadata.yaml              # 模块元数据
│   ├── plan.yaml                  # 测试项
│   ├── test_case/                 # 测试用例目录
│   │   ├── 001-test-case.yaml     # 用例 1
│   │   └── 002-test-case.yaml     # 用例 2
│   └── 001-auth-submodule/        # 子模块
│       ├── metadata.yaml
│       ├── plan.yaml              # 测试项
│       └── test_case/
│           └── 001-test-case.yaml
└── 002-user-module/
    ├── metadata.yaml
    ├── plan.yaml
    └── test_case/
        └── 001-test-case.yaml
```

**metadata.yaml 格式**:

```yaml
MODULE_NAME: 001-login-module
MODULE_ID: login-module
```

**测试项 YAML 格式** (`plan.yaml`):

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

#### ✅ 测试用例 (`data/01-test-data/*/test_case/`)

测试用例存放在测试项所在目录下的 `test_case/` 子目录中，与其对应的测试项保持紧密的组织关系。每个测试用例一个 YAML 文件。

**目录结构示例**:

```
01-test-data/
├── 001-login-module/
│   ├── metadata.yaml
│   ├── plan.yaml              # 测试项
│   ├── test_case/             # 测试用例目录
│   │   ├── 001-test-case.yaml # 用例 1
│   │   └── 002-test-case.yaml # 用例 2
│   └── 002-auth-submodule/    # 子模块
│       ├── metadata.yaml
│       ├── plan.yaml
│       └── test_case/
│           └── 001-test-case.yaml
```

**测试用例 YAML 格式** (`001-test-case.yaml`):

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

---

## 🛠️ 项目状态

| 功能         | 状态        | 说明                           |
| ------------ | ----------- | ------------------------------ |
| 核心脚本框架 | 🚧 进行中   | 实现 Python 生成器             |
| 测试大纲生成 | 🚧 进行中   | 基础功能实现中                 |
| 测试细则生成 | 🚧 进行中   | 等待模板完整后实现             |
| 测试报告生成 | 🚧 进行中   | 统计分析功能实现中             |
| LaTeX 模板   | ⚠️ 部分完成 | 大纲模板完成，细则和报告待补充 |
| 使用文档     | 🚧 进行中   | 本文档持续更新                 |

---

## 📝 技术规范

### LaTeX 文档格式要求

遵循以下格式规范生成专业的测试文档：

**字体设置**:

- 标题：宋体五号，加粗
- 正文：宋体五号
- 表头：宋体小五，加粗，居中
- 行距：固定值 18 磅

**文档结构**:

1. 封面 + 空白页
2. 附页 + 空白页
3. 修订版本历史 + 空白页
4. 目录 + 空白页
5. 正文各章节

**多级列表**: 支持 5 级列表

```
1.
1.1.
1.1.1.
1.1.1.1.
1.1.1.1.1.
```

详见 [`template/格式.md`](./template/格式.md)

### Python 脚本要求

- Python 3.8+
- 依赖包：PyYAML, Jinja2（待确定）
- UTF-8 编码
- 模块化设计，易于扩展

---

## 🎯 开发路线

### Phase 1: 基础设施 (进行中)

- [ ] 创建 YAML 加载模块
- [ ] 创建目录遍历和元数据解析模块
- [ ] 建立 LaTeX 生成基础框架
- [ ] 完善公共 LaTeX 模板

### Phase 2: 测试大纲生成器 (计划中)

- [ ] 实现 `generate_test_plan_main.py`
- [ ] 完成测试大纲 LaTeX 模板
- [ ] 验证生成的文档质量

### Phase 3: 测试细则生成器 (计划中)

- [ ] 实现 `generate_test_case_main.py`
- [ ] 集成测试细则模板
- [ ] 支持测试步骤表格生成

### Phase 4: 测试报告生成器 (计划中)

- [ ] 实现 `generate_test_report_main.py`
- [ ] 添加统计分析功能
- [ ] 支持执行结果统计

### Phase 5: 完善优化 (计划中)

- [ ] 丰富示例数据
- [ ] 完善使用文档
- [ ] 添加命令行参数
- [ ] 性能优化

---

## 📋 常见问题

**Q: 如何修改文档样式？**
A: 修改 `common/styles.tex` 中的全局样式定义，或修改 `template/` 目录下对应文档的特定模板。

**Q: 支持多语言吗？**
A: 当前仅支持中文，后续可扩展国际化支持。

**Q: 如何添加新的测试项或用例？**
A: 按照数据格式规范在 `data/` 目录下创建相应的 YAML 文件，重新运行脚本即可。

**Q: 能否使用其他格式代替 LaTeX？**
A: 当前架构基于 LaTeX，后续可扩展支持 Markdown、Word 等格式。

---

## 📦 依赖

- Python 3.8+
- PyYAML
- Jinja2
- xelatex（用于 LaTeX 编译）

---
