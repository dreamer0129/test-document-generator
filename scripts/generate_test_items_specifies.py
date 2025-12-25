# 生成所有测试表格的latex代码，放入04-test-items-specifies.tex文件中

# 读取所有测试项的plan.yaml文件，按照文件夹名排序，优先读取000-***文件夹下的文件，然后是001-***，依次类推
# 每个测试项表格的名字为测试项名称字段的值
# data/01-test-data/下的测试项按照文件夹进行模块化组织，每个文件夹下的测试项为一个模块，模块名名和模块ID为该文件下的metadata.json指定；
# 如果一个文件夹下没有metadata.json文件，则代表该文件夹为一个测试项，每个测试项文件夹包含一个plan.yaml文件和test_cases文件夹, test_cases文件夹下包含该测试项的所有测试用例yaml文件
# 每个模块下可以包含子模块，子模块为该模块下的子文件夹，子模块的组织方式和模块相同
# 根据文件夹的组织方式，生成对应的测试项表格。
# 测试项表格参考 template/00-plan/demo/测试项表格.png
# 编写了文档也按照该组织方式进行组织，每个模块为一个章节，每个子模块为该章节下的子章节，测试项表格放在对应的章节或子章节下，章节的标题为模块名（模块ID）

# 例如：data/01-test-data/001-parent-module1/001-child-module/plan.yaml文件中, 001-child-module文件夹下有个plan.yaml文件，表示该文件夹为一个测试项；001-parent-module1文件夹下有个metadata.json文件，表示该文件夹为一个模块，001-child-module文件夹为001-parent-module1的子模块
# 则生成的文档结构为：
# 章节：001-parent-module1（模块名）
#   子章节：001-child-module（子模块名）
#     测试项表格：plan.yaml文件中的测试项名称字段的值


