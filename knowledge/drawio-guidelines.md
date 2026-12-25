# draw.io（.drawio）作図ガイドライン（公式アイコン必須・重なり防止ルール）

`02-architect` エージェントが生成する `architecture.drawio` および `sequence.drawio` が、draw.io（diagrams.net / VS Code Draw.io Integration 拡張）でエラーなく開き、**公式アイコンを用いた見やすく、文字・画像・矢印が一切重ならない構成図・シーケンス図**になるための厳守ルールです。

---

## 1. アイコン使用の必須ルール

1. **すべてのコンポーネントにアイコンを使用する**
   - サービス・機器・外部CA・通知先を「ただの四角形（プレーンな矩形）」で描かないこと。
   - **AWS サービス**は必ず draw.io 組み込みの **AWS4 公式アイコン（`mxgraph.aws4.*`）** を使用する（旧 `aws3` は使用禁止）。
   - **Azure サービス**は必ず draw.io 組み込みの **Azure2 公式SVGアイコン（`image=img/lib/azure2/**/*.svg`）** を使用する（`shape=mxgraph.azure.*` は VS Code 版 draw.io で青い四角に崩れるため使用禁止）。
   - **アプライアンス LB/WAF・外部CA・通知先等**も、draw.io 標準のネットワーク／汎用アイコンを使用する。
   - **`sequence.drawio`（シーケンス図）でも、各アクター（ライフライン上部）に該当サービスの公式アイコンを配置する**こと。
2. **ラベル位置の統一**
   - すべてのアイコンには必ず `verticalLabelPosition=bottom;verticalAlign=top;align=center;` を付与し、テキストがアイコン画像に重ならないようにする。
   - コンテナ（AWS Cloud / VPC / Azure Subscription / お客様責務境界 等）は `fillColor=none;` または極薄背景にし、ラベルを左上（`verticalAlign=top;align=left;`）に配置する。

---

## 2. PowerPoint 16:9 スライド対応＆重なり防止ルール【最重要】

生成した図は **PowerPoint の 16:9 ワイドスライドにそのまま貼り付ける想定** でサイズとバランスを設計し、文字・アイコン・矢印の重なりを完全に防ぐこと。

### 2-0. PowerPoint 16:9 キャンバスサイズ規約
- **標準キャンバスサイズ（推奨）**：`pageWidth="1600" pageHeight="900"`（16:9）
- **要素が多い場合の拡大サイズ**：必ず **16:9 の比率を維持** して拡大する（`pageWidth="1920" pageHeight="1080"`、最大目安 `2240 × 1260`）。縦長キャンバスや比率崩れは禁止。
- **スライド貼り付け時のセーフエリア**：キャンバス外周（上下左右）に最低 **`40px`** の余白を確保し、すべてのノード・ラベル・矢印が `pageWidth × pageHeight` の内側に完全に収まるように配置する（はみ出し禁止）。
- **スライド上での視認性（フォントサイズ下限）**：PowerPoint 上で縮小表示されても読めるよう、タイトル・コンテナ見出しは **`14px`〜`16px`**、アイコンラベルは **`12px`〜`13px`**、矢印ラベルは **`11px`〜`12px`** とし、**`10px` 未満の極小文字は禁止**。
- **1枚（16:9）に収まらない場合のページ分割**：ステップ数が多いシーケンス図や大規模構成図を無理に縦長へ引き伸ばすとスライド上で極小化して読めなくなるため、draw.io の **複数ページ（`<diagram>` タブ分割：例 `1. 正常系フロー` / `2. 異常系・ロールバック`）** に分割し、**各ページを 16:9（スライド1枚分）** に綺麗に収めること。

### 2-1. アイコン＋下ラベルの占有領域（ヒットボックス）ルール
- アイコン本体のサイズは `64×64`（Azure2 は `64×64` または `65×52`）だが、下部に表示される日本語ラベルは **幅 `160px` × 高さ `45px`** 程度を占有する。
- したがって、**1アイコンの占有領域を `幅 180px × 高さ 120px` として計算する**：
  - **横方向（X）の最小ピッチ**：隣り合うアイコンの中心間隔（または左端同士の差）は **`200px` 以上**（最低でも `180px` 以上）。
  - **縦方向（Y）の最小ピッチ**：上下に並ぶアイコンの上端同士の差は **`150px` 以上**（アイコン `64px` ＋ 下ラベル `45px` ＋ 余白 `41px`）。
- アイコンのラベルは **最大2行・1行あたり全角12文字以内**（`&#xa;` で改行）に収め、横に長くはみ出させない。

### 2-2. コンテナ（枠）の内側余白・コンテナ間余白ルール
- コンテナの上部にはタイトル文字列が表示されるため、子要素がタイトルや枠線に重ならないよう以下の余白を厳守する：
  - **上パディング（Top）**：`55px` 以上（子要素の相対 `y >= 55`）
  - **左右パディング（Left / Right）**：各 `45px` 以上（子要素の相対 `x >= 45`、かつ `x + width + 45 <= container_width`）
  - **下パディング（Bottom）**：`65px` 以上（最下段アイコンの下ラベルが枠線をはみ出さないよう、`y + height + 65 <= container_height`）
- **隣り合うコンテナ同士の間隔（配線レーン）**：最低 **`80px` 以上** 空け、ここを矢印の通過通路（コリドー）として使う。
- **凡例（Legend）**：他コンテナ・ノードと絶対に重ならない専用領域（最下部または右下、`y` を全コンテナ下端 `+ 40px` 以降かつ `pageHeight - 40` 以内）に配置する。

### 2-3. 矢印（エッジ）とラベルの重なり防止ルール
1. **直交ルーティング必須**：
   - すべての矢印に `edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;` を指定し、アイコンや枠を斜めに横切らせない。
2. **接続ポート（`exitX/exitY`, `entryX/entryY`）の分散**：
   - すべての矢印に `exitX`, `exitY`, `entryX`, `entryY` を明示指定する。
   - **同一ノードの同じ辺から2本以上の矢印が出る／入る場合**は、座標を必ず **`0.25` 以上** ずらす（例：2本なら `0.25` と `0.75`、3本なら `0.2`, `0.5`, `0.8`）。同じポートに2本重ねてはならない。
3. **ウェイポイント（`<Array as="points">`）による迂回**：
   - 別コンテナをまたぐ長い矢印や、他アイコンの近くを通る矢印は、必ず `<mxPoint>` を指定して **コンテナ間の配線レーン（余白 `80px` 帯）または図の上端・下端外側** を通す。アイコンや他ラベルの上を矢印が横切ってはならない。
4. **矢印ラベルの白背景＆位置ずらし**：
   - ラベル付き矢印には必ず `labelBackgroundColor=#FFFFFF;labelBorderColor=none;spacing=2;` を付与し、線と文字が重なっても視認性を保つ。
   - 矢印ラベルは短く簡潔に（番号＋短い単語、最大2行。例：`① 発行API&#xa;(HTTPS)`）。
   - 並走する矢印や近接する矢印同士は、`<mxGeometry x="..." y="..." relative="1" as="geometry"><mxPoint as="offset"/></mxGeometry>` でラベルの配置位置（`x` を `-0.4` 〜 `0.4`、`y` を `-14` や `+14`）を意図的にずらし、文字同士の衝突を防ぐ。

### 2-4. `sequence.drawio`（シーケンス図）専用の 16:9＆重なり防止ルール
- **キャンバスサイズ**：必ず **16:9**（標準 `1600 × 900`、ステップ数が多い場合は `1920 × 1080`）に収める。1ページに収まらない場合は **複数ページ（`<diagram>` タブ分割：例 `正常系` / `異常系・ロールバック`）** に分割し、縦長ページを作らない。
- **アクター（ライフライン）間隔**：横方向ピッチは **`240px` 以上**（最低 `220px`）。
- **ヘッダとライフラインの分離**：
  - アクターアイコン：`y=30`, `width="60" height="60"`
  - アクターラベル：アイコン直下（`y=94` 〜 `y=135` 付近）
  - 縦の破線ライフライン：必ず **`y=150` 以降** から開始し、アクターラベルと重ならないようにする。
- **メッセージ矢印の縦ピッチ**：
  - 1ステップあたり **`75px`〜`85px`**（2行ラベルや `alt` 枠境界をまたぐ箇所は **`95px` 以上**）。`1600×900` なら 1ページあたり最大 7〜8 ステップ、`1920×1080` なら最大 9〜10 ステップを目安とし、それ以上はページ分割する。
  - 矢印ラベルは `verticalAlign=bottom;labelBackgroundColor=#FFFFFF;` とし、オフセット `y="-8"` で **矢印線の少し上** に配置して線と文字が被らないようにする。
- **異常系・`alt` フレーム**：
  - フレームの上端は直前の矢印から `30px` 以上下、最初の内部矢印はフレーム上端から `45px` 以上下に配置し、フレーム見出し（`[異常系：ロールバック＆通知]` 等）と矢印が被らないようにする。

### 2-5. 生成後の自動検証（必須）
`.drawio` ファイル生成後、必ず検証スクリプトを実行して **16:9 比率チェック・キャンバスはみ出し・重なり警告が 0 件** になるまで座標を修正する：
```bash
python3 scripts/validate_drawio.py "cases/<案件名>/architecture.drawio" "cases/<案件名>/sequence.drawio"
```

---

## 3. AWS 公式アイコンカタログ（AWS4 / `mxgraph.aws4.*`）

### 基本スタイル（リソースアイコン：`width="64" height="64"` 統一）
```text
outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=<カテゴリ色>;strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=12;fontStyle=0;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.<アイコン名>;
```

| サービス名 | 形式 | `resIcon` / `shape` 指定値 | 公式カテゴリ色 (`fillColor`) |
|---|---|---|---|
| **AWS Lambda** | resourceIcon | `resIcon=mxgraph.aws4.lambda` | `#ED7100` (Compute) |
| **Amazon EventBridge** | resourceIcon | `resIcon=mxgraph.aws4.eventbridge` | `#E7157B` (App Integration) |
| **AWS Step Functions** | resourceIcon | `resIcon=mxgraph.aws4.step_functions` | `#E7157B` (App Integration) |
| **Amazon SNS** | resourceIcon | `resIcon=mxgraph.aws4.sns` | `#E7157B` (App Integration) |
| **AWS Certificate Manager (ACM)** | resourceIcon | `resIcon=mxgraph.aws4.certificate_manager` | `#DD344C` (Security) |
| **AWS Secrets Manager** | resourceIcon | `resIcon=mxgraph.aws4.secrets_manager` | `#DD344C` (Security) |
| **AWS WAF** | resourceIcon | `resIcon=mxgraph.aws4.waf` | `#DD344C` (Security) |
| **AWS IAM** | resourceIcon | `resIcon=mxgraph.aws4.identity_and_access_management` | `#DD344C` (Security) |
| **Amazon CloudFront** | resourceIcon | `resIcon=mxgraph.aws4.cloudfront` | `#8C4FFF` (Networking) |
| **Amazon Route 53** | resourceIcon | `resIcon=mxgraph.aws4.route_53` | `#8C4FFF` (Networking) |
| **Elastic Load Balancing (汎用)** | resourceIcon | `resIcon=mxgraph.aws4.elastic_load_balancing` | `#8C4FFF` (Networking) |
| **Application Load Balancer (ALB)** | 直接shape | `shape=mxgraph.aws4.application_load_balancer;fillColor=#8C4FFF;strokeColor=none;` | `#8C4FFF` (Networking) |
| **Network Load Balancer (NLB)** | 直接shape | `shape=mxgraph.aws4.network_load_balancer;fillColor=#8C4FFF;strokeColor=none;` | `#8C4FFF` (Networking) |
| **Amazon DynamoDB** | resourceIcon | `resIcon=mxgraph.aws4.dynamodb` | `#C925D1` (Database) |
| **Amazon S3** | resourceIcon | `resIcon=mxgraph.aws4.s3` | `#7AA116` (Storage) |
| **Amazon CloudWatch** | resourceIcon | `resIcon=mxgraph.aws4.cloudwatch_2` | `#E7157B` (Management) |

### AWS 公式グループコンテナ（`container=1;collapsible=0;pointerEvents=0;`）
- **AWS Cloud**：`points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],[0,1],[0,0.75],[0,0.5],[0,0.25]];outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=1;container=1;pointerEvents=0;collapsible=0;recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud_alt;strokeColor=#232F3E;fillColor=none;verticalAlign=top;align=left;spacingLeft=30;fontColor=#232F3E;dashed=0;`
- **AWS Account**：上記で `grIcon=mxgraph.aws4.group_account;strokeColor=#CD2264;fontColor=#CD2264;`
- **Region**：上記で `grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fontColor=#147EBA;dashed=1;`
- **VPC**：上記で `grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;fontColor=#8C4FFF;`
- **オンプレミス／データセンター**：上記で `grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;fontColor=#5A6C86;`

---

## 4. Azure 公式アイコンカタログ（Azure2 / `img/lib/azure2/**/*.svg`）

### 基本スタイル（Azure2 SVGアイコン：`width="64" height="64"` または `width="65" height="52"`、`aspect=fixed` 必須）
```text
aspect=fixed;html=1;points=[];align=center;image;fontSize=12;verticalLabelPosition=bottom;verticalAlign=top;image=img/lib/azure2/<パス>;
```

> **重要**：VS Code の Draw.io Integration で正しく描画するため、必ず `image=img/lib/azure2/...` を使用し、`shape=mxgraph.azure.*` は使わないこと。

| サービス名 | `image=` パス |
|---|---|
| **Azure Functions** | `img/lib/azure2/compute/Function_Apps.svg` |
| **Azure Logic Apps** | `img/lib/azure2/integration/Logic_Apps.svg` |
| **Azure Key Vault** | `img/lib/azure2/security/Key_Vaults.svg` |
| **Application Gateway** | `img/lib/azure2/networking/Application_Gateways.svg` |
| **Azure Front Door** | `img/lib/azure2/networking/Front_Doors.svg` |
| **Azure WAF (Policies)** | `img/lib/azure2/networking/Web_Application_Firewall_Policies_WAF.svg` |
| **Azure Load Balancer** | `img/lib/azure2/networking/Load_Balancers.svg` |
| **Azure DNS** | `img/lib/azure2/networking/DNS_Zones.svg` |
| **Azure Virtual Network (VNet)** | `img/lib/azure2/networking/Virtual_Networks.svg` |
| **Azure Private Link / Endpoint** | `img/lib/azure2/networking/Private_Link.svg` |
| **Azure Firewall** | `img/lib/azure2/networking/Azure_Firewall.svg` |
| **Azure Monitor** | `img/lib/azure2/management_governance/Monitor.svg` |
| **Azure Storage Accounts** | `img/lib/azure2/storage/Storage_Accounts.svg` |
| **Azure Managed Identities** | `img/lib/azure2/identity/Managed_Identities.svg` |
| **Microsoft Entra ID (Azure AD)** | `img/lib/azure2/identity/Azure_Active_Directory.svg` |

### Azure グループコンテナ
- **Azure Subscription / Resource Group**：`rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#0078D4;strokeWidth=2;dashed=1;verticalAlign=top;align=left;spacingLeft=10;spacingTop=5;fontStyle=1;fontColor=#0078D4;container=1;collapsible=0;pointerEvents=0;`

---

## 5. その他コンポーネント用アイコン（アプライアンスLB/WAF・外部CA・通知先）

AWS / Azure 以外のコンポーネントも必ずアイコンを使用する（`width="60" height="60"` 程度、すべて `verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;` を付与）：

| コンポーネント | 推奨 draw.io アイコンスタイル |
|---|---|
| **アプライアンス LB（F5 BIG-IP 等）** | `fontColor=#006600;verticalAlign=top;verticalLabelPosition=bottom;labelPosition=center;align=center;html=1;outlineConnect=0;fillColor=#d5e8d4;strokeColor=#82b366;shape=mxgraph.networks.load_balancer;` |
| **アプライアンス / 3rd Party WAF（FortiWeb / Cloudflare / Imperva 等）** | `fontColor=#006600;verticalAlign=top;verticalLabelPosition=bottom;labelPosition=center;align=center;html=1;outlineConnect=0;fillColor=#d5e8d4;strokeColor=#82b366;shape=mxgraph.networks.firewall;` |
| **外部認証局（DigiCert / GlobalSign / Sectigo / Let's Encrypt）** | `outlineConnect=0;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;shape=mxgraph.aws4.ssl_padlock;fillColor=#D6B656;strokeColor=none;` または `shape=mxgraph.networks.cloud;fillColor=#fff2cc;strokeColor=#d6b656;` |
| **自動更新アプリ（当社開発ロジック強調枠）** | AWS Lambda / Azure Functions の公式アイコンを配置しつつ、周囲を青実線枠（`strokeColor=#1A73E8;strokeWidth=2;fillColor=#E8F0FE;`）の「当社開発対象（API方式）」コンテナで囲む |
| **通知先（Slack / Teams / メール）** | `verticalAlign=top;verticalLabelPosition=bottom;align=center;html=1;outlineConnect=0;fillColor=#dae8fc;strokeColor=#6c8ebf;shape=mxgraph.networks.mail_server;` |
| **運用担当者 / 管理者** | `outlineConnect=0;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;shape=mxgraph.aws4.user;fillColor=#232F3E;strokeColor=none;` |

---

## 6. 責任分界点の視覚表現とレイアウト規約

- **当社開発対象（見積もり対象）**：青系実線コンテナ（`strokeColor=#1A73E8;strokeWidth=2;fillColor=#E8F0FE;`）で囲み、ラベルに `【当社開発対象】自動更新アプリ（API方式）` と明記する。
- **お客様責務境界（インフラ構築・見積もり対象外）**：灰色破線コンテナ（`strokeColor=#666666;strokeWidth=2;dashed=1;dashPattern=8 4;fillColor=none;`）で囲み、ラベルに `【お客様責務】インフラ基盤・NW・権限（見積もり対象外）` と明記する。
- **凡例（Legend）** を必ず最下部または右下の独立領域に配置する。

### `architecture.drawio` 基本レイアウト（16:9）
- キャンバス標準：`pageWidth="1600" pageHeight="900"`（16:9。大規模時は `1920 × 1080`、外周 `40px` セーフエリア厳守）
- 左→右フロー：
  1. **左側**：実行基盤（お客様責務の破線枠内に、AWS Lambda / Azure Functions 等の公式アイコン＋当社開発対象枠を配置）
  2. **中央上**：外部認証局（CA公開API）および DNS（Route 53 / Azure DNS 等）
  3. **右側**：配置先ターゲット（AWS 公式グループ / Azure コンテナ / オンプレ・3rd Party LB・WAF グループ内に各公式アイコンを配置）
  4. **下側**：監視・通知・監査ログ（CloudWatch / Azure Monitor / SNS / 通知先アイコン）＋ 独立エリアに凡例

---

## 7. 必須XMLルール（破損防止）

1. **必ず非圧縮の素の `<mxfile>` XML で出力する**（Base64/deflate圧縮は使わない）。
2. 属性値（`value="..."`）内の特殊文字は必ずXMLエスケープする：`&` → `&amp;`、`<` → `&lt;`、`>` → `&gt;`、`"` → `&quot;`、改行 → `&#xa;`（または `html=1;` 指定で `&lt;br&gt;`）。
3. XMLコメント内に `--` を含めない。
4. すべての `mxCell` の `id` を一意にし、すべての `vertex="1"` に `<mxGeometry x="..." y="..." width="..." height="..." as="geometry"/>`、すべての `edge="1"` に `<mxGeometry relative="1" as="geometry"/>` を付与する。

```xml
<mxfile host="app.diagrams.net" modified="2026-01-01T00:00:00.000Z" agent="02-architect" version="24.0.0">
  <diagram id="diagram-1" name="Page-1">
    <mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="900" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <!-- ここに公式アイコン・グループ・エッジを配置（16:9 キャンバス内） -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```
