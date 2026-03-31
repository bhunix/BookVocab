# 架构总览

## 项目目标

项目定位为英文电子书生词提取 CLI 工具：读取 `txt/pdf`，按用户词汇量判定未知词，并导出可用于后续学习的词表与报告。架构目标是：

- 核心流程清晰，便于维护和测试
- 模块低耦合，支持逐步增强过滤与排序策略
- 后续可复用核心逻辑接入 GUI

## 程序设计思路

设计上采用“分层流水线 + 单向依赖”的方式：

- **入口层**：`main.run()` 负责编排，不承载复杂业务细节
- **能力层**：提取、清洗、分词、过滤、统计、导出各自独立
- **策略层**：词汇量映射、词频表加载、短词/噪声过滤等策略可迭代替换

主要取舍：

- 优先保证“导出词表可用性”，因此在过滤链中引入了结构规则和可选 WordNet 门控
- 保持扩展点明确（`extractors`、`exporters`），新增格式时不影响主流程
- 通过函数输入/输出串联模块，而不是跨模块共享复杂状态

## 模块划分

- `vocab_tool/main.py`
  - CLI 参数解析
  - 主流程编排（`run`）
  - 统一返回码与日志出口
- `vocab_tool/data_manager.py`
  - 词频表加载（TXT/CSV）
  - 等级映射加载（内置 + 用户覆盖）
  - 默认词频文件解析（`data/coca_freq.csv`）
- `vocab_tool/extractors/*`
  - 输入文本提取（TXT/PDF）
- `vocab_tool/cleaners/pdf_cleaner.py`
  - PDF 文本行级清洗（页码/空行等）
- `vocab_tool/processors/*`
  - 分词、词形还原、过滤、已知词判定
- `vocab_tool/analyzers/*`
  - 词频计数与排序
- `vocab_tool/exporters/*`
  - TXT/CSV 输出
- `vocab_tool/utils/*`
  - 日志与词汇量映射解析

## 主调用关系

```mermaid
flowchart LR
  inputFile[InputFile]
  parser[build_parser]
  runner[run]
  dataMgr[DataManager]
  extractor[_pick_extractor]
  pdfCleaner[clean_pdf_text]
  tokenizer[Tokenizer]
  filter[WordFilter]
  known[classify_words]
  freq[count_frequencies]
  rank[rank_unknown_words]
  exportTxt[TxtExporter]
  exportCsv[CsvExporter]

  inputFile --> runner
  parser --> runner
  runner --> dataMgr
  runner --> extractor
  extractor --> pdfCleaner
  runner --> tokenizer
  tokenizer --> filter
  filter --> known
  known --> freq
  freq --> rank
  rank --> exportTxt
  rank --> exportCsv
```

## 依赖方向

核心依赖保持单向，避免循环依赖：

`main -> data_manager/extractors/processors/analyzers/exporters/utils`

约束原则：

- `main` 只做编排，不下沉实现细节
- 子模块通过显式参数传递数据，不做隐式跨层调用
- 排序/过滤策略独立在 `analyzers` 与 `processors`，便于替换

## 数据与配置策略

- 词频表加载优先级：
  1. 显式参数 `--wordlist`
  2. 默认 `data/coca_freq.csv`
- 词汇量映射：
  - 内置 `cefr/exam` 映射
  - 可由 `~/.vocab_tool/level_mapping.json` 覆盖
- 测试数据：
  - 统一放在项目内 `test_data/`，避免依赖外部大文件

## 扩展建议

- 新增输入格式：在 `extractors/` 增加实现，并在 `_pick_extractor` 注册
- 新增导出格式：在 `exporters/` 增加导出器，并在 `main.run` 按参数调用
- 新增过滤策略：优先放在 `processors/word_quality.py` 与 `processors/filter.py`
- GUI 接入：复用 `run` 的核心流程，仅替换 CLI 参数输入层

## 新人快速阅读路径

建议新同学按以下顺序理解代码：

1. **先看文档**  
   - 本文件：整体架构和主流程图  
   - `docs/MODULES.md`：各模块职责与调用关系
2. **再看入口与数据配置**  
   - `vocab_tool/main.py`：`run()` 内部调用顺序  
   - `vocab_tool/data_manager.py`：词频表与等级映射加载策略
3. **然后看处理链核心**  
   - `vocab_tool/extractors/*.py` + `cleaners/pdf_cleaner.py`：文本提取与清洗  
   - `vocab_tool/processors/tokenizer.py` + `processors/filter.py` + `processors/word_quality.py`：分词、词形还原与过滤规则  
   - `vocab_tool/processors/known_words.py` + `analyzers/*.py`：已知/生词划分与排序
4. **最后看外围能力**  
   - `vocab_tool/exporters/*.py`：导出格式实现  
   - `vocab_tool/utils/*.py`：日志与词汇量映射等通用工具

按照以上路径，一般在 30 分钟内即可对整体设计与关键扩展点形成比较清晰的认识。

