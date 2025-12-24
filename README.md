# 软件测试大纲、细则、报告相关生产脚本

本目录下包含了软件测试过程中常用的大纲、细则和报告的模板文件。这些模板旨在帮助测试人员规范化测试流程，提高测试效率和质量。

通过运行脚本 `generate_test_plan.py`, `generate_test_case.py`, `generate_test_report.py` 可以生成对应的 latex 文件。

编译 latex 文件，可以生产测试大纲、细则和报告。

## 目录结构

### TEST_PLAN

存放测试大纲输出文件。

### TEST_CASE

存放测试细则输出文件。

### TEST_REPORT

存放测试报告输出文件。

## 测试数据

### 测试验收指标

./data/test_metrics 中存放，每个指标一个 yaml 文件, 文件名格式为 `00-metric-name.yaml`, 文件命名规则为：

- 其中 `00` 为测试指标编号,
- `metric-name` 为指标名称.

实例：

- `01-response-time.yaml` 表示编号为 01 的验收指标。

```yaml

```

### 测试项

./data/test_plan 中存放，每个测试项一个 yaml 文件, 文件名格式为 `000-test-item-name.yaml`, 文件命名规则为：

- 其中 `000` 为测试项编号，三位数字，从 001 开始递增.
- `test-item-name` 为测试项名称.

### 测试用例

./data/test_case 中存放，每个用例一个 yaml 文件, 文件名格式为 `000-001-test-case-name.yaml`, 文件命名规则为：

- 其中 `000` 为测试项编号，三位数字，从 001 开始递增.
- `001` 为该测试项下的用例编号，三位数字，从 001 开始递增.
- `test-case-name` 为用例名称.

## 脚本

### generate_test_plan.py

基于 ./data/test_plan 中的 yaml 文件, 生成测试大纲的主要部分，形成 latex 文件；

### generate_test_case.py

基于 ./data/test_case 中的 yaml 文件, 生成测试细则的主要部分，形成 latex 文件；

### generate_test_report.py

基于 ./data/test_case 中的 yaml 文件, 生成测试报告的主要部分，形成 latex 文件；

## template

存放 latex 模板文件，用于生成测试大纲、细则和报告的 latex 文件。

## common

存放公共的 latex 模板文件，用于生成测试大纲、细则和报告的 latex 文件。

## 注意事项

- 测试大纲、细则和报告的模板文件均为 latex 格式，需要使用 latex 编译器进行编译。
- 测试数据中的 yaml 文件均为 utf-8 编码格式，建议使用 utf-8 编码的文本编辑器进行编辑。
- 生成的 latex 文件需要根据实际需求进行调整和修改，以满足具体项目的要求。
