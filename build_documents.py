#!/usr/bin/env python3
"""
自动编译测试文档脚本

该脚本执行以下操作：
1. 调用生成脚本生成LaTeX源文件
2. 使用xelatex编译LaTeX为PDF
3. 将PDF移动到result目录
4. 删除编译中间文件
"""

import sys
import shutil
import subprocess
from pathlib import Path


class DocumentBuilder:
    """文档构建器"""

    def __init__(self, project_root):
        self.project_root = Path(project_root)
        self.scripts_dir = self.project_root / "scripts"
        self.result_dir = self.project_root / "result"
        self.result_dir.mkdir(exist_ok=True)

        self.documents = [
            {
                "name": "test_plan",
                "script": "generate_test_plan_main.py",
                "main_file": "plan.tex",
                "output_pdf": "plan.pdf",
            },
            {
                "name": "test_case",
                "script": "generate_test_case_main.py",
                "main_file": "case.tex",
                "output_pdf": "case.pdf",
            },
            {
                "name": "test_report",
                "script": "generate_test_report_main.py",
                "main_file": "report.tex",
                "output_pdf": "report.pdf",
            },
        ]

    def generate_metrics_coverage(self):
        """生成指标与测试项覆盖关系表"""
        script_path = self.scripts_dir / "generate_metrics_coverage_table.py"

        print(f"\n{'='*60}")
        print("生成指标与测试项覆盖关系表...")
        print(f"{'='*60}")

        if not script_path.exists():
            print(f"❌ 脚本不存在: {script_path}")
            return False

        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode != 0:
                print(f"❌ 指标覆盖关系表生成失败")
                print(f"错误输出: {result.stderr}")
                return False

            print(f"✅ 指标覆盖关系表生成成功")
            if result.stdout:
                # 打印脚本的输出信息
                for line in result.stdout.split('\n'):
                    if line.strip():
                        print(f"  {line}")
            return True

        except subprocess.TimeoutExpired:
            print(f"❌ 指标覆盖关系表生成超时")
            return False
        except Exception as e:
            print(f"❌ 指标覆盖关系表生成异常")
            print(f"错误: {e}")
            return False

    def generate_test_items_specifies(self):
        """生成测试项表格"""
        script_path = self.scripts_dir / "generate_test_items_specifies.py"

        print(f"\n{'='*60}")
        print("生成测试项表格...")
        print(f"{'='*60}")

        if not script_path.exists():
            print(f"❌ 脚本不存在: {script_path}")
            return False

        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode != 0:
                print(f"❌ 测试项表格生成失败")
                print(f"错误输出: {result.stderr}")
                return False

            print(f"✅ 测试项表格生成成功")
            if result.stdout:
                # 打印脚本的输出信息
                for line in result.stdout.split('\n'):
                    if line.strip():
                        print(f"  {line}")
            return True

        except subprocess.TimeoutExpired:
            print(f"❌ 测试项表格生成超时")
            return False
        except Exception as e:
            print(f"❌ 测试项表格生成异常")
            print(f"错误: {e}")
            return False

    def generate_latex(self, doc_info):
        """调用生成脚本生成LaTeX文件"""
        script_path = self.scripts_dir / doc_info["script"]
        doc_name = doc_info["name"]

        print(f"\n{'='*60}")
        print(f"生成 {doc_name} LaTeX文件...")
        print(f"{'='*60}")

        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode != 0:
                print(f"❌ 生成失败: {doc_name}")
                print(f"错误输出: {result.stderr}")
                return False

            print(f"✅ {doc_name} LaTeX文件生成成功")
            if result.stdout:
                print(result.stdout)
            return True

        except subprocess.TimeoutExpired:
            print(f"❌ 生成超时: {doc_name}")
            return False
        except Exception as e:
            print(f"❌ 生成异常: {doc_name}")
            print(f"错误: {e}")
            return False

    def compile_latex(self, doc_info):
        """使用xelatex编译LaTeX文件（编译两次以正确生成目录）"""
        doc_name = doc_info["name"]
        doc_dir = self.project_root / doc_name
        main_file = doc_info["main_file"]

        print(f"\n{'='*60}")
        print(f"编译 {doc_name} 为PDF...")
        print(f"{'='*60}")

        if not doc_dir.exists():
            print(f"❌ 目录不存在: {doc_dir}")
            return False

        latex_file = doc_dir / main_file
        if not latex_file.exists():
            print(f"❌ LaTeX文件不存在: {latex_file}")
            return False

        all_stdout = ""  # 收集所有编译输出
        has_errors = False
        pdf_file = None

        try:
            # 编译两次以正确生成目录、书签等
            for i in range(1, 3):
                print(f"第 {i} 次编译...")

                cmd = [
                    "xelatex",
                    "-interaction=nonstopmode",
                    main_file
                ]

                result = subprocess.run(
                    cmd,
                    cwd=str(doc_dir),
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                all_stdout += result.stdout

                # 检查是否有致命错误
                if "Fatal error" in result.stdout or "Emergency stop" in result.stdout:
                    has_errors = True
                    print(f"⚠️  第 {i} 次编译有致命错误")
                    for line in result.stdout.split('\n'):
                        if '!' in line or 'Error' in line:
                            print(f"  {line}")

                pdf_file = doc_dir / doc_info["output_pdf"]
                if not pdf_file.exists() and i == 2:
                    print(f"❌ PDF文件生成失败: {pdf_file}")
                    print("编译日志（最后2000字符）:")
                    print(all_stdout[-2000:] if len(all_stdout) > 2000 else all_stdout)
                    return False

            print(f"✅ 编译完成（共2次）")

            if has_errors:
                print(f"⚠️  {doc_name} 编译有错误（但PDF已生成）")
            else:
                print(f"✅ {doc_name} PDF编译成功")

            return True

        except subprocess.TimeoutExpired:
            print(f"❌ 编译超时: {doc_name}")
            return False
        except Exception as e:
            print(f"❌ 编译异常: {doc_name}")
            print(f"错误: {e}")
            return False

    def copy_pdf_to_result(self, doc_info):
        """复制PDF到result目录"""
        doc_name = doc_info["name"]
        doc_dir = self.project_root / doc_name
        pdf_file = doc_dir / doc_info["output_pdf"]
        result_pdf = self.result_dir / f"{doc_name}.pdf"

        if not pdf_file.exists():
            print(f"❌ PDF文件不存在: {pdf_file}")
            return False

        try:
            shutil.copy2(pdf_file, result_pdf)
            print(f"✅ 已复制PDF到: {result_pdf}")
            return True
        except Exception as e:
            print(f"❌ 复制PDF失败: {e}")
            return False

    def cleanup_intermediate_files(self, doc_info):
        """删除编译中间文件"""
        doc_name = doc_info["name"]
        doc_dir = self.project_root / doc_name

        # 中间文件扩展名
        intermediate_extensions = [".aux", ".log", ".out", ".toc", ".fls", ".fdb_latexmk"]

        cleaned_count = 0
        for ext in intermediate_extensions:
            for file in doc_dir.glob(f"*{ext}"):
                try:
                    file.unlink()
                    cleaned_count += 1
                except Exception as e:
                    print(f"⚠️  无法删除: {file} ({e})")

        if cleaned_count > 0:
            print(f"✅ 清理了 {cleaned_count} 个中间文件")
        return True

    def build_document(self, doc_info):
        """构建单个文档的完整流程"""
        doc_name = doc_info["name"]
        print(f"\n\n{'#'*60}")
        print(f"开始构建: {doc_name}")
        print(f"{'#'*60}")

        # 0. 生成指标与测试项覆盖关系表以及测试项表格（仅在第一个文档时执行）
        if doc_name == self.documents[0]["name"]:
            if not self.generate_metrics_coverage():
                print(f"⚠️  指标覆盖关系表生成失败，继续构建...")
            if not self.generate_test_items_specifies():
                print(f"⚠️  测试项表格生成失败，继续构建...")

        # 1. 生成LaTeX
        if not self.generate_latex(doc_info):
            print(f"⚠️  跳过后续步骤")
            return False

        # 2. 编译LaTeX
        if not self.compile_latex(doc_info):
            print(f"⚠️  跳过后续步骤")
            return False

        # 3. 复制PDF到result目录
        if not self.copy_pdf_to_result(doc_info):
            return False

        # 4. 清理中间文件
        self.cleanup_intermediate_files(doc_info)

        print(f"\n✅ {doc_name} 构建完成\n")
        return True

    def build_all(self):
        """构建所有文档"""
        print("\n" + "="*60)
        print("测试文档自动编译系统")
        print("="*60)

        results = {}
        for doc_info in self.documents:
            success = self.build_document(doc_info)
            results[doc_info["name"]] = success

        # 输出总结
        print("\n" + "="*60)
        print("编译总结")
        print("="*60)

        for doc_name, success in results.items():
            status = "✅ 成功" if success else "❌ 失败"
            print(f"{doc_name}: {status}")

        # 输出result目录内容
        print("\n" + "="*60)
        print("输出文件位置")
        print("="*60)
        print(f"result目录: {self.result_dir}")
        print("\n已生成文件:")
        if self.result_dir.exists():
            for pdf_file in sorted(self.result_dir.glob("*.pdf")):
                size_mb = pdf_file.stat().st_size / (1024 * 1024)
                print(f"  - {pdf_file.name} ({size_mb:.2f} MB)")

        # 返回是否全部成功
        return all(results.values())


def main():
    """主函数"""
    project_root = Path(__file__).parent
    builder = DocumentBuilder(project_root)

    success = builder.build_all()

    print("\n" + "="*60)
    if success:
        print("✅ 所有文档构建成功!")
        return 0
    else:
        print("❌ 部分文档构建失败，请检查上面的错误信息")
        return 1


if __name__ == "__main__":
    sys.exit(main())
