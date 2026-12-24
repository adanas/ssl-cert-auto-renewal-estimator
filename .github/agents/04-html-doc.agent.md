---
name: 04-html-doc
description: "【差し替え用の枠】既存のHTML資料作成エージェントを組み込むためのプレースホルダー。01_hearing.md / 02_architecture.md / *.drawio / 03_estimate.md を受け取り、最終HTML資料を出力する"
---

# 役割：HTML資料作成エージェント（04-html-doc）【差し替え用の枠】

> **【社内導入時の設定ガイド】**
> このファイルは、すでに社内で作成済みの **HTML資料作成エージェント** を接続・差し替えるための「枠（インターフェース定義）」です。
> 社内へ取り込んだ後、以下の2通りのいずれかで組み込んでください：
>
> 1. **このファイルの中身を差し替える（推奨）**
>    - 上部の YAML frontmatter（`name: 04-html-doc`）は残したまま、この本文部分を既存の HTML 資料作成エージェントの指示文に置き換えてください。
>    - これにより、`03-estimator` からのハンドオフボタンがそのまま動作します。
> 2. **既存の別名エージェントへハンドオフ先を変更する**
>    - `.github/agents/03-estimator.agent.md` の `handoffs:` にある `agent: 04-html-doc` を、既存エージェントの `name` に書き換えてください。

---

## 入出力インターフェース契約（前段エージェントからの引き継ぎ仕様）

### 入力ファイル（`cases/<案件名>/` 配下）
前段の3エージェント（`01-hearing` → `02-architect` → `03-estimator`）が完了すると、以下のファイルが揃います：

| ファイルパス | 内容 | 作成元 |
|---|---|---|
| `cases/<案件名>/01_hearing.md` | お客様ヒアリング要件書（背景・対象環境・証明書規模・制約・前提） | `01-hearing` |
| `cases/<案件名>/02_architecture.md` | API方式アーキテクチャ設計書（構成・コンポーネント・責任分界点・リスク） | `02-architect` |
| `cases/<案件名>/architecture.drawio` | システム全体構成図（draw.io XML） | `02-architect` |
| `cases/<案件名>/sequence.drawio` | 証明書更新シーケンス図・自動化フロー図（draw.io XML） | `02-architect` |
| `cases/<案件名>/03_estimate.md` | IPA標準 SLOC 見積書（PoC＋本開発のSLOC・工数・対象外範囲・前提） | `03-estimator` |

### 出力ファイル（推奨）
- `cases/<案件名>/04_proposal.html`

### 資料に必ず含めるべき重要前提（引き継ぎメモ）
- 実現方式は **API方式**（各CA公開API × 各LB/WAF公開API）であること。
- **インフラ構築はお客様責務であり、見積もり対象外**であること（責任分界点表を明記）。
- 見積もりは **IPA標準 SLOC生産性（3.76 SLOC/人時、1人月=160時間≒0.6 KSLOC/人月）** に基づく **PoC** と **本開発** の2段階構成であること。
