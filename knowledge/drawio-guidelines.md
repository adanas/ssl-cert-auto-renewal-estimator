# draw.io（.drawio）作図ガイドライン（公式アイコン必須）

`02-architect` エージェントが生成する `architecture.drawio` および `sequence.drawio` が、draw.io（diagrams.net / VS Code Draw.io Integration 拡張）でエラーなく開き、**公式アイコンを用いた見やすい構成図・シーケンス図**になるための厳守ルールです。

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

## 2. AWS 公式アイコンカタログ（AWS4 / `mxgraph.aws4.*`）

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

## 3. Azure 公式アイコンカタログ（Azure2 / `img/lib/azure2/**/*.svg`）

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

## 4. その他コンポーネント用アイコン（アプライアンスLB/WAF・外部CA・通知先）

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

## 5. 責任分界点の視覚表現とレイアウト規約

### 責任分界点の明示（必須）
- **当社開発対象（見積もり対象）**：青系実線コンテナ（`strokeColor=#1A73E8;strokeWidth=2;fillColor=#E8F0FE;`）で囲み、ラベルに `【当社開発対象】自動更新アプリ（API方式）` と明記する。
- **お客様責務境界（インフラ構築・見積もり対象外）**：灰色破線コンテナ（`strokeColor=#666666;strokeWidth=2;dashed=1;dashPattern=8 4;fillColor=none;`）で囲み、ラベルに `【お客様責務】インフラ基盤・NW・権限（見積もり対象外）` と明記する。
- **凡例（Legend）** を必ず右下または左下に配置する。

### `architecture.drawio`（システム全体構成図）レイアウト
- キャンバス目安：`pageWidth="1400" pageHeight="900"`（横長）
- 左→右フロー：
  1. **左側**：実行基盤（お客様責務の破線枠内に、AWS Lambda / Azure Functions 等の公式アイコン＋当社開発対象枠を配置）
  2. **中央上**：外部認証局（CA公開API）および DNS（Route 53 / Azure DNS 等）
  3. **右側**：配置先ターゲット（AWS 公式グループ / Azure コンテナ / オンプレ・3rd Party LB・WAF グループ内に各公式アイコンを配置）
  4. **下側**：監視・通知・監査ログ（CloudWatch / Azure Monitor / SNS / 通知先アイコン）
- ノード間の余白は最低 `60px` 以上確保し、ラベルが隣のアイコンや矢印と重ならないようにする。

### `sequence.drawio`（証明書更新シーケンス図・自動化フロー図）レイアウト
- キャンバス目安：`pageWidth="1400" pageHeight="1000"`
- 上部にアクター（スケジューラ、自動更新ロジック、シークレット管理、CA公開API、対象LB/WAF、監視・通知）を横一列に並べ、**各アクター上部に該当サービスの公式アイコンを配置**し、下に縦の破線ライフラインを伸ばす。
- 矢印は上から下へ `y` 座標 `60px`〜`80px` 間隔で番号付き（`1.`, `2.`, ...）で記述し、**正常系**と**異常系（リトライ・自動ロールバック・アラート通知）**を枠で分離する。

---

## 6. 必須XMLルール（破損防止）

1. **必ず非圧縮の素の `<mxfile>` XML で出力する**（Base64/deflate圧縮は使わない）。
2. 属性値（`value="..."`）内の特殊文字は必ずXMLエスケープする：`&` → `&amp;`、`<` → `&lt;`、`>` → `&gt;`、`"` → `&quot;`、改行 → `&#xa;`（または `html=1;` 指定で `&lt;br&gt;`）。
3. XMLコメント内に `--` を含めない。
4. すべての `mxCell` の `id` を一意にし、すべての `vertex="1"` に `<mxGeometry x="..." y="..." width="..." height="..." as="geometry"/>`、すべての `edge="1"` に `<mxGeometry relative="1" as="geometry"/>` を付与する。

```xml
<mxfile host="app.diagrams.net" modified="2026-01-01T00:00:00.000Z" agent="02-architect" version="24.0.0">
  <diagram id="diagram-1" name="Page-1">
    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1400" pageHeight="900" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <!-- ここに公式アイコン・グループ・エッジを配置 -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```
