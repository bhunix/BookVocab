# 模块说明与调用关系

## 说明范围

本文档描述 `vocab_tool/` 下模块划分、核心类/函数职责、输入输出以及关键调用关系，作为维护与扩展时的快速索引。

## 顶层调用链

```mermaid
flowchart LR
  cli[CLI args]
  run[main.run]
  dm[DataManager]
  ext[_pick_extractor]
  tok[Tokenizer]
  filt[WordFilter]
  cls[classify_words]
  cnt[count_frequencies]
  rnk[rank_unknown_words]
  out[TxtExporter/CsvExporter]

  cli --> run
  run --> dm
  run --> ext
  run --> tok
  tok --> filt
  filt --> cls
  cls --> cnt
  cnt --> rnk
  rnk --> out
```

## `vocab_tool/main.py`

- `build_parser()`
  - 作用：定义 CLI 参数（输入文件、词表路径、词汇量参数、导出开关等）。
  - 输出：`argparse.ArgumentParser`。
- `_pick_extractor(input_path, forced_format)`
  - 作用：根据扩展名或 `--format` 选择 `TxtExtractor`/`PdfExtractor`。
  - 输出：提取器实例。
- `run(args)`
  - 作用：主编排函数，串联整个业务流程。
  - 关键输入：`args.input/wordlist/vocab/level/cefr/top/output/csv/no_wordnet`。
  - 关键输出：返回码（`0` 成功，`2` 输入不存在，`3` 无可提取文本，`1` 兜底异常）。
- `main()`
  - 作用：CLI 入口；解析参数并调用 `run`。

## `vocab_tool/data_manager.py`

- `DataManager`
  - 作用：集中管理词频数据和等级映射配置。
- `load_level_mapping()`
  - 输入：无（内部读取默认映射与用户覆盖文件）。
  - 输出：`{"cefr": {...}, "exam": {...}}`。
- `load_word_ranks(explicit_path)`
  - 输入：可选词频文件路径。
  - 输出：`(word_ranks, source_path)`，其中 `word_ranks` 为 `word -> rank`。
- `_resolve_wordlist_path(explicit_path)`
  - 作用：解析词频文件来源；未显式传入时默认 `data/coca_freq.csv`。
- `_load_txt_wordlist/_load_csv_wordlist`
  - 作用：读取 TXT/CSV 并构建词频排名字典。

## `vocab_tool/extractors/`

- `base.py`
  - `BaseExtractor.extract(file_path)`：抽象接口，约束文本提取器行为。
- `txt_extractor.py`
  - `TxtExtractor.extract(file_path)`：UTF-8 读取纯文本。
- `pdf_extractor.py`
  - `PdfExtractor.extract(file_path)`：
    - 用 PyMuPDF 提取每页文本；
    - 调用 `cleaners/pdf_cleaner.py` 的 `clean_pdf_text` 清洗后返回。

## `vocab_tool/cleaners/pdf_cleaner.py`

- `clean_pdf_text(text)`
  - 作用：按行清洗 PDF 提取文本，移除空行、纯数字行、`Page N` 样式行等噪声。
  - 输入：原始文本字符串。
  - 输出：清洗后文本字符串。

## `vocab_tool/processors/tokenizer.py`

- `TokenItem`
  - 字段：`original/lower/lemma`，记录原词、小写词、词形还原结果。
- `Tokenizer.tokenize_with_case(text)`
  - 作用：用正则提取字母词，并生成 `TokenItem` 列表。
- `Tokenizer._lemma(word)`
  - 作用：词形还原（含不规则词映射与候选基形回退），尽量避免错误跳词。

## `vocab_tool/processors/word_quality.py`

- `is_structural_garbage(lemma)`
  - 作用：结构噪声过滤（重复字符、低多样性、无元音长串等）。
- `should_drop_short_lemma(lemma, use_wordnet, logger)`
  - 作用：短词质量判定（长度 <= 3），配合白名单/黑名单与可选 WordNet 门控。
- `should_drop_unknown_lemma(lemma, use_wordnet, logger)`
  - 作用：针对不在词频表的词做额外质量判定（结构规则 + 可选 WordNet）。
- `passes_wordnet_gate(...)`
  - 作用：检查 WordNet 词条，必要时自动下载语料。

## `vocab_tool/processors/filter.py`

- `WordFilter`
  - 初始化参数：`word_ranks`、`logger`、`use_wordnet`。
- `filter_tokens(tokens)`
  - 作用：按规则过滤候选词：
    - 非字母词、单字母词、专有名词、含点缩写、停用词；
    - 短词质量过滤；
    - 不在词频表时执行未知词质量过滤。
  - 输出：保留的 `TokenItem` 列表。

## `vocab_tool/processors/known_words.py`

- `classify_words(words, word_ranks, vocab_size)`
  - 作用：基于 `rank <= vocab_size` 判定已知词，其余为生词。
  - 输出：`(known_set, unknown_list)`。

## `vocab_tool/analyzers/`

- `frequency.py`
  - `count_frequencies(words)`：统计生词出现次数（`Counter`）。
- `ranker.py`
  - `RankedWord(word, count, rank)`：排序结果结构。
  - `rank_unknown_words(counts, word_ranks)`：
    - 排序规则：`count` 降序 -> `rank` 升序 -> 单词字母序。

## `vocab_tool/exporters/`

- `base.py`
  - `BaseExporter.export(words, output_file)`：导出接口。
- `txt_exporter.py`
  - `TxtExporter.export(...)`：纯文本一行一词。
- `csv_exporter.py`
  - `CsvExporter.export(...)`：单列表头 `word` 的 CSV。

## `vocab_tool/utils/`

- `logger.py`
  - `get_logger(verbose)`：创建/复用统一日志器。
- `vocab_mapper.py`
  - `resolve_vocab_size(vocab, level, cefr, mapping)`：
    - 参数优先级：`vocab > level > cefr > default(3000)`；
    - 处理多参数冲突提示与数值夹断（`0~30000`）。

## 关键数据流（处理链）

```mermaid
flowchart LR
  text[ExtractedText]
  token[TokenItemList]
  filtered[FilteredTokenItemList]
  lemmas[LemmaList]
  unknown[UnknownWordList]
  counts[Counter]
  ranked[RankedWordList]
  outputs[txt/csv/report]

  text --> token
  token --> filtered
  filtered --> lemmas
  lemmas --> unknown
  unknown --> counts
  counts --> ranked
  ranked --> outputs
```

## 维护建议

- 新增输入类型：优先扩展 `extractors`，不要直接改 `run` 内部流程。
- 新增过滤逻辑：优先放入 `word_quality.py` 或 `WordFilter`，并补充 `tests/` 与 `test_data/`。
- 新增导出格式：实现 `BaseExporter` 并在 `main.py` 的导出阶段按参数接入。
- 变更调用关系后，同步更新本文件与 `docs/ARCHITECTURE.md`，保持文档与实现一致。
