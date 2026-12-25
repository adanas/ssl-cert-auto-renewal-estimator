#!/usr/bin/env python3
"""draw.io (.drawio) ファイルのXML妥当性、PowerPoint 16:9 比率、およびアイコン・文字・矢印の重なりを自動検証するスクリプト。

外部ライブラリ不要（Python 3 標準ライブラリのみ）で動作します。
02-architect エージェントが architecture.drawio / sequence.drawio 生成後に実行し、
16:9 比率違反・キャンバスはみ出し・レイアウト崩れや重なりを機械的に検出して修正するために使用します。

Usage:
    python3 scripts/validate_drawio.py cases/<case>/architecture.drawio cases/<case>/sequence.drawio
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

TARGET_RATIO_16_9 = 16.0 / 9.0
RATIO_TOLERANCE = 0.05


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float

    @property
    def x2(self) -> float:
        return self.x + self.w

    @property
    def y2(self) -> float:
        return self.y + self.h

    def intersects(self, other: Rect, margin: float = 0.0) -> bool:
        return not (
            self.x2 + margin <= other.x
            or other.x2 + margin <= self.x
            or self.y2 + margin <= other.y
            or other.y2 + margin <= self.y
        )


def parse_style(style_str: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for part in style_str.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            result[k.strip()] = v.strip()
        else:
            result[part] = "1"
    return result


def is_icon_style(style: dict[str, str], style_raw: str) -> bool:
    shape = style.get("shape", "")
    return (
        "image" in style
        or (shape.startswith("mxgraph.aws4.") and not shape.startswith("mxgraph.aws4.group"))
        or shape.startswith("mxgraph.networks.")
        or shape.startswith("mxgraph.cisco")
        or "img/lib/azure2/" in style_raw
    )


def is_container(style: dict[str, str]) -> bool:
    shape = style.get("shape", "")
    return style.get("container") == "1" or shape.startswith("mxgraph.aws4.group")


def estimate_label_box(rect: Rect, label: str, style: dict[str, str], is_icon: bool) -> Rect:
    """アイコン下ラベルを含めた実際の占有矩形（ヒットボックス）を推定する。"""
    if not is_icon or not label.strip():
        return rect

    clean = re.sub(r"<br\s*/?>", "\n", label, flags=re.IGNORECASE)
    clean = re.sub(r"<[^>]+>", "", clean)
    lines = [ln.strip() for ln in clean.split("\n") if ln.strip()]
    if not lines:
        return rect

    max_line_px = 0.0
    for ln in lines:
        px = sum(12.0 if ord(ch) > 127 else 7.0 for ch in ln)
        max_line_px = max(max_line_px, px)

    label_w = max(rect.w, min(max_line_px + 12.0, 220.0))
    label_h = len(lines) * 18.0 + 10.0

    cx = rect.x + rect.w / 2.0
    if style.get("verticalLabelPosition") == "bottom":
        return Rect(
            x=min(rect.x, cx - label_w / 2.0),
            y=rect.y,
            w=max(rect.w, label_w),
            h=rect.h + label_h,
        )
    return rect


def validate_diagram(diagram_el: ET.Element, page_label: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    model = diagram_el.find("mxGraphModel")
    if model is None:
        return [f"[{page_label}] mxGraphModel が見つかりません（非圧縮XMLで出力してください）。"], warnings

    # 16:9 キャンバスサイズチェック
    page_w = float(model.attrib.get("pageWidth", "0") or 0)
    page_h = float(model.attrib.get("pageHeight", "0") or 0)
    if page_w <= 0 or page_h <= 0:
        errors.append(
            f"[{page_label}] pageWidth / pageHeight が未設定です。PowerPoint 16:9（例: 1600x900 または 1920x1080）を指定してください。"
        )
    else:
        ratio = page_w / page_h
        if abs(ratio - TARGET_RATIO_16_9) > RATIO_TOLERANCE:
            errors.append(
                f"[{page_label}] キャンバス比率が 16:9 ({TARGET_RATIO_16_9:.2f}) ではありません: {page_w:.0f}x{page_h:.0f} (比率 {ratio:.2f})。1600x900 または 1920x1080 に調整してください。"
            )

    cells = model.findall(".//mxCell")
    seen_ids: set[str] = set()
    cell_info: dict[str, tuple[str, Rect | None, dict[str, str], str, str, bool, bool]] = {}

    for cell in cells:
        cid = cell.attrib.get("id", "")
        if not cid:
            errors.append(f"[{page_label}] id 属性が空の mxCell があります。")
            continue
        if cid in seen_ids:
            errors.append(f"[{page_label}] 重複した mxCell id があります: {cid}")
        seen_ids.add(cid)

        parent = cell.attrib.get("parent", "")
        style_raw = cell.attrib.get("style", "")
        style = parse_style(style_raw)
        value = cell.attrib.get("value", "")
        is_vertex = cell.attrib.get("vertex") == "1"
        is_edge = cell.attrib.get("edge") == "1"

        geom = cell.find("mxGeometry")
        rect: Rect | None = None
        if is_vertex and geom is not None:
            try:
                x = float(geom.attrib.get("x", "0"))
                y = float(geom.attrib.get("y", "0"))
                w = float(geom.attrib.get("width", "0"))
                h = float(geom.attrib.get("height", "0"))
                rect = Rect(x, y, w, h)
            except ValueError:
                errors.append(f"[{page_label}] セル {cid} の座標が数値ではありません。")

        # 禁止アイコン形式チェック
        if "mxgraph.azure." in style_raw or "mxgraph.aws3." in style_raw:
            errors.append(
                f"[{page_label}] セル {cid} ({value[:20]}) に非推奨アイコン形式（mxgraph.azure.* / aws3）が使用されています。AWS4 または img/lib/azure2/**/*.svg を使用してください。"
            )

        # 極小フォントサイズチェック（PowerPoint視認性）
        font_size_str = style.get("fontSize")
        if font_size_str and value.strip():
            try:
                if float(font_size_str) < 10:
                    warnings.append(
                        f"[{page_label}] セル {cid} ({value[:20]}) の fontSize={font_size_str} が小さすぎます（スライド視認性のため 11px 以上推奨）。"
                    )
            except ValueError:
                pass

        # アイコンのラベル位置チェック
        if is_vertex and is_icon_style(style, style_raw) and value.strip():
            if style.get("verticalLabelPosition") != "bottom" or style.get("verticalAlign") != "top":
                warnings.append(
                    f"[{page_label}] アイコン {cid} ({value[:20]}) に verticalLabelPosition=bottom;verticalAlign=top; がありません（アイコンと文字が重なる恐れ）。"
                )

        # ラベル付きエッジの白背景チェック
        if is_edge and value.strip():
            if "labelBackgroundColor" not in style:
                warnings.append(
                    f"[{page_label}] 矢印 {cid} ({value[:20]}) に labelBackgroundColor=#FFFFFF がありません（線と文字が重なる恐れ）。"
                )

        cell_info[cid] = (parent, rect, style, style_raw, value, is_vertex, is_edge)

    abs_rects: dict[str, Rect] = {}

    def get_abs_rect(cid: str) -> Rect | None:
        if cid in abs_rects:
            return abs_rects[cid]
        info = cell_info.get(cid)
        if not info or info[1] is None:
            return None
        parent_id, local_rect, *_ = info
        if parent_id in ("", "0", "1") or parent_id not in cell_info:
            abs_rects[cid] = local_rect
            return local_rect
        parent_abs = get_abs_rect(parent_id)
        if parent_abs is None:
            abs_rects[cid] = local_rect
            return local_rect
        res = Rect(
            x=parent_abs.x + local_rect.x,
            y=parent_abs.y + local_rect.y,
            w=local_rect.w,
            h=local_rect.h,
        )
        abs_rects[cid] = res
        return res

    leaf_boxes: list[tuple[str, str, Rect]] = []

    for cid, (parent_id, local_rect, style, style_raw, value, is_vertex, _) in cell_info.items():
        if not is_vertex or local_rect is None:
            continue
        if local_rect.w <= 4 or local_rect.h <= 4:
            continue

        abs_r = get_abs_rect(cid)
        if abs_r is None:
            continue

        node_is_container = is_container(style)
        node_is_icon = is_icon_style(style, style_raw)
        hitbox = estimate_label_box(abs_r, value, style, node_is_icon)

        # 16:9 キャンバス外はみ出しチェック
        if page_w > 0 and page_h > 0:
            if hitbox.x < 0 or hitbox.y < 0 or hitbox.x2 > page_w or hitbox.y2 > page_h:
                errors.append(
                    f"[{page_label}] セル {cid} ({value[:20]}) が 16:9 キャンバス ({page_w:.0f}x{page_h:.0f}) の外にはみ出しています（x:{hitbox.x:.0f}..{hitbox.x2:.0f}, y:{hitbox.y:.0f}..{hitbox.y2:.0f}）。"
                )

        # 親がコンテナの場合のパディング・はみ出しチェック
        if parent_id in cell_info:
            p_info = cell_info[parent_id]
            if p_info[5] and p_info[1] is not None and is_container(p_info[2]):
                p_rect = p_info[1]
                local_hitbox = estimate_label_box(local_rect, value, style, node_is_icon)
                if local_rect.y < 40:
                    warnings.append(
                        f"[{page_label}] セル {cid} ({value[:20]}) の親コンテナ内 y={local_rect.y:.0f} が小さすぎます（推奨 >= 55px。コンテナタイトルと重なる恐れ）。"
                    )
                if local_hitbox.x < 10 or local_hitbox.x2 > p_rect.w - 10:
                    warnings.append(
                        f"[{page_label}] セル {cid} ({value[:20]}) またはそのラベルが親コンテナ {parent_id} の左右枠からはみ出しています。"
                    )
                if local_hitbox.y2 > p_rect.h - 10:
                    warnings.append(
                        f"[{page_label}] セル {cid} ({value[:20]}) またはその下ラベルが親コンテナ {parent_id} の下枠からはみ出しています（y2={local_hitbox.y2:.0f} > h={p_rect.h:.0f}）。"
                    )

        if not node_is_container:
            leaf_boxes.append((cid, value.replace("\n", " ")[:24], hitbox))

    # リーフノード同士の重なりチェック
    for i in range(len(leaf_boxes)):
        id_a, label_a, box_a = leaf_boxes[i]
        for j in range(i + 1, len(leaf_boxes)):
            id_b, label_b, box_b = leaf_boxes[j]
            if box_a.intersects(box_b, margin=4.0):
                errors.append(
                    f"[{page_label}] ノード／ラベルの重なり検出: {id_a}({label_a}) と {id_b}({label_b}) の占有領域が重複しています。"
                )

    # 同一ソースノード・同一ポートからの矢印重複チェック
    edge_ports: dict[tuple[str, str, str], list[str]] = {}
    for cell in cells:
        if cell.attrib.get("edge") != "1":
            continue
        cid = cell.attrib.get("id", "")
        src = cell.attrib.get("source", "")
        if not src:
            continue
        style = parse_style(cell.attrib.get("style", ""))
        ex = style.get("exitX", "auto")
        ey = style.get("exitY", "auto")
        key = (src, ex, ey)
        edge_ports.setdefault(key, []).append(cid)

    for (src, ex, ey), eids in edge_ports.items():
        if len(eids) >= 2:
            warnings.append(
                f"[{page_label}] ノード {src} の同一出口ポート (exitX={ex}, exitY={ey}) から複数の矢印 {eids} が出ています。exitX/exitY を 0.25 以上ずらしてください。"
            )

    return errors, warnings


def validate_file(path: Path) -> tuple[list[str], list[str]]:
    if not path.exists():
        return [f"ファイルが存在しません: {path}"], []

    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except ET.ParseError as exc:
        return [f"XML構文エラー: {exc}"], []

    diagrams = root.findall("diagram")
    if not diagrams:
        return ["<diagram> 要素が見つかりません。"], []

    all_errors: list[str] = []
    all_warnings: list[str] = []
    for idx, diag in enumerate(diagrams, start=1):
        name = diag.attrib.get("name", f"Page-{idx}")
        errs, warns = validate_diagram(diag, name)
        all_errors.extend(errs)
        all_warnings.extend(warns)
    return all_errors, all_warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="draw.io (.drawio) ファイルのXML妥当性・16:9比率・要素/文字/矢印の重なりを検証します。"
    )
    parser.add_argument("files", nargs="+", type=Path, help="検証対象の .drawio ファイル")
    args = parser.parse_args()

    has_error = False
    for path in args.files:
        errors, warnings = validate_file(path)
        print(f"=== {path} ===")
        if not errors and not warnings:
            print("  OK: 16:9 比率・キャンバス収まり・重なりチェックに問題ありません。")
            continue
        for err in errors:
            has_error = True
            print(f"  [ERROR] {err}")
        for warn in warnings:
            print(f"  [WARN]  {warn}")

    return 1 if has_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
