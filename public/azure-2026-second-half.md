---
title: 「個人的学習メモ」2026年 Azure 後半（7〜12月）アップデートまとめ：Ignite 2026・エージェント基盤の標準化・2027年に向けた棚卸し
tags:
  - Azure
  - MicrosoftIgnite
  - AIエージェント
  - アップデート
  - MicrosoftFoundry
private: false
updated_at: '2026-12-16T20:25:26+09:00'
id: 8109cce0f9fed7e4b40a
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

来年はAzureの発信を頑張りたいロホマン シャヒンです(^▽^)

今年1年の Azure アップデートを、前半と後半に分けて振り返るシリーズの**後半編（7〜12月）**です。

:::note info
今年1年の Azure アップデートを、**前半と後半の2本に分けて**まとめました。
- 前半（1〜6月）：[2026年 Azure 前半（1〜6月）アップデートまとめ](https://qiita.com/shahin0809/items/f56bb06b9c876fb4c4bb)（SRE Agent GA、Agent Framework 1.0、Build 2026 など）
- 後半（7〜12月）：この記事

前半を読んでいない方は、[前半はこちら](https://qiita.com/shahin0809/items/f56bb06b9c876fb4c4bb)から読むと流れがつかみやすいです。
:::

後半は、**9月の GPT-6 系モデル、10月の Azure MCP Server 3.0、11月の Ignite 2026** と、大きな山がいくつもありました。さらに、2027年に向けた**リタイアの告知**もどんどん増えています。この記事では、話題になったものと、棚卸しが必要なものを、月ごとに整理しました。

:::note warn
この記事は、**公式ブログ・Azure Updates・Microsoft Learn の情報を読んで整理したもの**です（情報時点は 2026年12月16日）。実機で全部を検証したわけではありません。Ignite の発表は、同じブログの中でも GA と Preview が混ざっているので、**状態（GA / Preview）をひとつずつ書き分けました**。
:::

## TL;DR

![2026年 Azure 後半の3つのテーマ：エージェント基盤の標準化、エージェントが運用する、モダナイズと整理。Ignite 2026 は 11月](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-second-half/images/img-00-tldr-overview.png)

**何があった？**
後半の Azure は、**「エージェントを動かす基盤」が標準部品としてそろい、「エージェントが運用する」クラウドへ踏み出した半年**でした。同時に、Dev Box や Deployment Environments など、**2027年以降のリタイア告知**も増えています。

**主なアップデートと状態**

| アップデート | 時期 | 状態 |
| ------------ | ---- | ---- |
| GPT-6 Astra / Sol / Luna、GPT-6.1 Sol（Foundry） | 9月 | ✅ GA |
| Azure MCP Server 3.0 | 10月 | ✅ GA（⚠️ 破壊的変更あり） |
| Azure AI Gateway | 7月 Preview → 11月 | ✅ GA |
| Container Apps Sandboxes | 11月 | ✅ GA（Build の Preview から） |
| Azure HorizonDB | 11月 | ✅ GA |
| Azure Cobalt 200 VM | 11月 | ✅ GA |
| Azure Catalyst（旧 Azure Migrate） | 11月 | 🧪 構成要素は混在 |
| Defender の ISOC（SIEM 統合） | 9月発表 → 11月 | ⚠️ コアは GA、完全な SIEM 機能は Preview |
| AKS の Agent Sandbox / Agent Grid | 11月 | 🧪 Public Preview |

## 後半を3つのテーマで見る

1. **「エージェントを動かす基盤」の標準化**（AI Gateway、Container Apps Sandboxes、Azure MCP Server 3.0、Foundry Agent Service）
2. **「エージェントが運用する」クラウド**（SRE Agent、Copilot の Troubleshooting / Deployment agent、Monitor health models）
3. **モダナイズ・統合・整理**（Azure Catalyst、HorizonDB、ISOC、各種リタイア）

月ごとの流れは、こんな感じです。

![2026年後半の Azure 月別ハイライト。7〜8月 AI Gateway Preview など、9月 GPT-6 系 GA など、10月 Azure MCP Server 3.0、11月 Ignite 2026、12月 HorizonDB Terraform GA](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-second-half/images/img-01-timeline.png)

## 7〜8月：運用エージェントの土台が固まる

夏のあいだは派手な発表こそ少なかったものの、**あとで効いてくる土台**が増えた時期でした。

- **Azure AI Gateway（7月に Preview）**：API Management の AI Gateway tier が、モデルと MCP ツールの認証・ポリシー・ルーティングをまとめる入口として出てきました（11月に GA）
- **Trusted Launch が既定に（7月）**：Gen2 の VM / VMSS で、Secure Boot と vTPM が既定で有効になりました。追加費用はなしで GA です。ARM / Bicep / Terraform で使う場合は、サブスクリプションの登録が必要です
- **SRE Agent の強化（8月）**：VNet 連携と 30日トライアルが GA、Live Reports が Preview。閉域で使えるようになったのは大きいです
- **App Service の Managed Instance が GA（8月）**：Build で Preview だったものです

- 出典: [AI Gateway Preview](https://www.microsoft.com/releasecommunications/api/v2/azure/568184) / [Trusted Launch](https://www.microsoft.com/releasecommunications/api/v2/azure/568600) / [SRE Agent 8月の更新](https://www.microsoft.com/releasecommunications/api/v2/azure/569695) / [App Service Managed Instance GA](https://techcommunity.microsoft.com/blog/AppsonAzureBlog/announcing-general-availability-of-managed-instance-on-azure-app-service/4541283)

## 9月：GPT-6 系モデルと、Container Apps Express の GA

### GPT-6 Astra / Sol / Luna が Foundry で GA

9月に、**GPT-6 の Astra（9/3）・Luna（9/22）、GPT-6.1 Sol（9/29）**が、Foundry で GA しました。コンテキストは 1.05M トークン、出力は最大 128K、Standard は Global の 28 リージョンで使えます。9月には、Claude Opus 5.5 の Foundry での提供も発表されています。

モデル選びが、「トークン単価」から「**タスクあたりのコスト**」で評価する方向に寄ってきたな、という印象です。旧モデルを使っている人は、移行の検討を始めるタイミングですね。

- 出典: [Azure Blog：GPT-6](https://azure.microsoft.com/en-us/blog/gpt-6-astra-sol-and-luna-for-production-agents-in-microsoft-foundry/) / [Foundry 9月まとめ](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-september-2026/)

### そのほかの9月

- **Container Apps Express が GA**：[前半編](https://qiita.com/shahin0809/items/f56bb06b9c876fb4c4bb)で Preview として書いたものです。環境の設定なしで、すぐデプロイできます
- **Azure Copilot Troubleshooting Agent が GA**：Azure Copilot と「サポート + トラブルシューティング」から、障害調査に使えます
- **Foundry の Routines / Tool Search が GA**
- **Defender の ISOC を発表（9/23）**：SIEM と XDR を Defender に寄せる話。詳しくは、11月のところで書きます

- 出典: [Azure Updates（Express GA）](https://azure.microsoft.com/en-gb/updates?id=559242) / [Troubleshooting Agent](https://www.microsoft.com/releasecommunications/api/v2/azure/570980) / [Security Blog：ISOC](https://www.microsoft.com/en-us/security/blog/2026/09/23/reimagining-the-soc-for-the-agentic-era-in-microsoft-defender/)

## 10月：Azure MCP Server 3.0 は破壊的変更つき

**Azure MCP Server 3.0** が GA しました（stable は 10/12、Azure Updates への掲載は 10/29）。Terraform、Azure Backup、Resilience Management、SRE Agent、Advisor のツールが増えています。

ここで要注意なのが、**破壊的変更があること**です。

- 入力の検証が厳しくなった
- Storage や Event Hubs などの**作成時の既定値が、安全側に変更**された
- SRE Agent のツールは、`Microsoft.App/SREAgentPreview` リソースプロバイダに依存する

:::note alert
すでに 2.0 を共有環境で使っている人は、**移行ガイドを確認してから**上げるのがおすすめです。作成時の既定値が変わると、「前と同じコマンドなのに結果が違う」となりかねません。
:::

VS Code から使う場合の設定は、こんな形です。`@latest` のままだと、次のメジャー更新で突然挙動が変わるので、**メジャーバージョンを固定**しておくと安全です。

```json:.vscode/mcp.json
{
  "servers": {
    "azure-mcp": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@azure/mcp@3", "server", "start", "--read-only"]
    }
  }
}
```

:::note info
`@azure/mcp@3` と `server start`、`--read-only`（書き込み操作を禁止するオプション）は、`npx -y @azure/mcp@3 server start --help` で存在を確認しました（確認時点の最新は 3.0.3）。ただ、実際に VS Code から Azure を操作するところまでは試していません。3.0 の既定値の変更点は、移行ガイドで確認してください。
:::

- 出典: [Azure MCP Server 3.0 stable](https://devblogs.microsoft.com/azure-sdk/azure-mcp-server-3-0-stable-release/) / [Azure Updates](https://www.microsoft.com/releasecommunications/api/v2/azure/578662)

10月は、**Dev Box と Deployment Environments のリタイア告知（10/8）**もありました。こちらは、後半の「期限」の章でまとめます。

## 11月：Ignite 2026 の Azure 関連

11月中旬の Ignite 2026 では、一気に発表が出ました。**ひとつの発表ブログの中でも、GA と Preview が混ざっている**ので、状態を書き分けています。先に、仕分けの全体像を図にしておきます。

![Ignite 2026 の GA と Preview の仕分け。GA は AI Gateway、Container Apps Sandboxes、HorizonDB、Cobalt 200 VM、Azure Linux 4.0、Monitor health models、Deployment agent、AKS の Confidential VM。Preview は AKS Agent Sandbox / Agent Grid、Foundry の Copilot harness、SRE Agent の Agent 365 連携、ISOC の完全な SIEM 機能、次世代 Azure CLI / PowerShell、Fabric 版 HorizonDB](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-second-half/images/img-04-ignite-ga-preview.png)

### エージェント基盤

- **Azure AI Gateway が GA**：APIM の tier から、**フルマネージドの独立サービス**になりました。モデルと MCP ツールの認証・ポリシー・ルーティング・コスト帰属を一元化できます。Agent 365 との連携も GA です
- **Foundry Agent Service の大型更新**
  - ✅ GA：Voice agents、Computer use、A2A、Insights、長時間実行の復旧
  - 🧪 Preview：Copilot harness、Optimizer、コスト最適化
  - 顧客の AKS へのデプロイは、「12月上旬に preview 目標」とされていました（私は、確認時点で Azure Updates の項目を見つけられていません）
- **Container Apps Sandboxes が GA**：Build の Preview から GA に。microVM で隔離、スナップショット、egress 制御に対応。AI が生成したコードを安全に実行する場所になります
- **AKS**：Agent Sandbox の拡張と **Agent Grid は Public Preview**。AKS 上の Confidential VM（Intel TDX）は GA

### エージェントが運用する

- **SRE Agent**：Entra Agent ID、Agent 365、Teams、A2A、AWS / GCP 対応が **Preview** で追加
- **Azure Copilot の Deployment agent が GA**：自然言語から IaC とデプロイまで進めます。Copilot spaces と custom skills は Public Preview
- **Azure Monitor health models が GA**：アーキテクチャ・依存関係・事業影響を結んだヘルスビューを提供。エージェントが障害の原因を推論するための「文脈」になります
- **ARM MCP Server が書き込み・更新に対応**：Azure Policy で統制されます

「エージェントが調べて、人が承認する」運用モデルが、一通りそろった印象です。流れにすると、こうなります。

![エージェントが運用する Azure の流れ。1 検知（Monitor health models）、2 調査（Troubleshooting Agent / SRE Agent）、3 承認（人が確認、Azure Policy で統制）、4 実行（ARM MCP Server で更新 / Deployment agent）。SRE Agent の Entra Agent ID / Agent 365 連携は Preview](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-second-half/images/img-03-agentic-ops-flow.png)

- 出典: [Infra Blog：Agentic operations](https://techcommunity.microsoft.com/blog/azureinfrastructureblog/advancing-agentic-operations-on-azure-at-ignite-2026/4573831) / [Foundry Agent Service at Ignite](https://devblogs.microsoft.com/foundry/whats-new-in-foundry-agent-service-at-ignite-2026/) / [AI Gateway GA](https://www.microsoft.com/releasecommunications/api/v2/azure/580080) / [Container Apps at Ignite](https://techcommunity.microsoft.com/blog/appsonazureblog/whats-new-in-azure-container-apps-at-ignite26/4573042)

### データ

- **Azure HorizonDB が GA**：PostgreSQL 互換の AI 向けデータベース。ベクトル索引、AI Functions、Entra 認証、Private endpoint に対応して、15 リージョンで使えます。Terraform 対応は **12/7 に GA**。Fabric 版の HorizonDB は Public Preview です
- **Cosmos DB**：Backup、Semantic reranker、Rust SDK、Shell が GA。Embedding の自動生成、Managed MCP Server、Agent Memory Toolkit は Preview（または要確認）
- **Fabric の Database Hub が GA**、Database agent は Preview

「エージェントの記憶をデータベースに置く」設計が、公式に整備されてきました。

- 出典: [HorizonDB GA](https://www.microsoft.com/releasecommunications/api/v2/azure/579388) / [Databases at Ignite](https://techcommunity.microsoft.com/blog/azuresqlblog/whats-new-in-databases-at-microsoft-ignite-2026-ai-ready-data-for-apps-and-agent/4570764)

### アプリ基盤・インフラ

- **Azure Functions**：Managed Connectors、Durable Task の Agent Framework 拡張、Go（Flex）、.NET 11 が GA。Flex のカスタムコンテナは Preview
- **App Service**：.NET 11 / Python 3.15 が GA。Geo-redundancy や plan の start/stop は Preview
- **Azure Cobalt 200 VM が GA**：Cobalt 100 比で最大 50% の性能向上。14 リージョンで開始し、年末までに 23 リージョンへ拡大予定
- **Azure Linux 4.0 が GA**
- **次世代の Azure CLI / PowerShell が Public Preview**（11/16）：共通のコマンドエンジンを使います

- 出典: [Functions at Ignite](https://techcommunity.microsoft.com/blog/AppsonAzureBlog/whats-new-in-azure-functions-and-durable-task-scheduler-at-microsoft-ignite-2026/4573933) / [App Service at Ignite](https://techcommunity.microsoft.com/blog/AppsonAzureBlog/app-service-ignite-2026-updates/4572673) / [Cobalt 200 GA](https://azure.microsoft.com/en-us/blog/azure-cobalt-200-vms-now-available-proven-on-real-workloads-and-built-for-the-agentic-era/) / [次世代 Azure CLI](https://techcommunity.microsoft.com/blog/azuretoolsblog/announcing-public-preview-of-the-next-generation-of-azure-cli-and-azure-powershe/4573824)

### Azure Catalyst（旧 Azure Migrate）

**Azure Catalyst** は、**旧 Azure Migrate** の名前を変えて、エージェント主導のモダナイズ基盤に作り替えたものです。発見・計画・移行・コードの近代化を、ひとつの体験にまとめています。GitHub Copilot modernization と連携し、Modernize CLI は Preview です。BizTalk から Logic Apps への移行も Preview で出ています。

移行ツールが「作業手順書」から「エージェントが進める基盤」に変わっていく流れは、前半のテーマとも地続きだなと感じました。

![Azure Migrate は Azure Catalyst になった。発見、計画、移行、コード近代化の4ステップ。GitHub Copilot modernization と連携し、Modernize CLI は Preview。BizTalk から Logic Apps への移行も Preview](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-second-half/images/img-05-azure-catalyst.png)

- 出典: [Azure Catalyst（Azure Blog）](https://azure.microsoft.com/en-us/blog/introducing-azure-catalyst-agentic-modernization-and-new-ai-infrastructure-innovations/)

### セキュリティ：Defender の ISOC と Sentinel

9月に発表された **ISOC** は、SIEM と XDR を Defender に集約する流れです。

- ISOC の**コア機能は GA**。完全な SIEM 機能は **Preview**
- Sentinel の既存顧客は、opt-in で移行できる
- 90日の組み込み保持、取り込みは $2.4/GB、500 以上のコネクタ
- ローカルエージェントの実行時保護は Windows で GA

:::note warn
ISOC は、ライセンスの条件（Microsoft 365 E5 / E7 / Defender Suite）の確認が必要です。また、Sentinel 既存顧客の開始日は、資料によって 11/15 と 11/17 の記載があり、私は確認しきれていません。使う前に、最新のドキュメントで確認してください。
:::

- 出典: [Defender & Sentinel at Ignite](https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/ignite-2026-whats-new-in-microsoft-defender--sentinel/4569975) / [Sentinel at Ignite](https://techcommunity.microsoft.com/blog/microsoftsentinelblog/ignite-2026-whats-new-in-microsoft-sentinel/4571174)

## 12月：HorizonDB の Terraform 対応

12月は、Ignite の発表が落ち着いたあとの**仕上げの月**でした。HorizonDB の **Terraform 対応が 12/7 に GA** になり、IaC で管理しやすくなっています。

## 2027年に向けた棚卸しカレンダー

後半は、**リタイアの告知**が目立ちました。実害が出るのは主に2027年ですが、棚卸しは今から始める価値があります。

![2027年に向けた棚卸しカレンダー。Deployment Environments の 2027/2/22 から、Dev Box の 2028/9/18 まで](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-second-half/images/img-02-retirement-calendar.png)

| 対象 | 期限 | 告知日 |
| ---- | ---- | ------ |
| Azure Deployment Environments | 2027/2/22 | 2026/10/8 |
| Microsoft Sentinel の Azure ポータル | 2027/3/31 | 2026年1月（延期） |
| Functions の OpenAI Extension（各 SDK へ） | 2027/4/20 | 2026/11/20 |
| AI Content Safety の一部 Preview 機能（Groundedness detection など） | 2027/4/30 | 2026/11/23 |
| Functions の Java 8 / 11 / 17 サポート | 2027/9/1 | 2026/11/25 |
| Functions on Azure Container Apps V1（V2 へ移行） | 2027/9/29 | 2026/9/29 |
| Microsoft Dev Box（移行先は Windows 365） | 2028/9/18 | 2026/10/8 |

すでに過ぎたものもあります。**Static Web Apps の .NET 8 / 9 は、2026/11/10 で終了済み**です（Functions の .NET 8 / 9 のサポートも同日終了）。使っていた人は、今の状態を確認してください。

:::note info
リタイアの一覧は、非公式ですが [retire.azu.fyi](https://retire.azu.fyi/) が見やすいです。ただし、告知時期が2025年以前のものも混ざっているので、「2026年の発表」とは限らない点に注意してください。
:::

自分の環境に Functions がどれだけあるかは、Azure Resource Graph でまとめて洗い出せます。

```bash
az extension add --name resource-graph

az graph query -q "
resources
| where type =~ 'microsoft.web/sites' and kind contains 'functionapp'
| project name, resourceGroup, subscriptionId,
          linuxFxVersion = tostring(properties.siteConfig.linuxFxVersion),
          javaVersion = tostring(properties.siteConfig.javaVersion)
| order by name asc
" --first 1000
```

Linux の関数アプリなら `linuxFxVersion` に `JAVA|17` のような値が入ります。Windows の関数アプリは `javaVersion` を見ます。**どちらも空の場合は、`az functionapp config show` で個別に確認**してください（このクエリは、実環境では試していません）。

- 出典: [Deployment Environments](https://www.microsoft.com/releasecommunications/api/v2/azure/567934) / [Dev Box](https://www.microsoft.com/releasecommunications/api/v2/azure/567933) / [Functions Java](https://www.microsoft.com/releasecommunications/api/v2/azure/568586) / [Functions on ACA V1](https://www.microsoft.com/releasecommunications/api/v2/azure/570800) / [OpenAI Extension](https://www.microsoft.com/releasecommunications/api/v2/azure/579952) / [Content Safety](https://www.microsoft.com/releasecommunications/api/v2/azure/577474) / [Static Web Apps](https://www.microsoft.com/releasecommunications/api/v2/azure/575106)

## 年末にやっておきたいこと

![年末にやっておきたい6つの確認。Azure MCP Server 3.0 の移行ガイド、Functions の棚卸し、Deployment Environments と Dev Box の代替、Sentinel の ISOC 移行とライセンス、GPT-6 系への移行とクォータ、HorizonDB を DB の候補に加える](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-second-half/images/img-06-yearend-checklist.png)

| やりたいこと | まず確認するもの |
| ------------ | ---------------- |
| Azure MCP Server を共有環境で使っている | **3.0 の移行ガイド**。作成時の既定値の変更を確認 |
| Functions を使っている | Java 8/11/17、OpenAI Extension、ACA V1 の**期限の棚卸し** |
| Deployment Environments / Dev Box を使っている | **代替サービス**（Dev Box は Windows 365）の検討 |
| Sentinel を使っている | ISOC への移行条件と**ライセンス**、2027/3/31 の期限 |
| 旧モデルを使っている | GPT-6 系への**移行とクォータ** |
| 新規で DB を選ぶ | **HorizonDB**（GA）と既存の選択肢の比較 |

## まとめ

- 後半の Azure は、**エージェントを動かす基盤**（AI Gateway、Container Apps Sandboxes、Azure MCP Server 3.0）が標準部品としてそろった
- Ignite 2026 の発表は、**同じブログの中で GA と Preview が混ざる**。状態を一件ずつ確認するのが安全
- **Azure MCP Server 3.0 は破壊的変更つき**。共有環境に入れる前に移行ガイドを読む
- Azure Catalyst は**旧 Azure Migrate**。HorizonDB は **GA**、Terraform 対応も 12/7 に GA
- Deployment Environments（2027/2/22）、Sentinel（2027/3/31）など、**2027年の期限の棚卸し**を年内に始めておきたい

前半と後半を並べると、**「エージェントを作る」から「エージェントを安全に動かして、運用まで任せる」へ**、話題が移っていった1年でした。来年もはGA になったものから順に、実際に触って検証していきたいです！

## 参考

**公式**

- [Azure Updates](https://azure.microsoft.com/en-us/updates/)
- [Ignite 2026：What's new in Azure（Azure Blog）](https://azure.microsoft.com/en-us/blog/microsoft-ignite-2026-whats-new-in-azure-the-platform-purpose-built-for-ai/)
- [Azure Catalyst とAIインフラ（Azure Blog）](https://azure.microsoft.com/en-us/blog/introducing-azure-catalyst-agentic-modernization-and-new-ai-infrastructure-innovations/)
- [Advancing agentic operations on Azure at Ignite 2026](https://techcommunity.microsoft.com/blog/azureinfrastructureblog/advancing-agentic-operations-on-azure-at-ignite-2026/4573831)
- [Foundry Agent Service at Ignite 2026](https://devblogs.microsoft.com/foundry/whats-new-in-foundry-agent-service-at-ignite-2026/)
- [Azure MCP Server 3.0](https://devblogs.microsoft.com/azure-sdk/azure-mcp-server-3-0-stable-release/)
- [GPT-6 on Foundry（Azure Blog）](https://azure.microsoft.com/en-us/blog/gpt-6-astra-sol-and-luna-for-production-agents-in-microsoft-foundry/)
- [Ignite 2026 Book of News](https://news.microsoft.com/events/ignite/2026/book-of-news/)
