# 程序使用文档

## 1. 这个程序做什么

这是一个英文电子书生词提取工具。你给它一个英文 `txt` 或 `pdf` 文件，它会：

- 提取文本并做基础清洗
- 按你的词汇量水平判断“已知词/生词”
- 按出现频率排序生词
- 导出可复习的词表文件和统计报告

适合在读英文书前先准备生词表，减少阅读中断。

## 2. 运行前准备（一步一步）

本节给出两条可选路径，请二选一：

- 路径 A（推荐新手）：系统 Python + `venv`
- 路径 B（推荐进阶）：`pyenv` + `pyenv virtualenv`

### 2.1 路径 A：系统 Python + venv（推荐新手）

#### 步骤 1：检查 Python 与 pip

```bash
python3 --version
python3 -m pip --version
```

要求：

- Python 版本 `3.8+`
- `pip` 可正常显示版本号

如果 `pip` 不可用，可尝试：

```bash
python3 -m ensurepip --upgrade
python3 -m pip install --upgrade pip
```

#### 步骤 2：进入项目目录

```bash
cd /path/to/BookWord
```

#### 步骤 3：创建虚拟环境

```bash
python3 -m venv .venv
```

#### 步骤 4：激活虚拟环境

Linux/macOS：

```bash
source .venv/bin/activate
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
```

激活成功后，命令行通常会出现 `(.venv)` 前缀。

#### 步骤 5：安装依赖

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

#### 步骤 6：验证程序可运行

```bash
python vocab_tool.py data/sample_input.txt --vocab 3000 --output ./out
```

如果成功，会在 `out/` 下生成 `sample_input_vocabulary.txt` 和 `sample_input_report.txt`。

### 2.2 路径 B：pyenv + pyenv virtualenv（进阶可选）

适合需要管理多个 Python 版本的用户。若你只想快速运行程序，走路径 A 即可。

#### 步骤 1：确认 pyenv 可用

```bash
pyenv --version
```

#### 步骤 2：安装并切换 Python 版本（示例 3.11.9）

```bash
pyenv install 3.11.9
pyenv local 3.11.9
```

#### 步骤 3：创建并激活虚拟环境

```bash
pyenv virtualenv 3.11.9 bookword-3.11
pyenv local bookword-3.11
```

#### 步骤 4：安装依赖

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

#### 步骤 5：验证程序可运行

```bash
python vocab_tool.py data/sample_input.txt --vocab 3000 --output ./out
```

### 2.3 词频表准备

程序需要词频表（用于判断“这个词你是否已掌握”）：

- 默认使用：`data/coca_freq.csv`
- 也可以通过 `--wordlist` 指定你自己的词频文件（`txt/csv`）

### 2.4 退出虚拟环境

运行完成后可退出：

```bash
deactivate
```

## 3. 基本命令格式

```bash
python vocab_tool.py <input_file> [可选参数]
```

示例（最小可用）：

```bash
python vocab_tool.py data/sample_input.txt --vocab 3000 --output ./out
```

## 4. 参数说明（作用/有效值/默认值）

### 4.1 必填参数

- `input`
  - 作用：输入文件路径（英文 `txt` 或 `pdf`）
  - 有效值：存在的文件路径
  - 默认值：无（必填）

### 4.2 可选参数

- `--format`
  - 作用：手动指定输入格式
  - 有效值：`txt` / `pdf`
  - 默认值：自动根据文件后缀识别

- `--wordlist`
  - 作用：指定词频表文件路径
  - 有效值：存在的 `txt` 或 `csv` 文件路径
  - 默认值：`data/coca_freq.csv`

- `--vocab`
  - 作用：直接指定词汇量数值
  - 有效值：整数（程序会自动夹断到 `0~30000`）
  - 默认值：未提供时由 `--level` 或 `--cefr` 决定；都未提供则为 `3000`

- `--level`
  - 作用：按考试等级设定词汇量
  - 有效值：`cet4` / `cet6` / `toefl` / `ielts` / `gre`
  - 默认值：无

- `--cefr`
  - 作用：按 CEFR 等级设定词汇量
  - 有效值：`a1` / `a2` / `b1` / `b2` / `c1` / `c2`
  - 默认值：无

- `--top`
  - 作用：限制导出生词数量（只保留前 N 个）
  - 有效值：整数
  - 默认值：`0`（表示不限制，导出全部）

- `--output`
  - 作用：输出目录
  - 有效值：目录路径（不存在会自动创建）
  - 默认值：当前目录 `.` 

- `--csv`
  - 作用：额外导出 CSV 格式词表
  - 有效值：开关参数（写上即启用）
  - 默认值：关闭

- `--verbose`
  - 作用：输出更详细的日志
  - 有效值：开关参数（写上即启用）
  - 默认值：关闭

- `--no-wordnet`
  - 作用：关闭 WordNet 词典门控（仅保留结构过滤规则）
  - 有效值：开关参数（写上即启用）
  - 默认值：关闭（即默认启用 WordNet 门控）

## 5. 词汇量参数优先级

当你同时提供多个词汇量参数时，程序按以下优先级生效：

1. `--vocab`（最高）
2. `--level`
3. `--cefr`

如果你三个都给了，最终只会使用 `--vocab`。

## 6. 常用命令示例

### 6.1 按具体词汇量提取

```bash
python vocab_tool.py book.pdf --vocab 5000 --output ./out
```

### 6.2 按 CEFR 等级提取

```bash
python vocab_tool.py book.txt --cefr b2 --output ./out
```

### 6.3 按考试等级提取，并限制导出数量

```bash
python vocab_tool.py book.pdf --level cet6 --top 200 --output ./out
```

### 6.4 使用自定义词频表并导出 CSV

```bash
python vocab_tool.py book.txt --wordlist ./my_freq.csv --vocab 6000 --csv --output ./out
```

### 6.5 关闭 WordNet 门控（用于对比结果）

```bash
python vocab_tool.py book.pdf --vocab 5000 --no-wordnet --output ./out
```

## 7. 输出文件说明

假设输入文件是 `book.pdf`，输出目录为 `./out`，则会得到：

- `out/book_vocabulary.txt`
  - 每行一个生词（按规则排序）
- `out/book_report.txt`
  - 统计报告（词汇量来源、总词数、生词数、覆盖率等）
- `out/book_vocabulary.csv`（仅在 `--csv` 时生成）
  - CSV 单列词表（列名为 `word`）

### 7.1 `book_report.txt` 字段解释

`book_report.txt` 采用 `key=value` 形式，常见字段如下：

- `input`
  - 输入文件路径。
- `wordlist_source`
  - 本次使用的词频表来源路径（默认或 `--wordlist` 指定）。
- `vocab_size`
  - 最终生效的“词汇量阈值”，来自你提供的 `--vocab/--level/--cefr`（或默认值）。
- `vocab_source`
  - 词汇量来源：如 `vocab`、`level:cet6`、`cefr:b2`、`default:3000`。
- `total_tokens`
  - 文本经过提取、分词、词形还原、过滤后，来自当前输入文件处理后的真实词次总数（包含重复）。
- `unknown_unique`
  - 导出生词去重数量（受 `--top` 影响）。
- `unknown_total_occurrences`
  - 导出生词总出现次数（受 `--top` 影响）。
- `unknown_coverage_percent`
  - 导出生词出现次数占 `total_tokens` 的比例（百分比）。
- `output_words`
  - 导出 TXT 词表路径。
- `output_csv`
  - 导出 CSV 路径（仅 `--csv` 时出现）。

## 8. 常见问题

- **Q: 提示 `Input file does not exist`**
  - A: 输入路径不正确，请检查文件路径和工作目录。

- **Q: 提示 `No extractable text found in input file`**
  - A: 常见于扫描版 PDF 或无法提取文本的文件；建议先确认 PDF 可复制文本。

- **Q: 导出的词看起来不太合理（有噪声）**
  - A: 可尝试：
    - 使用更干净的词频表；
    - 保持默认 WordNet 门控（不要加 `--no-wordnet`）；
    - 调整 `--vocab` 或 `--top` 做结果对比。

- **Q: 为什么某些参数同时设置后效果与预期不同**
  - A: 请确认优先级：`--vocab > --level > --cefr`。

## 9. 调试建议（结果不符合预期时）

当你觉得导出结果“太多/太少/不合理”时，可以按下面顺序排查：

1. **先开详细日志**

```bash
python vocab_tool.py book.pdf --vocab 5000 --output ./out --verbose
```

重点看日志中的：

- 词频表来源（`wordlist_source`）
- 最终词汇量来源与数值（`vocab_source`、`vocab_size`）

2. **调整 `--vocab` 做对比**

- 增大 `--vocab`：通常生词更少
- 减小 `--vocab`：通常生词更多

建议用同一输入文件连续跑两次，比较 `*_report.txt` 中 `unknown_*` 字段变化。

3. **对比是否启用 WordNet 门控**

```bash
# 默认：启用 WordNet 门控
python vocab_tool.py book.pdf --vocab 5000 --output ./out_default

# 对比：关闭 WordNet 门控
python vocab_tool.py book.pdf --vocab 5000 --no-wordnet --output ./out_no_wordnet
```

如果关闭后噪声词明显增多，说明本次差异主要来自 WordNet 过滤。

4. **用报告字段定位问题**

优先观察：

- `wordlist_source`：是否使用了你期望的词频表
- `vocab_size` / `vocab_source`：是否按你设定参数生效
- `total_tokens`：本次参与判定的总词次是否异常
- `unknown_unique` / `unknown_total_occurrences`：生词规模是否异常

5. **最后再检查输入文件质量**

- PDF 若是扫描件或文本层异常，会影响提取质量
- 可先拿 `data/sample_input.txt` 或其它纯文本做对照，确认程序链路是否正常

## 10. 推荐新手流程

1. 先用默认词频表跑一遍：

```bash
python vocab_tool.py data/sample_input.txt --vocab 3000 --output ./out
```

2. 打开 `*_report.txt` 看统计，再根据结果调整：
   - 增大/减小 `--vocab`
   - 用 `--top` 控制导出数量

3. 结果稳定后，再切换到你的真实电子书文件。
