#!/usr/bin/env python3
"""从 data/COCA60000.xlsx 生成程序可用的 data/coca_freq.csv。

规则：
- 使用表头行后的 RANK #（第 1 列）与 WORD（第 3 列）。
- 词条 strip 后转小写；仅保留纯字母词（与已知词判定一致）。
- 去重：同一小写词保留首次出现（按原表顺序）。
- 重新编号 rank 为 1..N，与导出顺序一致。

表头使用 lemma,rank，避免首列为 word 时被加载器误判为表头行。
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_XLSX = ROOT / "data" / "COCA60000.xlsx"
DEFAULT_OUT = ROOT / "data" / "coca_freq.csv"


def main() -> int:
    try:
        import openpyxl
    except ImportError:
        print("需要安装 openpyxl：pip install openpyxl", file=sys.stderr)
        return 1

    xlsx = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_XLSX
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT

    if not xlsx.exists():
        print(f"找不到文件: {xlsx}", file=sys.stderr)
        return 2

    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    ws = wb.active
    seen: set[str] = set()
    rows_out: list[tuple[str, int]] = []
    out_rank = 1

    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0:
            continue
        if not row or len(row) < 3:
            continue
        word_cell = row[2]
        w = str(word_cell).strip().lower() if word_cell is not None else ""
        if not w.isalpha():
            continue
        if w in seen:
            continue
        seen.add(w)
        rows_out.append((w, out_rank))
        out_rank += 1

    wb.close()

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["lemma", "rank"])
        for lemma, r in rows_out:
            writer.writerow([lemma, r])

    print(f"已写入 {len(rows_out)} 条 -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
