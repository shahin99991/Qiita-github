---
title: 「個人的学習メモ」2026年 Azure 前半（1〜6月）アップデートまとめ：エージェントを本番へ・安全な既定値・Build 2026 の目玉
tags:
  - Azure
  - MicrosoftBuild
  - AIエージェント
  - アップデート
  - MicrosoftFoundry
private: false
updated_at: '2026-12-16T20:25:23+09:00'
id: f56bb06b9c876fb4c4bb
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

2026年も終わりが見えてきたので、**この1年の Azure アップデートを、前半（1〜6月）と後半（7〜12月）に分けて**振り返ることにしました。この記事は**前半編（1〜6月）**です。

:::note info
今年1年の Azure アップデートを、**前半と後半の2本に分けて**まとめました。
- 前半（1〜6月）：この記事
- 後半（7〜12月）：[2026年 Azure 後半（7〜12月）アップデートまとめ](https://qiita.com/shahin0809/items/8109cce0f9fed7e4b40a)（Ignite 2026、Azure MCP Server 3.0、2027年に向けた棚卸し）

あわせて読むと、1年の流れがつながって見えます。
:::

正直なところ、Azure のアップデートは量が多すぎて、追いかけているつもりでも「あれ、あれっていつ GA したんだっけ？」となりがちです。なので、話題になったものと、知らないと困るもの（期限つきの話）に絞って、月ごとに整理しました。

:::note warn
この記事は、**公式ブログ・Azure Updates・Microsoft Learn の情報を読んで整理したもの**です（情報時点は 2026年12月16日）。実機で全部を検証したわけではありません。Preview の機能は、設定名や仕様が変わることがあるので、使う前に最新のドキュメントを確認してください。
:::

## TL;DR

![2026年 Azure 前半の3つのテーマ：エージェントを本番へ、隔離と安全な既定値、期限とデータ基盤。Build 2026 は 6月2日から](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-first-half/images/img-00-tldr-overview.png)

**何があった？**
前半の Azure は、**「AI エージェントを PoC から本番へ持っていくための部品」が一気にそろった半年**でした。3月の SRE Agent GA、4月の Agent Framework 1.0 と Azure MCP Server 2.0、そして6月の Build 2026 で、ランタイム・サンドボックス・データ基盤まで出てきた流れです。

**主なアップデートと状態**

| アップデート | 時期 | 状態 |
| ------------ | ---- | ---- |
| Sentinel の Azure ポータル終了期限が延期（→ 2027/3/31） | 1月 | ✅ 期限変更 |
| Azure SRE Agent | 3月 | ✅ GA |
| 新規 VNet が既定でプライベートサブネットに | 3月 | ⚠️ 仕様変更（IaC に影響） |
| Microsoft Agent Framework 1.0 | 4月 | ✅ GA（.NET / Python） |
| Foundry Local | 4月 | ✅ GA |
| Azure MCP Server 2.0 | 4月 | ✅ 安定版 |
| GPT-5.5 / GPT-5.5 Pro（Foundry） | 4月 | ⚠️ GA だが既定クォータは Tier 5/6 のみ |
| Container Apps Express | 5月 | 🧪 Preview（9月に GA） |
| Container Apps Sandboxes / Functions serverless agents | 6月（Build） | 🧪 Preview |
| Azure HorizonDB | 6月（Build） | 🧪 Public Preview（11月に GA） |


## 前半を3つのテーマで見る

並べてみると、前半の流れは3つにまとまりました。

1. **エージェントを本番で動かすためのランタイムと統制**（SRE Agent、Agent Framework、MCP Server、Foundry）
2. **隔離と、安全な既定値への移行**（新規 VNet、サンドボックス、脆弱性スキャン）
3. **期限管理とデータ基盤の整理**（Sentinel、VM リタイア、HorizonDB / Cosmos DB / Fabric）

月ごとの流れは、こんな感じです。

![2026年前半の Azure 月別ハイライト。1月 Sentinel 期限延期、3月 SRE Agent GA と新規 VNet、4月 Agent Framework 1.0 など、5月 Container Apps Express、6月 Build 2026](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-first-half/images/img-01-timeline.png)

## 1. エージェントを本番で動かす部品がそろった

前半に出たものを、下から「モデル → フレームワーク → ツール接続 → 運用」の順に重ねると、こうなります。

![前半でそろったエージェントの部品。下から、モデル（GPT-5.5 / Foundry Local）、フレームワーク（Microsoft Agent Framework 1.0）、ツール接続（Azure MCP Server 2.0）、運用（Azure SRE Agent）。GPT-5.5 の既定クォータは Tier 5/6 のみ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-first-half/images/img-04-agent-stack.png)

### Azure SRE Agent が GA（3月）

運用を肩代わりする AI エージェントの **Azure SRE Agent** が、3月に GA しました。自律度を「推奨のみ」から「ガードレール内で自動対応」まで設定できるのがポイントです。公式の発表では、Microsoft 社内で 1,300 以上のエージェントが稼働し、35,000 件を超えるインシデントに使われた実績が示されています。

「AI に運用を任せる」の話は、PoC の紹介で終わりがちでしたが、GA で**本番に入れる前提の話**になった感じがしました。

- 出典: [Azure Updates](https://azure.microsoft.com/en-gb/updates?id=558321) / [公式ブログ](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682)

### Microsoft Agent Framework 1.0 が GA（4月）

Semantic Kernel と AutoGen の流れをくむ **Microsoft Agent Framework** が、4月に **1.0 になりました**（.NET / Python）。安定した API と長期サポートがあり、A2A と MCP に対応しています。コネクタも Foundry、Azure OpenAI、OpenAI、Claude、Bedrock、Gemini、Ollama と幅広いです。

「どのフレームワークで作ればいいの？」という迷いに、公式の本命が出た形ですね。

- 出典: [Agent Framework 1.0](https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-version-1-0/)

### Foundry Local が GA（4月）

クラウドなしで、手元のマシンで推論できる **Foundry Local** も、4月9日に GA しました。Windows / macOS（Apple Silicon）/ Linux x64 に対応していて、SDK は Python・JS・C#・Rust です。トークン課金がかからないので、試作や社内データを外に出したくないケースに向いています。

- 出典: [Foundry Local GA](https://devblogs.microsoft.com/foundry/foundry-local-ga/)

### Azure MCP Server 2.0（4月）

Copilot や各種エージェントから Azure を操作する入口になる **Azure MCP Server** は、4月に **2.0 の安定版**が出ました。セルフホストのリモート MCP サーバーに対応して、公式の発表では 57 サービス・276 ツールを扱えます。チームで共有する Azure 操作エージェントの基盤を、自前で立てられるようになりました。

ちなみに、この MCP Server は後半に **3.0（破壊的変更あり）** が出ています。そちらは[後半編](https://qiita.com/shahin0809/items/8109cce0f9fed7e4b40a)で触れます。

- 出典: [Azure MCP Server 2.0](https://devblogs.microsoft.com/azure-sdk/announcing-azure-mcp-server-2-0-stable-release/)

### GPT-5.5 が Foundry で GA（4月）…ただしクォータに注意

**GPT-5.5 / GPT-5.5 Pro** が Foundry で GA しました。長文脈の推論やエージェント実行の信頼性、computer use が強化されています。公式の価格表では、GPT-5.5 が 100万トークンあたり入力 $5・出力 $30 です。

:::note warn
つまずきやすいのがクォータです。**既定で使えるのは Tier 5/6 だけ**で、Tier 1〜4 は RPM/TPM が 0 でした。使いたい場合は、クォータの申請が必要になります。
:::

- 出典: [Azure Blog](https://azure.microsoft.com/en-us/blog/openais-gpt-5-5-in-microsoft-foundry-frontier-intelligence-on-an-enterprise-ready-platform/) / [Foundry 4月号](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-apr-2026/)

## 2. 安全な既定値へ：新規 VNet は「外に出られない」

前半で、**一番地味なのに事故りやすい**と思ったのがこれです。

2026年3月31日以降にリリースされた API バージョン（2025-07-01）で作る**新規の VNet は、`defaultOutboundAccess=false` が既定**になりました。Default Outbound Access を廃止していく流れの一環です。

- 新規 VNet のサブネットは、**既定でプライベートサブネット**になる
- VM から外に出るには、**NAT Gateway などの明示的な外向き経路**が必要
- **既存の VNet は変わらない**（全面停止ではない）

![新規 VNet は既定でプライベートサブネット。これまでは暗黙のアウトバウンドで外に出られたが、2026/3/31 以降の新規 VNet は既定では外に出られず、NAT Gateway などで明示的に経路を作る。既存の VNet は変わらない](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-first-half/images/img-03-vnet-outbound.png)

Bicep や Terraform で新規 VNet を作る人は、VM から外に出られず、最初に「アウトバウンドが通らない！」となる可能性があります。IaC を触る人は、先にこの仕様を頭に入れておくと安心です。

対策は、**NAT Gateway をサブネットに関連付けておく**ことです。Bicep だと、こんな形になります。

```bicep:main.bicep
param location string = resourceGroup().location

resource pip 'Microsoft.Network/publicIPAddresses@2025-07-01' = {
  name: 'pip-nat-demo'
  location: location
  sku: { name: 'Standard' }
  properties: { publicIPAllocationMethod: 'Static' }
}

resource nat 'Microsoft.Network/natGateways@2025-07-01' = {
  name: 'nat-demo'
  location: location
  sku: { name: 'Standard' }
  properties: {
    publicIpAddresses: [ { id: pip.id } ]
  }
}

resource vnet 'Microsoft.Network/virtualNetworks@2025-07-01' = {
  name: 'vnet-demo'
  location: location
  properties: {
    addressSpace: { addressPrefixes: [ '10.0.0.0/16' ] }
    subnets: [
      {
        name: 'snet-app'
        properties: {
          addressPrefix: '10.0.1.0/24'
          defaultOutboundAccess: false // 新規 VNet の既定値。明示しておくと意図が伝わる
          natGateway: { id: nat.id }
        }
      }
    ]
  }
}
```

このコードは、`az bicep build`（Bicep CLI 0.46.1）でコンパイルが通ることまでは確認しました。実際にデプロイしての動作確認は、していません。

すでにあるサブネットがどちらの設定かは、Azure CLI で確認できます。

```bash
az network vnet subnet show \
  --resource-group <リソースグループ名> \
  --vnet-name <VNet 名> \
  --name <サブネット名> \
  --query defaultOutboundAccess
```

- 出典: [Learn：Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access) / [解説ブログ](https://techcommunity.microsoft.com/blog/azurenetworkingblog/private-subnets-by-default-in-azure-virtual-networks-what-changed-and-how-to-use/4513778)

セキュリティ面では、5月から6月にかけて、Microsoft Security の **MDASH**（マルチモデル型のエージェント脆弱性スキャン）も話題になりました。100 以上の専門エージェントで、脆弱性の発見・検証・悪用可能性の実証までを行うものです。CyberGym ベンチマークで 96.55% と公表されていますが、これは **Microsoft の自己申告の数字**です。状態も、対象組織を限定した**拡張プレビュー**なので、まだ誰でも使えるわけではありません。

- 出典: [Microsoft Security Blog（Build 2026）](https://www.microsoft.com/en-us/security/blog/2026/06/02/microsoft-build-2026-securing-code-agents-and-models-across-the-development-lifecycle/)

## 3. アプリ基盤：Container Apps Express と AKS

### Azure Container Apps Express（5月に Preview）

**Container Apps Express** は、コンテナイメージだけで、環境・ネットワーク・スケールの設定なしに、インターネット公開のアプリを立ち上げられるものです。「エージェントや開発者向けの最速のコンピュート」という位置づけで、5月に Preview として出ました。

その後、**9月に GA** しています。前半時点では Preview だった、という点だけ覚えておいてください。

- 出典: [Community Hub](https://techcommunity.microsoft.com/blog/appsonazureblog/introducing-azure-container-apps-express/4519150) / [Azure Updates（GA の記載）](https://azure.microsoft.com/en-gb/updates?id=559242)

### AKS（KubeCon EU 2026 の発表）

3月の KubeCon EU 2026 では、**AKS desktop が GA** になりました。ほかにも、mTLS・認可・テレメトリをまとめる Application Network や、ingress-nginx の廃止を見据えた Meshless Istio（Gateway API への移行先）が紹介されています。ただし、**GA と明記されているのは AKS desktop だけ**で、それ以外の各機能の状態は個別の確認が必要です。

- 出典: [Microsoft Open Source Blog](https://opensource.microsoft.com/blog/2026/03/24/whats-new-with-microsoft-in-open-source-and-kubernetes-at-kubecon-cloudnativecon-europe-2026/)

## 4. Build 2026（6月）の目玉

Microsoft Build 2026 は、6月2日（サンフランシスコ）から始まりました。発表が多いので、カテゴリごとに整理します。

![Build 2026 の発表を、AI/Foundry、アプリ基盤、データ、インフラ・セキュリティの4つに分類した図。多くは Preview で、GA 時期は後半に続く](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-first-half/images/img-02-build-2026-map.png)

### AI / Foundry

- **Foundry Agent Service の Hosted agents**：セッション単位のサンドボックスで動く、フレームワーク非依存のマネージドランタイム。公式ブログでは「7月初旬に GA 見込み」とされていました（実際の GA 日は、私は確認できていません）
- **Preview として発表されたもの**：Routines（スケジュール実行）、Toolboxes（ツールと MCP の統一エンドポイント）、Memory、Incoming A2A、Autopilot agents（Entra Agent ID つき）
- **GA**：Foundry Toolkit for VS Code、Voice Live prompt agents
- **Foundry IQ / Web IQ**：サーバーレス検索と統合ナレッジの基盤。Web IQ は、選定された顧客向けの提供でした

### アプリ基盤

- **Azure Functions**：`.agent.md` で定義する **serverless agents runtime（Preview）**、1,400 以上の Managed connectors（Preview）、Go 対応（Preview）
- **Container Apps Sandboxes（Public Preview）**：microVM で分離、サブ秒で起動、suspend/resume とスナップショットに対応。AI が生成したコードを安全に動かす場所として出てきました
- **AKS**：Automatic の managed system node pools と Azure Container Linux が GA。AKS on bare metal は Preview
- **App Service**：Managed Instance は Build 時点で Preview。**8月に GA** しています

### データ

- **Azure HorizonDB**（PostgreSQL 互換）：Public Preview。128TB、最大 3,072 vCore、ゾーン冗長が既定で、DiskANN によるベクトル検索を備えています。**11月の Ignite で GA** になりました
- **Cosmos DB**：Linux Emulator が GA、セマンティックリランキングは Preview
- **Fabric**：graph が GA。アプリのバックエンドとして使う OSS の SDK/CLI「Rayfin」も紹介されました（ステータスは要確認）

### インフラ

- **Azure Cobalt 200 VM**：Cobalt 100 比で最大 50% の性能向上とされ、Build では早期プレビュー。**11月に GA**
- そのほか、Azure Linux 4.0 の Public Preview や Confidential Live Migration なども発表されています

Build の公式ニュースページは、私の環境では取得できなかったので、詳細は各公式ブログ（出典欄）で裏取りしています。

- 出典: [Foundry Blog（Build 2026）](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-build-2026/) / [Functions](https://techcommunity.microsoft.com/blog/appsonazureblog/azure-functions-at-build-2026-update/4524075) / [Container Apps Sandboxes](https://techcommunity.microsoft.com/blog/appsonazureblog/introducing-azure-container-apps-sandboxes-secure-infrastructure-for-agentic-wor/4524131) / [AKS](https://techcommunity.microsoft.com/blog/appsonazureblog/whats-new-in-azure-kubernetes-service-at-microsoft-build-2026/4524862) / [HorizonDB](https://techcommunity.microsoft.com/blog/adforpostgresql/azure-horizondb-enterprise-ready-postgres-engineered-for-the-ai-era/4524094) / [Azure Blog（データ）](https://azure.microsoft.com/en-us/blog/microsoft-build-2026-building-agentic-apps-with-microsoft-fabric-and-microsoft-databases/) / [Cobalt 200](https://azure.microsoft.com/en-us/blog/new-azure-cobalt-200-vms-deliver-50-performance-improvement-fully-optimized-for-modern-agentic-ai-workloads/)

## 5. 見落とすと困る：期限・リタイア

前半に出た「期限」の話もまとめます。新機能より地味ですが、**放置すると後で困る**ものです。

まず、一番影響が大きい Sentinel の話を図にしました。

![Sentinel の Azure ポータル終了は 2027/3/31 に延期。旧期限は 2026/7/1、2026年1月に延期を発表。以後の管理は Defender ポータルのみで、リダイレクトを無効にできるのも 2027/3/31 まで](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-first-half/images/img-06-sentinel-deadline.png)

| 対象 | 内容 | 期限 |
| ---- | ---- | ---- |
| Microsoft Sentinel の Azure ポータル | 管理は Defender ポータルへ。終了日が 2026/7/1 から延期された | **2027/3/31** |
| NP-series VM | 2026/4/2 に告知。RI の新規購入は 4/2 で終了 | 2027/5/31 |
| DCsv2 VM | リタイア済み | 2026/6/30 |
| NVv3 / NVv4 VM | リタイア予定（Learn の記載） | 2026/9/30 |

SOC を運用している人は、Sentinel の延期で「まだ時間がある」と思いがちです。ただ、Learn では、Defender ポータルへのリダイレクトを無効にできるのも 2027/3/31 までと書かれています。移行計画は、今のうちに立てておくのが安心です。

- 出典: [Sentinel の新しいタイムライン](https://techcommunity.microsoft.com/blog/microsoftsentinelblog/update-new-timeline-for-transitioning-sentinel-experience-to-defender-portal/4490464) / [Learn：Sentinel と Defender ポータル](https://learn.microsoft.com/en-us/azure/sentinel/microsoft-sentinel-defender-portal) / [Learn：VM のリタイア](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions)

## 前半の Preview は、その後どうなった？

前半は Preview や「見込み」で終わったものが多かったので、**後半にどうなったか**を図と表にしておきます。

![前半の Preview は後半でどうなったか。Container Apps Express は9月 GA、App Service Managed Instance は8月 GA、HorizonDB は11月 GA、Cobalt 200 VM は11月 GA](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-2026-first-half/images/img-05-preview-to-ga.png)

| 前半の状態 | その後 |
| ---------- | ------ |
| Container Apps Express（5月 Preview） | 9月に GA |
| App Service Managed Instance（Build 時点 Preview） | 8月に GA |
| Azure HorizonDB（Public Preview） | 11月（Ignite）に GA |
| Azure Cobalt 200 VM（早期プレビュー） | 11月（Ignite）に GA、14 リージョン |

後半の詳しい話は、[後半編](https://qiita.com/shahin0809/items/8109cce0f9fed7e4b40a)でまとめています。

## まとめ

- 前半の Azure は、**AI エージェントを本番で動かす部品**（SRE Agent、Agent Framework 1.0、MCP Server 2.0、Foundry Local、GPT-5.5）が出そろった半年だった
- **新規 VNet は既定でプライベート**になった。IaC で新規 VNet を作る人は、アウトバウンドの経路を先に設計しておく
- Build 2026 は、Hosted agents・Container Apps Sandboxes・Functions serverless agents・HorizonDB など、**多くが Preview** での発表。後半に GA が続いた
- GPT-5.5 は GA でも、**既定のクォータは Tier 5/6 のみ**。使うならクォータ申請が必要
- 期限の話は、**Sentinel の Azure ポータル終了（2027/3/31）**が一番大きい

前半を並べてみて、新機能そのものより「**Preview が GA になるまでの追いかけ方**」が大事だな、と感じました。気になるものがあれば、GA 時期と一緒に確認してみてください！

