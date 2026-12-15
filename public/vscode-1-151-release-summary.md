---
title: >-
  VS Code 1.151 速報まとめ：GitHub environments が GA・Automations はクライアントなしで動く・Markdown
  は図のまま編集
tags:
  - VSCode
  - GitHubCopilot
  - AIエージェント
  - GitHub
  - アップデート
private: false
updated_at: '2026-12-15T22:42:38+09:00'
id: 0bd4177f6fee39348736
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ１５日目です！

この記事は、[VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops) の記事です。


2026年12月15日に、**VS Code 1.151** がリリースされました。今回も**速報まとめ**です。公式のリリースノートと関連ドキュメントを読んで、「何が変わったか」「設定名は何か」「気をつけたい点」をコンパクトに整理しました。

前回の [VS Code 1.150 速報まとめ](https://qiita.com/shahin0809/items/60129e68dfbc866648f2) と同じく、**実際に触っての検証は、これから機能ごとの記事で出していきます**。この記事は、リリースノートとドキュメントをもとにした整理です。次の記事から検証/解説等をそれぞれしていこうと思っています。今回は速報ということで全体まとめです(^▽^)

:::note warn
1.151 の注目機能の多くは **Preview / Experimental** で、既定は off です。設定名や画面の文言は、今後変わる可能性があります。
:::

公式のリリースノートは、今週のテーマをこう書いています。

> This week, keep agent work moving when you switch devices or disconnect, and spend less time writing Markdown syntax.
>
> （出典: [Visual Studio Code 1.151](https://code.visualstudio.com/updates/v1_151)）

「デバイスを切り替えても、切断しても、エージェントの仕事を止めない」と「Markdown の記法を書く時間を減らす」の2本立てです。

## 今回のテーマは「つなぎっぱなし」をやめること

![エージェントのセッションは自宅の PC（ホスト）で動き、別のパソコン・ブラウザ・GitHub Mobile から続きができる。クライアントを閉じても予約タスクは動くが、ホストはオンラインでスリープしていないことが条件、という図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-151-release-summary/images/img-01-keep-running.png)

1.151 のエージェント関連は、ほとんどがこの図に当てはまります。

- **GitHub environments（GA）**：開発マシンを共有して、別のデバイスからセッションの続きをやる
- **Automations（Preview）**：予約タスクを、クライアントがいなくても走らせる

どちらも条件は同じで、**エージェントが動くホストの PC が、起きていてオンラインであること**です。「PC を閉じても大丈夫」ではなく、「**手元のクライアントを閉じても大丈夫**」と読むと、誤解がありません。

## 1. GitHub environments が GA

![GitHub environments の仕組み。左のクライアント（Agents ウィンドウ、ブラウザ版 Agents、GitHub Mobile など）と右のホスト（プロジェクト、ツール、セッションの実行）を、中央の GitHub が仲介する。会話内容は E2E 暗号化されない、ホストはオンラインのまま、という注意書き付き](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-151-release-summary/images/img-02-github-environments.png)

**GitHub environments** は、開発マシンを共有して、別のデバイス（GitHub Mobile など）から、エージェントのセッションを続けられる機能です。1.151 で **GA** になりました。

押さえておきたいのは、次の3点です。

- セッションは**ホストのマシンで動き続ける**。クライアントに、プロジェクトやセッションが移るわけではない
- 共有できるのは、**Agent Host ベースのセッション**（Copilot など）。**Local harness のセッションは対象外**
- 「GitHub environment」は、GitHub Actions のデプロイ環境とは**別の機能**

### 使い方の流れ（ドキュメントより）

**ホスト側（エージェントが動くマシン）**

1. Agents ウィンドウを開く
2. タイトルバーの **Remote Connections**（アンテナのアイコン）から **GitHub Environments** を選ぶ

**クライアント側（続きを操作するマシン）**

1. ホストと**同じ GitHub アカウント**でサインインする
2. Agents ウィンドウで、コマンドパレットから `Agents: Manage Remote Environments` を実行する
3. ホストの行で **Connect** を選ぶ
4. セッション一覧から、**既存のセッションを選ぶ**

ここで引っかかりそうなのが、4番です。**ホストに接続しただけでは、会話は開きません**。続きをやるときは、既存のセッションを選ぶ必要があります（新しいプロンプトとして送ると、別のタスクになります）。

ホストがスリープするとセッションが止まるので、ドキュメントでは、ホスト側の設定 `sessions.keepAwakeWhileWorking` も紹介されています。Agent Host のチャットが動いている間、アイドルスリープを防ぐ設定で、**クライアントではなくホストで**設定します。

:::note warn
共有する前に、セキュリティの説明を読んでおくのがおすすめです。ドキュメントには、次のように書かれています。

- 接続したクライアントは、会話だけでなく、ホストのセッション・ツール・ワークスペースのリソースに**所有者と同等のアクセス**を持つ
- セッションの操作は、カタログと履歴の保存のために **GitHub にミラーされ**、会話内容は **E2E 暗号化されない**

共有をやめるときは、ホストの **Remote Connections > Off** です。ただし、これは**実行中のタスクを止めません**。
:::

## 2. Automations：別マシンから管理、クライアントなしで実行（Preview）

Automations まわりで、Preview の設定が2つ入りました。どちらも**既定は off**です。

| 設定 | 何をする |
| ---- | -------- |
| `chat.automations.githubEnvironments.enabled` | GitHub environment として共有したホストの Automations を、クライアントから管理する |
| `chat.automations.runInBackground` | クライアントが接続していなくても、予約された Automations を実行する |

```json
{
  "chat.automations.githubEnvironments.enabled": true,
  "chat.automations.runInBackground": true
}
```

### ホストの Automations を、別のマシンから管理する

`chat.automations.githubEnvironments.enabled` を使うと、ホストで設定・稼働している Automations を、クライアントの新規セッション画面から管理できます。ホストのフォルダーを追加して、その Automations を操作する流れです。

ドキュメントの注意点は、次のとおりです。

- **ホストとクライアントの両方**で有効にする。ホストは、**明示的な `true`** が必要
- Automations は、**ホストの認証情報・ワークスペース・ツール**で動く
- 操作できるのは、**クライアントに共有済みのフォルダー**だけ
- **ワークスペースなし（Chat）の Automations** や、**過去のセッションを継続する設定の Automations** は、この経由では実行・編集できない

### クライアントなしで、予約タスクを走らせる

![予約実行にクライアントが要らなくなったという図。これまでは、9:00 の予約があってもクライアント未接続だと実行されない。1.151 では chat.automations.runInBackground を有効にすると、code agent host が裏で起動して、クライアントがいなくても実行される。ホストの PC が起きている間だけ動く](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-151-release-summary/images/img-03-run-in-background.png)

これまでは、予約された Automations を実行するために、**クライアントを接続しておく**必要がありました。`chat.automations.runInBackground` を有効にすると、`code agent host` で起動したホストが、クライアントがいなくても予約タスクを処理します。

ここは、リリースノートの短い説明だけだと、誤解しやすいところです。ドキュメントを読むと、次のことが書かれています。

- 対象は、`code agent host` で起動したホストや、**SSH・開発トンネル**のホストなどの **Agent Host サーバー**
- 既定では、最後のクライアントが切断してから**約5分で、サーバーが止まる**。この設定は、それを止めて**起動したままにする**もの
- 有効な予約 Automations が残っている間（終了日までに次の実行がある間）や、実行中の間は、サーバーが動き続ける
- **スリープしている PC は起こさない**。止まったホストも再起動しない
- **デスクトップ版 VS Code を終了したあとの、ローカルの Agent Host は、動かし続けない**

つまり、「VS Code を閉じても、自分の PC で予約タスクが走り続ける」とは書かれていません。**ホストとして動かし続けるマシン（常時起動の PC や、リモートのサーバー）**を用意する使い方が、想定されています。

### 似た機能との違い

予約系の機能が増えたので、整理しておきます。

| 方法 | どこで動く | クライアントは？ | 主な条件 |
| ---- | ---------- | ---------------- | -------- |
| Send Later（Experimental） | ローカルのみ | 要（リモートのセッションには使えない） | PC を起こしておく。Agent Host を動かしておく |
| ローカル Automations | ローカル | Agent Host の予約は、Agent Host プロセスが必要。それ以外は VS Code ウィンドウが必要 | PC を起こしておく |
| ＋ `runInBackground`（Preview） | Agent Host サーバー | **不要** | ホストの PC が起動していること |
| クラウド Automations | GitHub | **不要**（PC の電源が切れていても動く） | 対象になる private リポジトリと、プラン・組織の許可 |

Send Later は [1.147 の記事](https://qiita.com/shahin0809/items/e6cbd71914171b8b6b49)、クラウドで動かす話は [1.144 の記事](https://qiita.com/shahin0809/items/26e401dc28c1ca60d8c7) で書いています。「PC を完全に切ってもいい」なら、今回の `runInBackground` ではなく、**クラウド Automations** が向いていそうです。

ちなみに、Automations は、チャットで `/automate` を使って作れます。ドキュメントの例では、**無効の状態で保存してもらって、あとで確認してから有効にする**頼み方が紹介されています。

```text
/automate Create a local automation for this workspace that runs daily
at 9:00 AM in my local time zone.
Summarize commits from the last 24 hours, grouped by feature, fix, and maintenance.
Return the summary in the session. Do not modify files.
Save the automation disabled so I can review it before enabling scheduled runs.
```

## 3. エージェント：ハンドオフ、Apple container、Programmatic tool calling

### カスタムエージェントのハンドオフ（Experimental）

![カスタムエージェントのハンドオフの流れ。Planner が計画を作り、Hand Off カードで Start Implementation か Continue in Agent Mode を選ぶと、同じチャットのまま Implementer が計画どおりに実装してテストを回す](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-151-release-summary/images/img-04-handoff-flow.png)

`chat.agentHost.handoffs.enabled` を有効にすると、**Agent Host ベースのハーネス**で、カスタムエージェントのハンドオフが使えます。Local harness にあった機能の、Agent Host 版です。Planner が計画を作って、**同じチャットのまま** Implementer に引き継ぐ、といった使い方です。

カスタムエージェントの定義の中で、`request_agent_handoff` ツールを呼ぶように書きます。リリースノートの例は、次のとおりです。

```markdown
---
name: Planner
description: Write implementation plans without editing files.
---

Research the request and present an implementation plan. Do not edit files.

When the plan is complete, call the `request_agent_handoff` tool with the question
"The plan is ready. How do you want to continue?" and these choices:

- Label: Start Implementation. Agent: Implementer. Prompt: Implement the plan above and run the relevant tests. Model: <optional model ID or exact name available in this chat>.
- Label: Continue in Agent Mode. Agent: agent. Prompt: Implement the plan above.
```

ドキュメントには、ほかにも次のルールがあります。

- 1回の呼び出しで出せる選択肢は **1〜5個**。引き継ぎ先は、**同じセッションで使えるカスタムエージェント**か、既定の `agent`
- モデルは**省略できる**（省略すると、今のモデルのまま）。指定したモデルが使えないと、選択肢は出ない
- **対話できる最上位のチャットだけ**。サブエージェント内や、Autopilot のように確認できないチャットでは出ない
- 選択すると、**すぐにプロンプトが送られる**（下書きだけにするハンドオフは未対応）
- 設定を変えたあとは、**新しいチャットを始める**

Local harness は 2027年2月に削除される予定なので（あとで触れます）、ハンドオフを使っている人は、移行先として覚えておくとよさそうです。

### Apple container で Dev Container を動かす（Experimental）

![Dev Container のコンテナエンジンの比較表。Docker は既定でターミナルのサンドボックスが使える。WSL containers は Windows 向けで Docker 不要、サンドボックスは使えない。Apple container は macOS 26 以降の Apple silicon 向けで Docker 不要、サンドボックスは使えず、Docker Compose 構成は非対応](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-151-release-summary/images/img-05-container-engines.png)

Apple silicon の Mac（**macOS 26 以降**）では、Agents ウィンドウの Dev Container を、Docker なしで **Apple container**（Apple の `container` CLI）で動かせます。

```json
{
  "chat.agentHost.devContainer.appleContainer.enabled": true,
  "chat.agentHost.devContainer.containerEngine": "appleContainer"
}
```

- インストールは、コマンドパレットの `Agents: Install Apple Container`。**管理者パスワード**を求められる
- 初回は、Linux カーネルのダウンロードが入るので、**最初のコンテナ起動は遅めになる**
- **Docker Compose 構成（`dockerComposeFile`）と、ターミナルのサンドボックスは非対応**
- `containerEngine` は、`docker`（既定）・`wslc`・`appleContainer`・`ask` から選べる。**作成済みのコンテナは、エンジンを引き継がない**（設定を変えても、移行されない）

サンドボックスが必要な作業は、Docker を使うことになります。サンドボックスと Dev Container の関係は、[1.148 の記事](https://qiita.com/shahin0809/items/05a6c7431ee7e5b6e520) にまとめています。

### Programmatic tool calling（Preview）

![Programmatic tool calling の比較図。これまではツールを呼ぶたびにモデルへ往復していた。1.151 では、モデルが短い JavaScript のプログラムを書き、run_program がローカルでツールを順番に実行して、最終結果だけをモデルへ返す。権限・フック・サンドボックスはいつもどおり適用される](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-151-release-summary/images/img-06-programmatic-tool-calling.png)

`chat.copilot.programmaticToolCalling.enabled`（既定は off）を有効にすると、Copilot が**短い JavaScript のプログラム**を書いて、`run_program` ツールで実行できるようになります。依存した呼び出しをつないだり、項目を回したり、大きな出力を絞ったりして、**最終結果だけ**をモデルに返します。

- プログラムは、**ローカルの制限された環境**で動く
- プログラムの中の各ツール呼び出しにも、**通常の権限・フック・サンドボックスの設定**が適用される
- 新規セッションと、再開したセッションに適用される

GitHub Docs には、向き不向きも書かれています。

- **向いている**：多数の項目に同じ呼び出しを繰り返す、結果をページ送りして絞る、数えたりグループ化したりする
- **向いていない**：1〜2回で済む検索、終わりの見えない探索、1ステップずつ承認したい重要な操作
- 有効にすると、`run_program` の定義が**毎回のリクエストに入る**ので、**小さなオーバーヘッド**がある
- **実行前に、プログラムのコードを読む**ことが勧められている

この機能は、12月10日に GitHub 側の [changelog](https://github.blog/changelog/2026-12-10-programmatic-tool-calling-in-github-copilot/) で先に発表されていて、Copilot アプリや Copilot CLI でも使えます。

### 小ネタ

- **Quick chats をまとめて完了**：Chats ヘッダーにホバーして **Mark All as Done**（右クリックメニューからも可）。**Done から元に戻せる**
- **エディタ内のエージェント支援テスト**：Test Explorer・Test Results・Failure Peek の **Add to Chat** で、失敗や実行結果をそのまま添付できる。**Fix Test Failure** で、エージェントに調査と修正を頼める。対応するテスト拡張があれば、`runTests` ツールでテストの実行とカバレッジ収集もできる

## 4. 画像生成が GA

[1.144 で Preview](https://code.visualstudio.com/updates/v1_144#_image-generation-in-copilot-preview) として入った Copilot の画像生成が、**GA** になりました。Copilot のハーネスのセッションで、欲しい画像を説明すると、プロジェクトで使えるファイルとして出してくれます。

- **生成**：既定のモデルは **GPT Image 2.5 Flare**。会話の中でプレビューされて、保存したり、プロジェクトに追加してもらったりできる
- **修正**：同じ会話で編集を頼める。既存の画像を添付して、変更点を伝えることもできる
- **ラベル**：`chat.copilot.imageGeneration.watermark` を有効にすると、**「Made with AI」の透かし**を入れるよう依頼できる
- **無効化**：`chat.copilot.imageGeneration.model` を `off` にする

対象は、Copilot Pro・Pro+・Business・Enterprise です。**セッションのモデルとは別に課金**されて、**AI credits を消費**します。組織やエンタープライズの管理者が、アクセスを管理する方法は、[GitHub Docs](https://docs.github.com/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/image-generation) にまとまっています。

ちなみに、この記事の図解は、画像生成で作りました。画像の中の日本語は、崩れていないか、1枚ずつ目視で確認しています。

## 5. エディタ：Markdown の挿入と、Mermaid の直接編集

![Markdown エディタの2つの新機能。左は、空行のガターの + から表・コードブロック・Mermaid 図・Blocks を挿入するメニュー。右は、Mermaid のフローチャートを、ダブルクリックでラベル編集、ドラッグで接続、ソースは自動で更新する編集（Experimental）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-151-release-summary/images/img-07-markdown-editor.png)

### ガターから、表・コードブロック・Mermaid を挿入

`markdown.editor.insertActions.enabled` を有効にすると、Markdown エディタ（**編集モード**）の空行で、ガターの **+**（または `⌥Insert`、Windows / Linux は `Alt+Insert`）から、挿入メニューを開けます。

- **表**：グリッドで、行数と列数を選ぶ
- **コードブロック**
- **Mermaid 図**
- **Blocks**：拡張機能が、項目を足せる

Qiita の記事で、`| --- | --- |` の行を書き間違えて、表が崩れた経験がある人には、地味に効きそうです。

### Mermaid のフローチャートを、図のまま編集（Experimental）

`markdown-mermaid.interactiveEditing.enabled` を有効にして、編集モードに切り替えます。

- ノードや矢印を**ダブルクリック**して、ラベルを編集する
- ノードの接続ポイントから、別のノードへ**ドラッグ**して接続する
- 空きスペースへドラッグすると、**接続されたノードが新しくできる**

編集すると、**Mermaid のソースが自動で更新**されます。公式に書かれているのは**フローチャート**で、ほかの図の種類については触れられていません。

### リンクの開き方

チャットと Markdown エディタのファイルリンクは、操作によって開き先を選べます。

| 操作 | 開き先 |
| ---- | ------ |
| クリック | 現在のエディタグループ |
| Alt+クリック（macOS は Option+クリック） | **横**に開く（元のチャットやドキュメントも見え続ける） |
| 中クリック | **モーダルエディタ**で開く（`workbench.editor.openLinksInModalOnMiddleClick` を有効にしたとき。Esc で元のレイアウトに戻る） |

### diff が、Rust 製の WebAssembly 版に

`@vscode/diff`（Rust 製の WebAssembly の diff アルゴリズム。1.148 で導入）が、VS Code 全体の**既定**になりました（`diffEditor.diffAlgorithm`、`mergeEditor.diffAlgorithm`）。**大きなファイル**や、**多数のファイルを変更したマルチファイル diff** で、速さと安定性の違いが出やすいそうです。

## 6. デバッグ：ブラウザへのリモートデバッグ、起動が約45%軽く

### ブラウザの `inspect` ページから attach

これまでは、外部のデバッガーをブラウザに attach するために、**特定の起動引数でブラウザを起動**する必要がありました。Edge と Chrome が、`edge://inspect` と `chrome://inspect` でのリモートデバッグに対応したので、VS Code の JavaScript デバッガーも、この方式に対応しました。

1. ブラウザのそのページで、**Allow remote debugging for this browser instance** をオンにする
2. `.vscode/launch.json` で attach する

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "msedge",
      "request": "attach",
      "name": "Attach to browser",
      "port": 9222
    }
  ]
}
```

### デバッガーの起動が、約45%軽く

デバッガーの起動時のオーバーヘッドが、**前のバージョンより約45%減りました**（ファイルやソースマップが多いプロジェクトで、特に効果が出るそうです）。

## 7. サポート終了・廃止予定

:::note alert
**macOS Ventura（13）・macOS Sonoma（14）・32bit ARM Linux（armhf）**の VS Code は、サポート対象外になりました。**1.150 が、これらのプラットフォームの最後のリリース**です。影響を受ける人は、公式 FAQ の [古い macOS](https://code.visualstudio.com/docs/supporting/faq#_can-i-run-vs-code-on-old-macos-versions) と [32bit ARM Linux](https://code.visualstudio.com/docs/supporting/faq#_can-i-run-vs-code-on-32-bit-arm-linux) を確認してください。
:::

もうひとつは、**Local harness が 2027年2月に削除される予定**であることです。1.146 で予告されていて、今回も「Upcoming deprecations」に残っています。使っている人は、[Local harness の削除についての記事](https://qiita.com/shahin0809/items/ccb8a8ddf11d6cb4113d) を参考に、移行の準備をしておくと安心です。

## どれから試す？

| やりたいこと | まず試すもの |
| ------------ | ------------ |
| 自宅の PC のエージェントを、外出先から続けたい | **GitHub environments**（GA）。ホストは起動したままで、同じ GitHub アカウントで接続 |
| 夜間に、定期タスクを走らせたい | PC の電源を切ってもいいなら**クラウド Automations**。常時起動のホストがあるなら `runInBackground`（Preview） |
| 計画から実装へ、同じチャットで引き継ぎたい | **ハンドオフ**（Experimental）。`chat.agentHost.handoffs.enabled` を有効にして、新しいチャットで |
| Docker なしで、Mac で Dev Container を試したい | **Apple container**（Experimental）。macOS 26 以降と Apple silicon が必要。Compose は非対応 |
| 同じ種類の呼び出しを、大量に繰り返す作業がある | **Programmatic tool calling**（Preview）。実行前にコードを確認 |
| 記事や README の、表や図を楽に書きたい | **Markdown エディタ**のガター挿入。Mermaid の直接編集は Experimental |
| 記事用の図や、モックアップの画像が欲しい | **画像生成**（GA）。AI credits の消費に注意 |

## まとめ

- 1.151 の中心は、**エージェントを手元のクライアントにつなぎっぱなしにしなくてよくなったこと**。GitHub environments が GA になり、Automations は別のマシンからの管理と、クライアントなしの予約実行に広がった
- ただし、**動かし続けるのは、ホストの PC**。起動・オンラインが必須で、`runInBackground` も**スリープは解除しない**。デスクトップ版を終了したあとのローカルの Agent Host は、動かし続けない
- GitHub environments は、**所有者と同等のアクセス**を渡す機能で、会話内容は**E2E 暗号化されない**。共有する前に、セキュリティの説明を読んでおく
- ハンドオフ・Apple container・Programmatic tool calling・Automations の新設定は、**Experimental / Preview で、既定は off**
- 画像生成は GA。**AI credits を消費**する
- 期限つきの話は、**macOS 13/14 と armhf のサポート終了**（1.150 が最後）と、**Local harness の 2027年2月の削除**

「エージェントを、どこで動かして、どこから見るか」が、さらに自由になった更新だと感じました。まずは、GA の GitHub environments と、設定を1つ有効にするだけで試せる Markdown エディタのガター挿入あたりから、試してみるのがおすすめです。

Markdown エディタの挿入と Mermaid の直接編集は、実際に触ったうえで、別の記事で詳しく書く予定です。他の機能も、検証できたものから出していきます！

## 参考

**公式**

- [Visual Studio Code 1.151（リリースノート）](https://code.visualstudio.com/updates/v1_151)
- [Run and manage remote agent sessions（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/remote-agent-sessions)
- [Create and manage agent automations（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/automations)
- [Work with agents in Dev Containers ― Choose a container engine（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/dev-containers#_choose-a-container-engine-experimental)
- [Custom agents ― Handoffs（VS Code Docs）](https://code.visualstudio.com/docs/agent-customization/custom-agents#_handoffs)
- [Secure development with AI in VS Code ― Remote connections and GitHub environments（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/security#_remote-connections-and-github-environments)
- [Programmatic tool calling for GitHub Copilot（GitHub Docs）](https://docs.github.com/copilot/concepts/prompting-and-context/programmatic-tool-calling)
- [Programmatic tool calling in GitHub Copilot（GitHub Changelog）](https://github.blog/changelog/2026-12-10-programmatic-tool-calling-in-github-copilot/)
- [Image generation in GitHub Copilot is generally available（GitHub Changelog）](https://github.blog/changelog/2026-12-10-image-generation-in-copilot-ga/)
