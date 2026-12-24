# draw.io（.drawio）作図ガイドライン

`02-architect` エージェントが生成する `architecture.drawio` および `sequence.drawio` が、draw.io（diagrams.net / VS Code Draw.io Integration 拡張）でエラーなく開き、見やすく編集しやすい状態を保つためのルールです。

---

## 1. 必須XMLルール（破損防止）

1. **必ず非圧縮の素の `<mxfile>` XML で出力する**（Base64/deflate圧縮は使わない）。
2. XML特殊文字は属性値（`value="..."`）内で必ずエスケープする：
   - `&` → `&amp;`
   - `<` → `&lt;`
   - `>` → `&gt;`
   - `"` → `&quot;`
   - 改行 → `&#xa;`（または `html=1;` を指定した上で `&lt;br&gt;`）
3. すべての `mxCell` の `id` は一意（`0`, `1` はルートセル予約済み。実ノード・エッジは `2` 以降または `node_1`, `edge_1` 等）。
4. すべての図形（`vertex="1"`）に `<mxGeometry x="..." y="..." width="..." height="..." as="geometry"/>` を必須で付与する。
5. すべての矢印（`edge="1"`）に `source="..."` `target="..."` と `<mxGeometry relative="1" as="geometry"/>` を付与する。

---

## 2. 配色・視覚ルール（役割と責任分界を一目で分かるようにする）

| 領域・役割 | 塗りつぶし (`fillColor`) | 枠線 (`strokeColor`) | 枠線スタイル |
|---|---|---|---|
| **当社開発対象（API自動更新ロジック）** | `#dae8fc`（青系） | `#6c8ebf` | 実線 (`strokeWidth=2`) |
| **お客様責務境界（インフラ基盤・NW）** | `#f5f5f5`（薄灰） | `#666666` | **破線** (`dashed=1;dashPattern=8 4;`) |
| **AWS サービス群** | `#ffe6cc`（橙系） | `#d79b00` | 実線 |
| **Azure サービス群** | `#e1d5e7`（薄紫）または `#cce5ff` | `#0078d4` | 実線 |
| **アプライアンス / 3rd Party LB・WAF** | `#d5e8d4`（緑系） | `#82b366` | 実線 |
| **外部認証局（CA API / DNS）** | `#fff2cc`（黄系） | `#d6b656` | 実線 |
| **エラー・ロールバック・アラート経路** | `#f8cecc`（赤系） | `#b85450` | 破線矢印 |

---

## 3. `architecture.drawio`（システム全体構成図）のレイアウト規約

- キャンバス目安：`pageWidth="1400" pageHeight="900"`（横長レイアウト）
- 左から右への基本配置：
  1. **左側**：実行基盤・自動更新システム（お客様インフラ境界の破線コンテナ内に、当社開発のAPI自動更新ロジックを配置）
  2. **上側／中央上**：外部認証局（CA公開API）および DNS（DCV用・該当時）
  3. **右側**：対象配置先（AWS 領域、Azure 領域、アプライアンス/3rd Party LB・WAF 領域をそれぞれグループコンテナで整理）
  4. **下側**：監視・通知・監査ログ（Slack / Teams / CloudWatch / Azure Monitor 等）
- **凡例（Legend）** を必ず右下または左下に配置し、「青実線＝当社開発対象（見積もり対象）」「灰破線＝お客様責務（インフラ構築・見積もり対象外）」を明示する。
- ノード同士が重ならないよう、余白を最低 `40px` 以上確保し、テキストが枠からはみ出ない幅（日本語1文字 ≒ 14px 目安）を設定する。

---

## 4. `sequence.drawio`（証明書更新シーケンス図・自動化フロー図）のレイアウト規約

- キャンバス目安：`pageWidth="1400" pageHeight="1000"`
- 上部にアクター（スイムレーンヘッダ）を横一列に並べ、下にライフライン（縦の破線）を伸ばす：
  1. スケジューラ（EventBridge / Timer）
  2. 自動更新ロジック（当社開発・API方式）
  3. シークレット管理（Secrets Manager / Key Vault）
  4. 認証局（CA公開API）
  5. 対象LB / WAF（公開API）
  6. 監視・通知（Slack / Teams / メール）
- 各ステップは上から下へ `y` 座標を `60px`〜`80px` 間隔で配置し、矢印ラベルに番号（`1.`, `2.`, ...）と API種別・プロトコル（`HTTPS REST API` 等）を明記する。
- **正常系** と **異常系（リトライ・ロールバック・アラート通知）** を枠（`alt` / エラーハンドリング領域）で視覚的に分離する。

---

## 5. 最小ボイラープレート

```xml
<mxfile host="app.diagrams.net" modified="2026-01-01T00:00:00.000Z" agent="02-architect" version="24.0.0">
  <diagram id="diagram-1" name="Page-1">
    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1400" pageHeight="900" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <!-- ここにノード・エッジを配置 -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```
