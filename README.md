# 英文电子书生词提取工具

一个可离线运行的 Python 命令行工具：从英文 `txt/pdf` 提取文本，按词汇量筛选生词，按出现频率排序并导出词表与报告。

## 快速启动

```bash
python -m pip install -r requirements.txt
python vocab_tool.py data/sample_input.txt --vocab 3000 --output ./out
```

运行后会在 `out/` 下生成：

- `sample_input_vocabulary.txt`
- `sample_input_report.txt`

## 文档导航

- 使用说明（环境准备、参数、示例、报告字段）：[`docs/USAGE.md`](docs/USAGE.md)
- 架构总览（设计思路、主流程、模块分层）：[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- 模块说明（核心类/函数与调用关系）：[`docs/MODULES.md`](docs/MODULES.md)
- 测试用例说明（每个测试覆盖场景）：[`docs/TEST_CASES.md`](docs/TEST_CASES.md)
- 变更日志（关键行为变更）：[`docs/CHANGELOG.md`](docs/CHANGELOG.md)
- 待办事项（已知问题与优化方向）：[`docs/TODO.md`](docs/TODO.md)

## 常用命令

```bash
# 按考试等级提取
python vocab_tool.py book.pdf --level cet6 --output ./out

# 按 CEFR 等级提取
python vocab_tool.py book.txt --cefr b2 --output ./out

# 使用自定义词频表并导出 CSV
python vocab_tool.py book.txt --wordlist ./my_freq.csv --vocab 6000 --csv --output ./out
```

## 运行测试（与 CI 一致）

```bash
PYTHONPATH=. pytest -q
```

