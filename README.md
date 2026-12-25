# SSL/TLS 証明書自動更新システム（API方式）見積もりエージェント

GitHub Copilot Custom Agents（`.github/agents/*.agent.md`）を用いて、お客様から受領したヒアリングシート（Excel）をもとに、**ヒアリング整理 → アーキテクト検討＆draw.io作図 → IPA標準SLOC見積もり（PoC＋本開発） → HTML提案資料作成**までを段階的に進めるためのエージェント一式です。

---

## 本エージェントの3大前提

1. **実現方式は「API方式」**
   - 各認証局（CA）が公開している API（DigiCert / GlobalSign / Sectigo / ACME 等）と、各ロードバランサ（LB）・WAF・クラウドサービス（AWS / Azure / F5 BIG-IP / FortiWeb / Cloudflare / Imperva 等）が公開している API を組み合わせて自動更新を実現します。
2. **インフラ構築はお客様責務（見積もり対象外）**
   - AWS/Azure 基盤、実行環境、VPC/VNet、プロキシ、FW穴あけ、IAM/RBAC 権限払い出し、LB/WAF 本体構築、CA 契約・APIキー発行はすべて**お客様責務**とし、見積もり対象外として責任分界点表に明記します。
3. **見積もり基準は IPA 標準 SLOC 生産性（金額算出：1人月 = 180万円・税抜）**
   - 基準生産性：**3.76 SLOC / 人時**（IPA『ソフトウェア開発データ白書』新規開発・設計〜テスト中央値）
   - 人月換算：**1人月 = 160人時**（約 **0.60 KSLOC / 人月**）、**1人日 = 8人時**
   - 自動化ロジック・バッチ・API連携プログラムを対象に、**PoC**（代表CA × 代表LB/WAF の最小検証）と **本開発**（全対象＋非機能要件）に分けて積算します。
   - **お客様向け HTML 資料の表示制限**：見積情報は **「人月」と「金額」のみ** を表示し、**1人月あたりの単価（180万円）や SLOC 等の社内積算根拠は資料に記載しません**。

---

## リポジトリ構成

```text
ssl-cert-auto-renewal-estimator/
├── README.md
├── .gitignore                          # 顧客案件データ(cases/*)の誤コミット防止設定
├── .github/
│   ├── copilot-instructions.md         # 全体共通ルール・3大前提・フォルダ規約
│   └── agents/
│       ├── 01-hearing.agent.md         # [Step 1] Excel/メモ読込・対話で不足補完
│       ├── 02-architect.agent.md       # [Step 2] API方式設計・draw.io図(構成/シーケンス)作成
│       ├── 03-estimator.agent.md       # [Step 3] IPA標準 SLOC見積もり(PoC＋本開発)
│       └── 04-html-doc.agent.md        # [Step 4] 既存HTMLエージェント差し替え用の枠
├── knowledge/
│   ├── hearing-checklist.md            # ヒアリング必須チェックリスト
│   ├── architecture-patterns.md        # AWS/Azure/LB/WAF/CA API連携パターン＆責任分界点表
│   ├── estimation-model-ipa-sloc.md    # IPA SLOC基準・モジュール別標準SLOC・係数テーブル
│   └── drawio-guidelines.md            # 公式AWS4/Azure2アイコン＆重なり防止ルール
├── scripts/
│   ├── extract_hearing_excel.py        # 既存Excelヒアリングシート(.xlsx)抽出スクリプト(標準ライブラリのみ)
│   └── validate_drawio.py              # draw.io XML妥当性＆アイコン・文字・矢印の重なり自動検証スクリプト
└── cases/
    └── _template/                      # 各フェーズの出力フォーマット見本
        ├── 01_hearing.md
        ├── 02_architecture.md
        └── 03_estimate.md
```

---

## 社内環境への取り込み手順

1. 本リポジトリを `git clone` または GitHub の **Code → Download ZIP** で社内PCへダウンロードし、VS Code でフォルダを開きます。
2. すでに社内で作成済みの **HTML資料作成エージェント** を組み込みます（以下のいずれか）：
   - **方法A（推奨）**：`.github/agents/04-html-doc.agent.md` の YAML frontmatter（`name: 04-html-doc`）を残したまま、本文を既存HTMLエージェントの指示文に差し替える。
   - **方法B**：既存HTMLエージェントを `.github/agents/` に配置し、`.github/agents/03-estimator.agent.md` の `handoffs:` 内にある `agent: 04-html-doc` を既存エージェント名に変更する。
3. （任意）VS Code 拡張機能 **Draw.io Integration**（`hediet.vscode-drawio`）を入れておくと、生成された `.drawio` ファイルを VS Code 上でそのままプレビュー・編集できます。

---

## 使い方（案件ごとの標準フロー）

### 準備：案件フォルダにExcelヒアリングシートを配置
```text
cases/<案件名>/input/hearing.xlsx
```
※ `.gitignore` により `cases/_template/` 以外の `cases/*` は Git 追跡対象外に設定されているため、お客様データを置いても誤コミットを防げます。

### Step 1：ヒアリング整理（`01-hearing`）
1. VS Code の GitHub Copilot Chat を開き、エージェント選択欄から **`01-hearing`** を選択。
2. 例：`cases/acme-corp/input/hearing.xlsx を読み込んでヒアリング内容を整理してください。` と送信。
3. エージェントが `scripts/extract_hearing_excel.py` で Excel を読み込み、不足・曖昧な項目を質問してきます。対話で回答すると `cases/<案件名>/01_hearing.md` が生成されます。

### Step 2：アーキテクト検討・draw.io作図（`02-architect`）
1. `01-hearing` 完了後に表示されるハンドオフボタン **「アーキテクト検討・draw.io作図へ進む」** をクリック（またはエージェントを **`02-architect`** に切替）。
2. 以下3ファイルが生成されます：
   - `cases/<案件名>/02_architecture.md`（API方式設計書・モジュール一覧・責任分界点表）
   - `cases/<案件名>/architecture.drawio`（システム全体構成図）
   - `cases/<案件名>/sequence.drawio`（証明書更新シーケンス図・自動化フロー図）

### Step 3：IPA標準 SLOC見積もり（`03-estimator`）
1. ハンドオフボタン **「IPA標準 SLOC見積もり（PoC＋本開発）へ進む」** をクリック（または **`03-estimator`** に切替）。
2. `cases/<案件名>/03_estimate.md`（PoC＋本開発のモジュール別SLOC積算・人時/人日/人月・レンジ・対象外明記）が生成されます。

### Step 4：HTML提案資料作成（`04-html-doc`）
1. ハンドオフボタン **「HTML提案資料の作成へ進む」** をクリックし、差し替えた既存HTMLエージェントで `cases/<案件名>/04_proposal.html` を生成します。
