#!/usr/bin/env python3
"""
测试编译两次功能
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from build_documents import DocumentBuilder

def main():
    builder = DocumentBuilder(project_root)

    # 只构建test_plan文档
    test_plan_info = {
        "name": "test_plan",
        "script": "generate_test_plan_main.py",
        "main_file": "plan.tex",
        "output_pdf": "plan.pdf",
    }

    print("测试编译两次功能...")

    # 跳过生成步骤，直接测试编译
    # 确保LaTeX文件存在
    doc_dir = project_root / "test_plan"
    latex_file = doc_dir / "plan.tex"

    if not latex_file.exists():
        print(f"❌ LaTeX文件不存在: {latex_file}")
        print("请先生成LaTeX文件")
        return 1

    print(f"✅ LaTeX文件存在: {latex_file}")

    # 测试compile_latex方法
    print("\n调用compile_latex方法...")
    success = builder.compile_latex(test_plan_info)

    if success:
        print("\n✅ 编译成功！")
        # 检查是否生成了PDF
        pdf_file = doc_dir / "plan.pdf"
        if pdf_file.exists():
            print(f"✅ PDF文件已生成: {pdf_file}")
        else:
            print(f"❌ PDF文件未生成")
    else:
        print("\n❌ 编译失败")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())