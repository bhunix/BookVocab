# 测试用例说明文档

## 1. 文档目的

本文档说明当前测试集的实现方式和覆盖场景，帮助开发者快速理解：

- 每个测试用例验证了什么
- 用例如何构造输入（TXT/PDF/词频表/CLI 参数）
- 测试覆盖到哪些核心流程与边界条件

## 2. 测试文件总览

- `tests/test_tool.py`
  - 核心功能测试（对应需求文档 T01~T12）+ 仓库示例文件回归
- `tests/test_word_quality.py`
  - 噪声词过滤与短词质量判定专项测试（包含 TXT/PDF 集成）
- `tests/test_source_validity.py`
  - 辅助断言工具：验证导出词必须可追溯到源文本词形

## 3. `tests/test_tool.py` 用例说明

### T01~T12 基础功能用例

- `test_t01_txt_parse`
  - 实现：在 `tmp_path` 动态创建 `a.txt`，调用 `TxtExtractor.extract`。
  - 覆盖：TXT 读取与空行处理基础能力。

- `test_t02_pdf_parse`
  - 实现：用 PyMuPDF 动态生成 PDF，写入 `Hello reader`，调用 `PdfExtractor.extract`。
  - 覆盖：PDF 提取链路可用，且清洗后保留正文内容。

- `test_t03_vocab_priority`
  - 实现：同时传 `vocab/level/cefr` 给 `resolve_vocab_size`。
  - 覆盖：词汇量参数优先级 `--vocab > --level > --cefr`。

- `test_t04_wordlist_load`
  - 实现：动态生成 TXT/CSV 两种词频表，调用 `DataManager.load_word_ranks`。
  - 覆盖：词频表多格式加载与 rank 解析。

- `test_t04b_default_wordlist_is_data_coca_freq_csv`
  - 实现：`load_word_ranks(None)` 并断言来源路径。
  - 覆盖：默认词频表回退策略（`data/coca_freq.csv`）。

- `test_t05_known_word_rule`
  - 实现：构造 rank 字典并调用 `classify_words`。
  - 覆盖：`rank <= vocab_size` 判定为已知词。

- `test_t06_lemmatization`
  - 实现：`Tokenizer.tokenize_with_case("running better")`。
  - 覆盖：词形还原与不规则词映射（`better -> good`）。

- `test_t06b_no_derivational_jump_for_content`
  - 实现：对 `content` 分词还原并断言 lemma 不漂移。
  - 覆盖：避免错误派生还原（如历史问题 `content -> container`）。

- `test_t07_proper_noun_filter`
  - 实现：`John runs` 进入 `WordFilter`，其中 `john` 不在词频表。
  - 覆盖：专有名词过滤规则。

- `test_t08_sorting_rules`
  - 实现：手工构造计数和词频排名，调用 `rank_unknown_words`。
  - 覆盖：排序规则：出现频次降序，同频按 rank 升序。

- `test_t09_txt_output_format`
  - 实现：构造 CLI 参数调用 `run`，读取导出 TXT。
  - 覆盖：输出格式合法（每行字母词）+ 导出词可追溯源文本。

- `test_t10_top_limit`
  - 实现：传 `top=2` 调用 `run`，断言导出词数量上限。
  - 覆盖：`--top` 限制生效。

- `test_t11_missing_input`
  - 实现：传不存在输入路径给 `run`。
  - 覆盖：输入文件缺失错误码（返回 `2`）。

- `test_t12_missing_wordlist`
  - 实现：切换到空目录并令 `embedded_data_dir` 指向不存在路径。
  - 覆盖：默认词频表不可用时抛出 `FileNotFoundError`。

### 仓库样例回归用例

- `test_repo_sample_input_txt_vocab_from_source`
  - 实现：用 `data/sample_input.txt` 运行完整流程（含 CSV 导出）。
  - 覆盖：TXT 真实样例链路 + 导出词源可追溯。

- `test_repo_sample_input_pdf_vocab_from_source`
  - 实现：用 `data/sample_input.pdf` 运行完整流程。
  - 覆盖：PDF 真实样例链路 + 导出词源可追溯。

## 4. `tests/test_word_quality.py` 用例说明

### 结构噪声与短词质量规则

- `test_structural_garbage_detects_noise`
  - 实现：直接调用 `is_structural_garbage` 检查 `cccccc/xxxyyy/hello`。
  - 覆盖：结构噪声判定基线。

- `test_ranked_short_noise_words_are_filtered`
  - 实现：调用 `should_drop_short_lemma` 检查 `foo/op/hdl`。
  - 覆盖：短词低质量黑名单过滤。

- `test_ranked_short_common_words_are_kept`
  - 实现：调用 `should_drop_short_lemma` 检查 `in/is/to`。
  - 覆盖：短词白名单保留，避免误删常见词。

- `test_ranked_short_noise_filtered_in_wordfilter_pipeline`
  - 实现：构造 `word_ranks` 中包含 `foo/op/hdl`，走 `WordFilter.filter_tokens`。
  - 覆盖：即使命中词频表，低质量短词仍会被过滤。

- `test_drop_all_single_letter_tokens_even_if_in_wordlist`
  - 实现：输入 `a i x hello`，且将单字母放入 `word_ranks`。
  - 覆盖：单字母词一刀切过滤规则（词频表命中也过滤）。

### WordNet 门控行为

- `test_wordnet_drops_writeif`
  - 实现：`use_wordnet=True` 下检查 `writeif`。
  - 覆盖：WordNet 门控可压制拼接噪声词。

- `test_wordnet_keeps_obscure`
  - 实现：`use_wordnet=True` 下检查 `obscure`。
  - 覆盖：正常英文词可通过门控。

- `test_wordnet_off_keeps_writeif`
  - 实现：`use_wordnet=False`。
  - 覆盖：`--no-wordnet` 关闭门控后的差异行为。

### TXT/PDF 集成回归

- `test_integration_txt_garbage_filtered`
  - 实现：读取 `test_data/input_garbage.txt` + `test_data/wordlist_garbage_test.txt`，调用 `run`。
  - 覆盖：TXT 流程下噪声词过滤有效（`cccccc/xxxyyy/writeif` 与单字母被过滤）。

- `test_integration_pdf_garbage_filtered`
  - 实现：测试内动态生成 PDF（含噪声词和正常词），调用 `run`。
  - 覆盖：PDF 流程下噪声词过滤与正常词保留。

- `test_no_wordnet_includes_writeif`
  - 实现：与 TXT 集成类似，但传 `no_wordnet=True`。
  - 覆盖：关闭 WordNet 后 `writeif` 会重新出现。

## 5. `tests/test_source_validity.py` 工具说明

该文件主要提供复用断言，不是独立业务用例：

- `lemmas_from_source_file`
  - 用与主流程一致的提取+分词方式生成源文本 lemmas。
- `assert_vocab_traceable_to_source`
  - 断言导出词表中的每个词都来自源文本词形，防止“凭空造词”。

## 6. 覆盖场景总结

当前测试覆盖了以下关键场景：

- 输入层：TXT/PDF 提取与 PDF 基础清洗
- 配置层：词频表加载、默认词频来源、词汇量参数优先级
- 处理层：词形还原、专有名词过滤、短词质量过滤、WordNet 门控、单字母过滤
- 分析层：生词频次统计与排序规则
- 输出层：TXT/CSV 导出格式、`--top` 限制
- 错误处理：输入文件缺失、词频文件缺失
- 回归保障：导出词可追溯源文本，避免历史“错误词形跳转”问题复发

## 7. 运行测试

在项目根目录执行：

```bash
PYTHONPATH=. pytest -q
```

若只想跑过滤专项：

```bash
PYTHONPATH=. pytest -q tests/test_word_quality.py
```
