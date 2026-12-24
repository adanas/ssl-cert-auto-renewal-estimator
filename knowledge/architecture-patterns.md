# API方式 アーキテクチャ標準パターン集（AWS / Azure / LB / WAF / CA）

本ドキュメントは、`02-architect` エージェントが **API方式** による SSL/TLS 証明書自動更新システムを設計する際の技術リファレンスです。

> **大前提**：インフラ構築（AWS/Azure基盤、ネットワーク、FW/プロキシ、IAM/RBAC、LB/WAF本体構築、CA契約・APIキー払い出し）は**すべてお客様責務（見積もり対象外）**です。当社はAPI連携による自動更新アプリケーション（設計〜テスト）を担当します。

---

## 1. 実行基盤パターン（API方式オーケストレーション）

### パターンA：AWS サーバーレス構成（AWS主体の案件）
- **スケジュール起動**：Amazon EventBridge Scheduler（日次バッチ等）
- **実行ロジック**：AWS Lambda（Python 推奨）＋ 複数ステップ・リトライが必要な場合は AWS Step Functions
- **状態・台帳管理**：Amazon DynamoDB または S3（証明書インベントリ、更新状態、ロック管理）
- **シークレット管理**：AWS Secrets Manager（CA APIキー、LB API認証情報、必要に応じて秘密鍵の一時保管）
- **ログ・通知**：Amazon CloudWatch Logs + Amazon SNS / Chatbot（Slack・Teams・メール）
- **閉域LB接続時**：VPC Lambda + NAT Gateway / プロキシ / Direct Connect・VPN（基盤構築はお客様責務）

### パターンB：Azure サーバーレス構成（Azure主体の案件）
- **スケジュール起動**：Azure Functions Timer Trigger（または Durable Functions / Logic Apps）
- **実行ロジック**：Azure Functions（Python 推奨）
- **状態・台帳管理**：Azure Table Storage / Cosmos DB / Blob Storage
- **シークレット・証明書管理**：Azure Key Vault（CA API認証情報、証明書・秘密鍵の安全保管）
- **認証**：Managed Identity（Azureリソース間はパスワードレス認証を推奨）
- **ログ・通知**：Azure Monitor / Application Insights + Action Groups / Logic Apps（Teams・メール）

### パターンC：マルチクラウド／ハイブリッド構成（AWS＋Azure＋オンプレLB/WAF）
- お客様の主軸クラウド（AWS または Azure）にオーケストレータを1箇所集約し、他クラウドおよびアプライアンスLB/WAFへ API 経由で横断配備する構成を基本とする。
- 閉域網上の F5 BIG-IP や FortiWeb への管理API疎通は、お客様側で準備された VPN / Direct Connect / ExpressRoute / プロキシ経由で実行する。

---

## 2. 認証局（CA）API 連携パターン

| CA / プロトコル | 代表API | 認証方式 | 設計上の注意点 |
|---|---|---|---|
| **DigiCert** | CertCentral Services API (REST) | API Key (`X-DC-DEVKEY`) | Order作成 → 発行ポーリング → 証明書チェーン（PEM/PKCS#7）ダウンロード。事前承認ドメイン（Organization/Domain Pre-validation）を使うとDCV自動化を省力化できる。 |
| **GlobalSign** | Atlas API / MSSL API (REST/SOAP) | mTLS + Bearer Token / API Credentials | 非同期発行時のポーリング、旧SOAP（MSSL）と新REST（Atlas）で実装構造が異なるため要確認。 |
| **Sectigo** | Sectigo Certificate Manager (SCM) REST API | Basic / OAuth2 / Client Cert | Organization ID・Profile ID管理、collect APIでの取得、ステータスコードの差異に注意。 |
| **Let's Encrypt 等** | ACME v2 (RFC 8555) | アカウント鍵ペア（JWS署名） | 有効期限が90日（短期）のため更新頻度が高い。DNS-01（Route 53 / Azure DNS等）のAPI連携が必須になりやすい。 |

---

## 3. LB / WAF / クラウドサービス API 連携パターン

### AWS マネージド
- **AWS Certificate Manager (ACM)**：`ImportCertificate` API で商用CA発行証明書をインポート（既存ARNを指定して上書き更新可能。ACMパブリック証明書が使える場合は自動更新標準機能の利用可否も確認）。
- **ALB / NLB**：ACM ARN をリスナー証明書に紐付け（`ModifyListener` / `AddListenerCertificates`）。ACM上書き更新ならリスナー側の再紐付け不要なケースあり（要検証）。
- **CloudFront**：`us-east-1` リージョンの ACM へインポート必須。ディストリビューション設定更新（`UpdateDistribution`）時は ETag による楽観的ロック制御が必要。
- **AWS WAF**：TLS終端は ALB / CloudFront 側で行われるため、原則として終端側（ACM/ALB/CloudFront）の証明書更新で完結する。

### Azure マネージド
- **Azure Key Vault**：`ImportCertificate` API で PFX / PEM を新バージョンとして登録。
- **Application Gateway / Azure Front Door**：Key Vault 連携（Managed Identity によるバージョンレス Secret ID 参照）を利用すると、Key Vault の更新だけで自動反映される構成が可能（AppGW/FrontDoor の同期遅延を考慮したヘルスチェック設計が必要）。直接アップロード方式の場合は各 ARM / Management API で更新。

### アプライアンス・サードパーティ LB / WAF
- **F5 BIG-IP**：iControl REST API（`/mgmt/tm/sys/file/ssl-cert`, `ssl-key`, `/mgmt/tm/ltm/profile/client-ssl`）。
  - **重要注意点**：トランザクションAPIの活用、Active-Standby の **ConfigSync**（`/mgmt/tm/cm`）実行、Client-SSL Profile の切替、旧ファイル削除時の参照整合性チェックが必要。
- **FortiWeb**：FortiWeb REST API（`/api/v2.0/system/certificate.local` 等）。VDOM構成やHAクラスタ時の同期挙動、SNI/Server Policyへの紐付け手順を要確認。
- **Cloudflare**：Custom Certificates API（`POST/PATCH /zones/{zone_id}/custom_certificates`）。SNI/Legacyやバンドルメソッド（`ubiquitous` / `optimal`）指定、エッジ反映待機チェック。
- **Imperva (Cloud WAF / Incapsula)**：Site SSL / Custom Certificate API（`PUT /api/prov/v1/sites/customCertificate/upload` 等）。API ID / API Key 認証、BASE64エンコード仕様、サイト単位の適用確認。

---

## 4. 標準責任分界点表（RACI 基準）

アーキテクチャ設計書（`02_architecture.md`）には必ず以下の責任分界点を反映する：

| 作業領域 | 具体的な作業内容 | 当社責務 | お客様責務 |
|---|---|---|---|
| **インフラ基盤構築** | AWS/Azureアカウント、VPC/VNet、実行基盤（Lambda/Functions等）、ストレージ、監視基盤の構築 | **対象外** | **◎ 主担当** |
| **ネットワーク・FW** | プロキシ設定、FW穴あけ、管理セグメント疎通、閉域接続（VPN/DX/ER） | **対象外** | **◎ 主担当** |
| **権限・契約準備** | IAM/RBAC払い出し、CA契約・APIキー発行、LB/WAF APIアカウント作成、DNS管理権限 | **対象外** | **◎ 主担当** |
| **LB / WAF 本体** | LB/WAFインスタンス構築、VIP・リスナー・HAクラスタの初期構成 | **対象外** | **◎ 主担当** |
| **自動更新アプリ設計** | API方式のアーキテクチャ設計、詳細設計、設定ファイルスキーマ設計 | **◎ 主担当** | レビュー・承認 |
| **自動更新アプリ開発** | CA API連携、LB/WAF API連携、オーケストレータ、検証・ロールバック・通知ロジック実装 | **◎ 主担当** | — |
| **単体・結合テスト** | モック・検証環境でのAPI連携テスト、異常系・ロールバックテスト | **◎ 主担当** | 検証環境提供 |
| **デプロイ・切替** | お客様環境へのモジュール配置手順書作成（実作業・本番切替はお客様主導） | 手順書提供 | **◎ 主担当** |

---

## 5. 標準モジュール分解（見積もり連携用）

`03-estimator` での SLOC 算出と1対1で対応するよう、`02_architecture.md` では以下の標準モジュール名でコンポーネントを整理する：

1. `M01_Orchestrator`：全体制御・スケジュール起動・状態遷移・排他制御
2. `M02_Inventory_Expiry`：対象証明書台帳読込・有効期限チェック・更新対象抽出
3. `M03_CSR_Key_Secret`：秘密鍵/CSR生成・シークレットストア（Secrets Manager / Key Vault）連携
4. `M04_CA_Adapter_<CA名>`：CA公開API連携（申請・ポーリング・取得・失効）※CA種別ごとに作成
5. `M05_DCV_Adapter`：DNS-01 / HTTP-01 ドメイン所有権確認の自動化（必要時のみ）
6. `M06_Target_Adapter_<製品名>`：LB/WAF/クラウド公開API連携（アップロード・バインド・HA同期・旧証明書削除）※製品種別ごとに作成
7. `M07_Verify_Rollback`：更新後TLSハンドシェイク検証・異常時リトライ・自動ロールバック
8. `M08_Notify_Audit`：成功/失敗/期限警告通知（Slack/Teams/メール等）・監査ログ出力
9. `M09_Config_Common`：設定ファイル読込・バリデーション・共通HTTPクライアント（プロキシ/リトライ/タイムアウト）
