#!/usr/bin/env python3
"""既存フォーマットのExcelヒアリングシート(.xlsx)をMarkdown形式に抽出するヘルパースクリプト。

外部ライブラリ不要（Python 3 標準ライブラリのみ）で動作するため、
pip install が制限された社内環境でもそのまま利用できます。

Usage:
    python3 scripts/extract_hearing_excel.py path/to/hearing.xlsx -o cases/<case>/input/extracted_hearing.md
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"


def col_ref_to_index(cell_ref: str) -> int:
    """Convert Excel cell reference like 'C12' to 0-based column index."""
    match = re.match(r"([A-Za-z]+)", cell_ref)
    if not match:
        return 0
    col_str = match.group(1).upper()
    idx = 0
    for ch in col_str:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def load_shared_strings(zf: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    strings: list[str] = []
    for si in root.findall(f"{{{NS_MAIN}}}si"):
        texts = [t.text or "" for t in si.iter(f"{{{NS_MAIN}}}t")]
        strings.append("".join(texts))
    return strings


def get_sheet_targets(zf: zipfile.ZipFile) -> list[tuple[str, str]]:
    """Return list of (sheet_name, zip_path) in workbook order."""
    wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
    rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))

    rel_map: dict[str, str] = {}
    for rel in rels_root.findall(f"{{{NS_PKG_REL}}}Relationship"):
        rel_id = rel.attrib.get("Id", "")
        target = rel.attrib.get("Target", "")
        if target.startswith("/"):
            target = target.lstrip("/")
        elif not target.startswith("xl/"):
            target = f"xl/{target}"
        rel_map[rel_id] = target

    sheets: list[tuple[str, str]] = []
    sheets_el = wb_root.find(f"{{{NS_MAIN}}}sheets")
    if sheets_el is None:
        return sheets

    for sheet in sheets_el.findall(f"{{{NS_MAIN}}}sheet"):
        name = sheet.attrib.get("name", "Sheet")
        rid = sheet.attrib.get(f"{{{NS_REL}}}id", "")
        target = rel_map.get(rid)
        if target and target in zf.namelist():
            sheets.append((name, target))
    return sheets


def parse_sheet_rows(
    zf: zipfile.ZipFile, sheet_path: str, shared_strings: list[str]
) -> list[list[str]]:
    root = ET.fromstring(zf.read(sheet_path))
    sheet_data = root.find(f"{{{NS_MAIN}}}sheetData")
    if sheet_data is None:
        return []

    raw_rows: list[dict[int, str]] = []
    max_col = 0

    for row_el in sheet_data.findall(f"{{{NS_MAIN}}}row"):
        row_cells: dict[int, str] = {}
        for cell in row_el.findall(f"{{{NS_MAIN}}}c"):
            ref = cell.attrib.get("r", "")
            col_idx = col_ref_to_index(ref) if ref else len(row_cells)
            cell_type = cell.attrib.get("t", "")

            val = ""
            if cell_type == "s":
                v_el = cell.find(f"{{{NS_MAIN}}}v")
                if v_el is not None and v_el.text is not None:
                    s_idx = int(v_el.text)
                    val = shared_strings[s_idx] if 0 <= s_idx < len(shared_strings) else ""
            elif cell_type == "inlineStr":
                is_el = cell.find(f"{{{NS_MAIN}}}is")
                if is_el is not None:
                    val = "".join(t.text or "" for t in is_el.iter(f"{{{NS_MAIN}}}t"))
            elif cell_type == "b":
                v_el = cell.find(f"{{{NS_MAIN}}}v")
                val = "TRUE" if (v_el is not None and v_el.text == "1") else "FALSE"
            else:
                v_el = cell.find(f"{{{NS_MAIN}}}v")
                if v_el is not None and v_el.text is not None:
                    val = v_el.text

            cleaned = val.replace("\r\n", "\n").replace("\r", "\n").strip()
            if cleaned:
                row_cells[col_idx] = cleaned
                if col_idx + 1 > max_col:
                    max_col = col_idx + 1

        if row_cells:
            raw_rows.append(row_cells)

    if not raw_rows or max_col == 0:
        return []

    matrix: list[list[str]] = []
    for row_cells in raw_rows:
        row_list = [row_cells.get(i, "") for i in range(max_col)]
        matrix.append(row_list)
    return matrix


def escape_md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", "<br>")


def render_markdown(xlsx_path: Path) -> str:
    lines: list[str] = [
        f"# 抽出済みヒアリングシート: {xlsx_path.name}",
        "",
        "> `scripts/extract_hearing_excel.py` により自動抽出されました。",
        "",
    ]
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings = load_shared_strings(zf)
        sheets = get_sheet_targets(zf)
        if not sheets:
            lines.append("（シートが見つかりませんでした）")
            return "\n".join(lines) + "\n"

        for sheet_name, sheet_path in sheets:
            lines.append(f"## シート: {sheet_name}")
            lines.append("")
            rows = parse_sheet_rows(zf, sheet_path, shared_strings)
            if not rows:
                lines.append("（データなし）")
                lines.append("")
                continue

            col_count = len(rows[0])
            header = [escape_md_cell(c) if c else f"Col{i+1}" for i, c in enumerate(rows[0])]
            lines.append("| " + " | ".join(header) + " |")
            lines.append("| " + " | ".join(["---"] * col_count) + " |")
            for row in rows[1:]:
                escaped = [escape_md_cell(c) for c in row]
                lines.append("| " + " | ".join(escaped) + " |")
            lines.append("")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Excelヒアリングシート(.xlsx)をMarkdown形式に抽出します（標準ライブラリのみ使用）。"
    )
    parser.add_argument("input_xlsx", type=Path, help="入力する .xlsx ファイルのパス")
    parser.add_argument("-o", "--output", type=Path, help="出力先 Markdown ファイル（省略時は標準出力）")
    args = parser.parse_args()

    if not args.input_xlsx.exists():
        print(f"Error: ファイルが見つかりません: {args.input_xlsx}", file=sys.stderr)
        return 1

    if args.input_xlsx.suffix.lower() != ".xlsx":
        print("Error: .xlsx 形式のファイルを指定してください。", file=sys.stderr)
        return 1

    md_content = render_markdown(args.input_xlsx)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(md_content, encoding="utf-8")
        print(f"Extracted to: {args.output}")
    else:
        sys.stdout.write(md_content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
