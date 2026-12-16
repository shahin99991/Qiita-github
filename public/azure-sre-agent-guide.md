---
title: Azure SRE Agent を理解し隊～「学習メモ」
tags:
  - Azure
  - SRE
  - AIエージェント
  - monitor
  - 運用
private: false
updated_at: '2026-12-16T20:45:52+09:00'
id: 836b35a91e1aef2154a5
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

最近話題のSRE Agentを理解したいということで、ドキュメントを見ながら・そしてAIに聞きながら自分の学習用にAIと共にこの記事にまとめました。

今年の Azure アップデートを振り返る記事（[前半](https://qiita.com/shahin0809/items/f56bb06b9c876fb4c4bb)・[後半](https://qiita.com/shahin0809/items/8109cce0f9fed7e4b40a)）を書いていて、**一番「ちゃんと理解したい」と思ったのが Azure SRE Agent** でした。

名前は聞くけど、「Azure Copilot とは何が違うの？」「勝手にリソースをいじられないの？」「料金は？」と、聞かれると答えに詰まる……という人も多いんじゃないでしょうか。私もそうでした。

そこでこの記事では、**公式ドキュメントとブログを読んで、Azure SRE Agent を「仕組み・権限・料金・つまずきポイント」の順に整理**しました。図解多めで、初めての人でも全体像がつかめるようにしています。

:::note warn
この記事は、**Microsoft Learn・公式ブログ・Azure Updates・公式 GitHub のラボを読んで整理したもの**です（情報時点は 2026年12月16日）。**実際のエージェントを作って動かした検証ではありません**。Preview の機能や料金のレートは変わりやすいので、使う前に最新のドキュメントを確認してください。確証が取れなかった点は「要確認」と書いています。
:::

## Azure SRE Agent とは

**Azure SRE Agent は、障害調査や定型の運用作業を手伝ってくれる、運用向けの AI エージェント**です。公式の説明を私なりにまとめると、次の3つをやってくれます。

- Azure リソース・監視ツール・インシデント基盤・ソースコードから**信号を集める**
- **過去の調査と比べる**
- 設定した**権限・実行モード・ポリシーの範囲で**、対応を実行する

![Azure SRE Agent は何をする？左の入口（Azure Monitor アラート、PagerDuty / ServiceNow、スケジュール、チャット）から、中央の SRE Agent が信号を集め、過去の調査と比べ、権限の範囲で対応する。右のつなぐ先は Azure リソース、ログ、コード、Teams・チケット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-01-overview.png)

ポイントは、**「アラートを通知するだけ」ではなく「調べて、原因を絞って、対応まで進める」**ところです。公式の例だと、「メモリの増加傾向を Application Insights で見つけて、GitHub のデプロイイベントと突き合わせて、再起動か HPA の調整を提案する」といった動きです。

- 出典: [Overview（Microsoft Learn）](https://learn.microsoft.com/azure/sre-agent/overview)

### Azure Monitor や Azure Copilot との違い

ここ、一番混乱しやすいところなので整理します。

| もの | 役割 |
| ---- | ---- |
| **Azure Monitor alerts** | 異常を**検知して通知**する仕組み |
| **Azure Copilot の agents** | Azure portal の Copilot から**チャットで呼び出して使う**エージェント群（Troubleshooting、Deployment など） |
| **Azure SRE Agent** | `Microsoft.App/agents` という**独立した Azure リソース**。アラートなどを入口に、**常駐して**調査・対応する |

Azure Monitor のアラートは、SRE Agent の「入口」のひとつです。SRE Agent 側からアラートを acknowledge / close することもできます。

:::note info
SRE Agent と Copilot の agents の違いについては、**公式に並べた比較表は見つけられませんでした**。上の表は、公式ドキュメントの記述から私が読み取った整理です。「SRE Agent は常駐してスケジュール・メモリ・承認フローを持つ」「Copilot の agents はチャットから呼び出す形が基本」という違いです。
:::

### 経緯：2025年の Preview から 2026年3月に GA

SRE Agent は2025年の Build で発表され、Preview として提供されていました。**GA したのは2026年3月**です（Azure Updates の記録も `2026-03`）。2026年の流れを図にするとこうなります。

![Azure SRE Agent の歩み。2025年 Preview、2026年3月 GA、4月 Active flow がトークン課金に、8月 VNet 連携 GA・30日トライアル・Live Reports（Preview）、11月 Ignite で Entra Agent ID・Teams・A2A・AWS/GCP は Preview](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-02-timeline.png)

| 時期 | 内容 | 状態 |
| ---- | ---- | ---- |
| 2025年 | Build で発表、Preview で提供 | （経緯） |
| 2026年3月 | **GA** | ✅ GA |
| 2026年4月 | Active flow（変動課金）がトークンベースに（4/15 から） | 課金モデルの変更 |
| 2026年8月 | **VNet 連携** | ✅ GA |
| 2026年8月 | 30日トライアル | 提供開始 |
| 2026年8月 | Live Reports | 🧪 Public Preview |
| 2026年11月 | Teams 連携、Entra Agent ID、Agent 365、A2A、AWS / GCP コネクタ、Customer Managed Keys | 🧪 Public Preview |
| 2026年11月 | Slack 連携 | 🧪 Private Preview |

:::note warn
「SRE Agent が GA した」＝「**全部の機能が GA**」ではありません。11月の Ignite で出た Teams 連携や Entra Agent ID などは **Preview** です。ここを混同しないようにしてください。
:::

社内利用の実績として、GA の発表では「Microsoft 社内で 1,300 以上のエージェント、35,000 件超のインシデントで利用、20,000 時間超の工数削減」と紹介されています。8月の開発者ブログには「社内 3,000 以上のサービス、150 万件超のインシデント、最大 50% を自律的に解決」という別の数字もあります。**時点が違う数字で、どちらも Microsoft の自己申告**です。

- 出典: [GA 告知](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682) / [Azure Updates 558321](https://www.microsoft.com/releasecommunications/api/v2/azure/558321) / [8月の開発者ブログ](https://developer.microsoft.com/blog/try-azure-sre-agent-with-no-always-on-charges/) / [Ignite 2026 の新機能](https://techcommunity.microsoft.com/blog/appsonazureblog/what%E2%80%99s-new-in-azure-sre-agent-at-microsoft-ignite-2026/4573607)

## 主要な部品を覚える

SRE Agent の設定画面には、見慣れない用語が並びます。先に全体像を押さえておくと、読みやすくなります。

![SRE Agent の主要な部品。Incident platform、Response plan、Custom agents、Skills / Tools / MCP、Knowledge / Memory、Scheduled task](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-03-components.png)

| 部品 | 内容 |
| ---- | ---- |
| **Incident platform** | アラートの入口（Azure Monitor / PagerDuty / ServiceNow）。**同時に有効にできるのは1つだけ** |
| **Response plan** | 重大度・サービス・タイトルなどで振り分け、担当の custom agent と実行モードを指定する |
| **Custom agents** | 専門エージェント。チャットで `/agent` と打って呼び出す。**旧称は subagent**（公式 URL は今も `sub-agents`） |
| **Skills / Tools / MCP** | 手順（Azure CLI や runbook）、Python ツール、外部サービスとの接続。Datadog・Splunk・New Relic・Dynatrace・Elasticsearch のコネクタもある |
| **Knowledge / Memory** | runbook などの知識と、過去の調査から学んだ内容 |
| **Scheduled task** | 自然言語で書く定期タスク（cron 式も可） |
| **Agent hooks** | ツール実行の前後や停止時に allow / deny を判定する。Administrator だけが作れる |

### Memory の仕組みがちょっと面白い

スレッドが静かになってから約30分後に、**Session insight**（症状、解決手順、根本原因、避けるべき落とし穴）を自動で生成して、次回以降の調査に使います。手動で覚えさせたいときは、チャットでこう書きます。

```text
#remember Production uses 3 AKS clusters in West US 2
```

`#remember` / `#retrieve` / `#forget` で、事実を保存・検索・削除できます。

:::note warn
スレッドを削除しても、**そこから学んだメモリはエージェントを削除するまで残ることがあります**。機密性の高い内容を扱うときは気をつけてください。
:::

- 出典: [Incident platforms](https://learn.microsoft.com/azure/sre-agent/incident-platforms) / [Custom agents](https://learn.microsoft.com/azure/sre-agent/sub-agents) / [Memory](https://learn.microsoft.com/azure/sre-agent/memory)

## アラート1件がどう処理されるか

Azure Monitor を入口にした場合の流れです。

![アラート1件の流れ。1 検知、2 振り分け、3 調査、4 提案または実行、5 報告。承認できるのは SRE Agent Administrator。同じアラートルールの再発火は1つのスレッドにまとまる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-04-alert-flow.png)

1. **検知**：Azure Monitor がアラートを発火する
2. **振り分け**：Response plan が、担当の custom agent と実行モードを決める
3. **調査**：ログ・メトリクス・変更履歴（Activity Log）・コードなどを確認する
4. **提案 / 実行**：Review モードなら承認待ち、Autonomous モードならそのまま実行する
5. **報告**：スレッドに要約が残り、チケットや Teams にも連携できる

アラートのスキャン仕様も公式に書かれています。

- **1分間隔**でスキャンする
- 同じアラートルールの再発火は、**7日前まで遡って1つのスレッドにまとめる**
- 再調査のクールダウンは、既定で**3時間**（1〜24時間で変更可）

通知の洪水にならない配慮がされているのは、地味にありがたいです。

- 出典: [Azure Monitor alerts（SRE Agent）](https://learn.microsoft.com/azure/sre-agent/azure-monitor-alerts)

## 実行モードと権限：勝手にいじられない？

一番気になるのはここだと思います。結論から言うと、**権限は3つのレイヤーで制御されています**。

![実行モードと権限の3レイヤー。Review と Autonomous は response plan と scheduled task ごとに設定。ユーザーロール、実行モード、エージェントの権限の3段。リソースグループスコープが既定の推奨](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-05-modes-permissions.png)

### 実行モード：Review と Autonomous

| モード | 動き |
| ------ | ---- |
| **Review** | 提案して**承認を待つ** |
| **Autonomous** | **すぐ実行して報告**する |

モードは**エージェント全体ではなく、response plan と scheduled task ごと**に設定します。そして、Review の承認ボタンが出るのは **Azure インフラへの書き込み操作（Azure CLI / ARM）だけ**です。メール送信や Teams 投稿は、Hooks や Tool access policies で別途コントロールします。承認できるのは **SRE Agent Administrator のみ**です。

### ユーザーロールとエージェントの権限

- **ユーザーロール**：Reader / Standard User / Author / Administrator の4つ
- **エージェントの権限**：エージェントに付くマネージド ID への RBAC。権限レベルは **Reader**（読み取り中心）と **Privileged**（リソース種別ごとに Contributor 系を追加）から選ぶ
- 常に付くロールは、リソースグループスコープの Reader・Log Analytics Reader・Monitoring Reader と、サブスクリプションスコープの Monitoring Contributor
- 公式は「**リソースグループスコープを既定にする**」ことを推奨している。サブスクリプションや管理グループにすると、継承で影響範囲が広がる

エージェントの権限が足りない書き込みは、**OBO（On-Behalf-Of）**で Administrator の資格情報を一時的に借りて実行します。資格情報は保持されません。

### Tool access policies

ツールごとに **allow / ask / deny** を設定できます。評価順は、Hooks → Tool access policies → Default approval → Run modes の順です。

:::note warn
公式ドキュメントによると、**ユーザー定義の Hook の allow は、Global の deny も上書きします**。Hook を作れるのは Administrator だけですが、設計するときは意識しておいたほうがいいポイントです。
:::

### 実行環境の隔離

セキュリティの概要では、エージェントごとに専用のサンドボックス（micro VM）が割り当てられ、認証情報を扱う Identity sidecar と通信を扱う Network proxy は**推論側とは別サービス**だと説明されています。認証情報が推論側に渡らない作りです。

- 出典: [Run modes](https://learn.microsoft.com/azure/sre-agent/run-modes) / [Agent permissions](https://learn.microsoft.com/azure/sre-agent/permissions) / [Tool access policies](https://learn.microsoft.com/azure/sre-agent/tool-access-policies) / [Security overview](https://learn.microsoft.com/azure/sre-agent/security-overview)

## 入口とできること

### 入口（トリガー）

- **インシデント基盤**：Azure Monitor alerts、PagerDuty、ServiceNow
- **スケジュール**：自然言語で書く定期タスク
- **HTTP trigger**：自社システムから webhook で起動
- **Connector Triggers（Preview）**：Outlook メール、GitHub issue、Azure DevOps work item から起動
- **チャット**：ポータルから直接。Azure CLI や Container Apps ポータル、Grafana からも呼べる（いずれも Public Preview）

### できること

1. **インシデント調査と原因分析（RCA）**
2. **ServiceNow / PagerDuty などへ、調査サマリを事前入力してチケット作成**
3. **スケジュールタスク**：ヘルスチェック、コストの異常、証明書の期限、構成ドリフト、デプロイ検証など
4. **コード修正の PR 作成**：Learn のチュートリアルに「Try creating a pull request (preview)」の手順がある。現在の GA / Preview の扱いは**要確認**
5. **Live Reports（Public Preview）**：チャットで作る運用ビュー。開くたびに最新データで更新される

スケジュールタスクの公式例は、こんな感じです。

```text
Review the health of all container apps in resource group prod-apps.
Report any apps with restarts in the last 24 hours, memory usage above 80%, or error rates above 1%.
Compare current error rates to last week's average.
```

### AWS / GCP も見られる（Preview）

2026年11月に、**AWS と Google Cloud の組み込みコネクタが Public Preview** になりました。認証は Azure のマネージド ID からのフェデレーション（AWS は IAM ロールの Assume、GCP は Workload Identity Federation）なので、**アクセスキーは不要**です。GCP 側の接続は Read から始まり、Write を選んでも GCP 側の IAM 権限は増えません。

- 出典: [Evaluate](https://learn.microsoft.com/azure/sre-agent/evaluate) / [Scheduled tasks](https://learn.microsoft.com/azure/sre-agent/scheduled-tasks) / [AWS / GCP 対応のブログ](https://techcommunity.microsoft.com/blog/appsonazureblog/azure-sre-agent-now-natively-supports-aws-and-google-cloud/4569556)

## セットアップの流れ

ポータルでの作成手順を、Learn の「Create and set up」から要点だけ整理します。

**前提**

- 有効なサブスクリプション
- 作成する人のロールは **Owner、または Contributor + User Access Administrator**
- Azure リソースを接続するスコープでは、Owner か User Access Administrator が必要
- ブラウザから `*.azuresre.ai` に到達できること

**手順**

1. [sre.azure.com](https://sre.azure.com) にサインインして **Create agent** を選ぶ
2. サブスクリプション、リソースグループ、エージェント名、**リージョン**、モデルプロバイダ（Azure OpenAI / Anthropic）、Application Insights を入力する
3. Review して Create する（デプロイは通常 **2〜5分**）
4. **Set up your agent** で、コード（GitHub / Azure DevOps / GitLab）、ログ（Azure Data Explorer / Log Analytics / Application Insights）、Azure リソース、インシデント基盤を接続する
5. 動作確認として、`Check for any errors in the last 24 hours` を送ってみる

作成時には、**システム割り当てとユーザー割り当ての両方のマネージド ID**、エージェント本体、（「Create new」を選んだ場合は）Application Insights と Log Analytics ワークスペースが作られます。

**リージョン**は22か所で、日本は **Japan East / Japan West** です。リージョンは**作成後に変更できません**。管理対象のリソースは、リージョンやサブスクリプションをまたいで扱えます。

:::note info
公式は、本番に近い運用では「**まず Review モードで2〜4週間観察して、毎回承認しているパターンだけを Autonomous に切り替える**」ことを推奨しています。これはそのまま真似したい進め方です。
:::

- 出典: [Create and set up](https://learn.microsoft.com/azure/sre-agent/create-and-set-up) / [Supported regions](https://learn.microsoft.com/azure/sre-agent/supported-regions)

## 公式ラボで試すなら

自分で試すなら、公式 GitHub の **starter-lab** が一番手軽です（約40分、`azd up` ひとつでデプロイ）。サンプルの食品注文アプリ「Grubify」と、HTTP 5xx のアラート、runbook、3つの custom agent（`incident-handler` / `code-analyzer` / `issue-triager`）がまとめて作られます。

![公式ラボで試す流れ（約40分）。1 azd up でデプロイ、2 sre.azure.com で接続を確認、3 break-app.sh で障害を起こす、4 チャットで調査させる、5 azd down --purge で削除。作成から削除まで Always-on が課金される](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-06-starter-lab.png)

**必要なもの**：Azure CLI 2.60+、Azure Developer CLI 1.9+、Python 3.10+、Owner ロールのあるサブスクリプション。

```bash
# 事前にリソースプロバイダを登録
az provider register -n Microsoft.App --wait

# ラボを取得してセットアップ
git clone https://github.com/microsoft/sre-agent.git
cd sre-agent/labs/starter-lab
bash scripts/setup.sh
```

デプロイ後は、`sre.azure.com` の Full Setup で、Code・Incidents・Azure resources・Knowledge が接続されているか確認します。そのうえで、わざと障害を起こします。

```bash
bash scripts/break-app.sh
```

Grubify の「Add to Cart」が動かなくなったら、**新しいチャットで `/` を打ってカスタムエージェントを選び**、公式の例どおりに聞いてみます。

```text
The Grubify API is not responding — specifically the "Add to Cart" is failing.
Can you investigate, find the root cause, and create a GitHub issue with your detailed findings?
```

> GitHub Issue の作成はシナリオ2（GitHub 連携あり）の手順です。連携しなくても、調査と緩和策の提案は試せます（シナリオ1）。

緩和策を実行させたいときは、`Can you mitigate this issue?` と続けます。アラート起点の自律調査は、ラボの説明によると **10〜15分後**に Activities > Incidents で見られます。

終わったら**必ず削除**します。次の「料金」の章を読むと、理由が分かります。

```bash
azd down --purge
```

:::note info
ここで紹介したコマンドは、公式ラボの README に書かれている手順です。**私自身は、このラボを実行して動作を確認したわけではありません**。実行する前に、README の最新の内容を確認してください。
:::

- 出典: [microsoft/sre-agent の starter-lab](https://github.com/microsoft/sre-agent/tree/main/labs/starter-lab)

## 料金：2本立て＋「Stop では止まらない」

SRE Agent の料金は、**AAU（Azure Agent Unit）**という単位で計算されます。構造は2本立てです。

![料金は2本立て。Always-on は4 AAU / エージェント・時間で作成から削除まで課金、Stop しても止まらない。Active flow はトークン課金で4月15日から、承認待ちの時間は課金されない。Stop・Delete・月次上限到達の違いの表。新規顧客は30日間 Always-on 免除](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-07-billing.png)

| 種類 | 内容 |
| ---- | ---- |
| **Always-on flow（固定）** | **4 AAU / エージェント・時間**。エージェントを**作ってから削除するまで**課金される。実際に処理しているかどうかは関係ない |
| **Active flow（変動）** | 2026年4月15日から**トークンベース**。入力・出力・キャッシュ読み取り・キャッシュ書き込みを別々に計測。承認待ちの時間は課金されない。月初にリセット |

公式の料金ページには、アクション別の挙動が表で載っています。

| アクション | Active flow | Always-on |
| ---------- | ----------- | --------- |
| **Stop**（エージェントを停止） | 止まる | **課金が続く** |
| **Delete**（エージェントを削除） | 止まる | 止まる |
| 月次の上限に到達 | 止まる | **課金が続く** |

**Always-on を止めたいなら、削除するしかありません。** 検証で作ったエージェントを「止めただけ」で放置すると、固定費がかかり続けます。

### Active flow の目安

公式は、モデル別のシナリオ例を載せています。

| シナリオ | Claude Opus 4.6 | GPT 5.3 Codex |
| -------- | --------------- | ------------- |
| 簡単な質問 | 約 3.8 AAU | 約 1.3 AAU |
| インシデント調査 | 約 35.3 AAU | 約 11.7 AAU |
| 修復まで | 約 86.5 AAU | 約 30.1 AAU |

選ぶモデルで、**同じ調査でも消費量が3倍近く変わる**のが分かります。なお、現行のドキュメントにはさらに新しいモデル名の行もあり、レートは頻繁に更新されます。**最新のレート表は、公式の料金ページで確認してください**。

### 月次の上限（予算）

Active flow には月次の上限を設定できます（最小 500、最大 1,000,000 AAU）。上限に達するとチャットや操作ができなくなります。引き上げはすぐ反映され、引き下げは翌月からです。

### 30日トライアル

2026年8月から、**新規顧客向けに Always-on を30日間免除**するトライアルが始まりました。

- 1アカウント最大3エージェント
- **Always-on が免除されるだけで、Active flow は課金される**
- 期間が終わると、**確認なしで Always-on の課金が自動で始まる**。続けないなら期限前に削除する
- 削除したエージェントも、3つの枠に数えられる

:::note warn
トライアルの期間の数え方は、**開発者ブログは「各エージェントごとに30日」、Evaluate ページは「最初のエージェント作成日から30日」と書いていて、記述が食い違っています**（要確認）。安全のため、短い方（最初の作成日から30日）で計画しておくのがおすすめです。
:::

:::note info
1 AAU あたりの金額は、私は取得できていません。**円やドルに換算する場合は、[Azure の料金ページ](https://azure.microsoft.com/pricing/details/sre-agent/)で最新の単価を確認してください**。
:::

- 出典: [Pricing and billing](https://learn.microsoft.com/azure/sre-agent/pricing-billing) / [Active flow の課金モデル更新](https://techcommunity.microsoft.com/blog/appsonazureblog/an-update-to-the-active-flow-billing-model-for-azure-sre-agent/4507866) / [Evaluate](https://learn.microsoft.com/azure/sre-agent/evaluate)

## つまずきやすい6つのポイント

公式ドキュメントを読んでいて、「ここは事前に知っていないと困りそう」と感じたものを6つに絞りました。

![つまずきやすい6つのポイント。Autonomous が既定になる場所、Quickstart plan が残る、Stop では課金が止まらない、トライアル終了で自動課金、Author だけではチャット不可、Anthropic はデータがグローバル処理。本番では Review で2〜4週間観察してから](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/azure-sre-agent-guide/images/img-08-pitfalls.png)

### 1. 「既定は Review」と思い込むと危ない

エージェント全体の既定は **Review** です。ところが、**response plan や scheduled task を新しく作ったときの既定は Autonomous** です。さらに、最初から入っている `quickstart_handler` も Autonomous で、Azure Monitor の Sev0〜2 や PagerDuty の P1 を処理します。**本番では、作成時にモードを必ず確認**してください。

### 2. Quickstart plan を消し忘れる

自作の response plan と並走して、**誤ったエージェントに振り分けたり、二重に処理したり**します。作成後に削除するよう、公式も促しています。

### 3. Stop では課金が止まらない

前の章のとおりです。止めるなら Delete です。

### 4. トライアルが終わったら勝手に課金される

確認画面は出ません。続けない場合は、期限の前に削除します。

### 5. Author ロールだけではチャットできない

SRE Agent Author だけでは、チャットやナレッジのアップロードに必要な権限（`memory/write` や `threads/write`）が足りません。**Standard User と併用**します。Azure の Owner / Contributor も、SRE Agent のデータ操作の権限は代わりになりません。権限が足りないと 403（本文が空のこともある）が返ります。

### 6. モデルの選び方でデータの扱いが変わる

**Anthropic を選ぶと、データがグローバルに処理されることがあり、EU Data Boundary の対象外**です。EU / EFTA / UK では Azure OpenAI が既定で、Anthropic は明示的に選ぶ形になっています。政府・ソブリンクラウドでは、Anthropic は使えません。

### そのほかの注意点

- **インシデント基盤は、同時に1つだけ**有効にできる
- **VNet 連携は egress のみ**。inbound（プライベートエンドポイント）は未対応で、コネクタの通信は VNet を通らない
- 会話履歴（プロンプト、応答、ツール結果の抜粋や要約）は、**選んだリージョンに保存され、自動削除されない**
- **Customer Lockbox は現時点で非対応**
- ナレッジファイルの上限が、**ドキュメントのページ間で食い違っている**（Custom agents のページは 50 MB/ファイル・最大 1,000 ファイル、Memory のページは 16 MB/ファイル）。要確認

- 出典: [Run modes](https://learn.microsoft.com/azure/sre-agent/run-modes) / [Permissions](https://learn.microsoft.com/azure/sre-agent/permissions) / [Data privacy](https://learn.microsoft.com/azure/sre-agent/data-privacy) / [Network integration](https://learn.microsoft.com/azure/sre-agent/network-integration)

## まとめ

- Azure SRE Agent は、**アラートなどを入口に、調べて原因を絞り、権限の範囲で対応まで進める運用エージェント**。2025年の Preview を経て、**2026年3月に GA**
- 主な部品は、**Incident platform・Response plan・Custom agents・Skills / Tools / MCP・Knowledge / Memory・Scheduled task**
- 権限は **ユーザーロール・実行モード（Review / Autonomous）・エージェントの権限** の3レイヤー。まず **Review で2〜4週間観察**してから Autonomous へ
- 料金は **Always-on（4 AAU / 時間、削除するまで）＋ Active flow（トークン課金）**。**Stop では止まらず、止めるなら Delete**
- 11月の Teams 連携・Entra Agent ID・A2A・AWS / GCP などは **Preview**。GA と混同しない
- 試すなら公式の **starter-lab**。終わったら `azd down --purge` を忘れない

調べていて一番「なるほど」と思ったのは、**「AI に任せる」ではなく「権限と承認の設計を先に決める」前提で作られている**ところでした。気になる人は、まず Review モードで、読み取り中心の権限から試してみるのが安心だと思います！

私自身も、実際に動かして気づいたことは、また別の記事でまとめたいです。

## 参考

**公式ドキュメント**

- [Azure SRE Agent の概要](https://learn.microsoft.com/azure/sre-agent/overview)
- [Create and set up](https://learn.microsoft.com/azure/sre-agent/create-and-set-up)
- [Run modes](https://learn.microsoft.com/azure/sre-agent/run-modes)
- [Agent permissions](https://learn.microsoft.com/azure/sre-agent/permissions)
- [Pricing and billing](https://learn.microsoft.com/azure/sre-agent/pricing-billing)
- [Evaluate（トライアル・入口）](https://learn.microsoft.com/azure/sre-agent/evaluate)
- [Data privacy](https://learn.microsoft.com/azure/sre-agent/data-privacy)
- [Supported regions](https://learn.microsoft.com/azure/sre-agent/supported-regions)
- [Agents in Azure Copilot](https://learn.microsoft.com/azure/copilot/agents-preview)
- [Azure の料金ページ（SRE Agent）](https://azure.microsoft.com/pricing/details/sre-agent/)

**公式ブログ・リリース**

- [GA の発表（2026-03-10）](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682)
- [Azure Updates：GA（558321）](https://www.microsoft.com/releasecommunications/api/v2/azure/558321)
- [Azure Updates：VNet 連携 GA（569695）](https://www.microsoft.com/releasecommunications/api/v2/azure/569695)
- [Active flow の課金モデル更新](https://techcommunity.microsoft.com/blog/appsonazureblog/an-update-to-the-active-flow-billing-model-for-azure-sre-agent/4507866)
- [Ignite 2026 の新機能](https://techcommunity.microsoft.com/blog/appsonazureblog/what%E2%80%99s-new-in-azure-sre-agent-at-microsoft-ignite-2026/4573607)
- [Live Reports](https://techcommunity.microsoft.com/blog/appsonazureblog/azure-sre-agent-introducing-live-reports/4549732)

**ラボ**

- [microsoft/sre-agent（GitHub）](https://github.com/microsoft/sre-agent)
- [starter-lab](https://github.com/microsoft/sre-agent/tree/main/labs/starter-lab)

