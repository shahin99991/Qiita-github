---
title: >-
  GitHub Copilot app の MCP Apps を試す：Excalidraw の図・PR
  フォーム・自作チャートを会話の中で触って、ハマった点もまとめた
tags:
  - GitHubCopilot
  - MCP
  - AIエージェント
  - GitHub
  - Excalidraw
private: false
updated_at: '2026-12-18T03:21:12+09:00'
id: 6262192e6b4788ef0fd4
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレDay18のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の18日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)


エージェントに「最近のレイテンシを調べて」と頼むと、返ってくるのは数字の羅列か、要約の文章です。で、グラフはどうなってるの？ となって、結局ダッシュボードを別タブで開く。この往復、地味に集中が切れるんですよね。

12月16日、GitHub Copilot app の **MCP Apps** が、Public preview として告知されました。MCP サーバーが返すツールの結果に、チャートや図、フォームといった**操作できる UI** を付けられる仕組みです。公式の例は、Datadog の遅延チャートと、Excalidraw のアーキテクチャ図。会話の中でそのまま触れて、サイドパネルに開いたままチャットを続けることもできます。これ、気になりますよね！

この記事では、次の3つを整理しました。

- MCP Apps が何で、普通の MCP ツールと何が違うのか
- Copilot app で、Excalidraw・GitHub MCP の PR フォーム・公式サンプル（Three.js）・自作サーバーを触った結果と、ハマった点
- 自分で MCP App を返すサーバーを作るときの最小構成と、使う前の注意点

公式の changelog と Docs に加えて、Microsoft の開発者ブログ、MCP Apps の公式ドキュメント、VS Code の公式ブログ、Hacker News の議論、セキュリティ面の解説記事も読んでいます。出発点の changelog はこちらです。

- [MCP Apps in the GitHub Copilot app（GitHub Changelog, 2026-12-16）](https://github.blog/changelog/2026-12-16-mcp-apps-in-ghcp-app-public-preview/)

:::note warn
changelog・Docs・各リポジトリの README・Copilot app の変更履歴を読んだうえで、Windows の Copilot app（v1.7.0）で、2026年12月18日に動かしました。MCP Apps は **Public preview** で、画面や仕様は変わる可能性があります。

動かしたのは、Excalidraw の公開サーバー、自作の最小サーバー、GitHub MCP での PR 作成、公式サンプルサーバー（Three.js）です。PR 作成と Three.js は、**最初の試しでは MCP App が出ませんでした**（理由は、それぞれの節に書きました）。サーバーを入れ直して、ツールを名指しして頼んだら、どちらも出ました。**Datadog は手元にアカウントがないので試していません**（changelog と Datadog のブログの記載だけで書いています）。トークンや API キーは、記事にも画像にも載せていません。
:::

## TL;DR（ここだけ読めばOK）

![記事全体の流れを示す解説イメージ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/img-00-tldr-overview.png)

**何が出た？**
Copilot app の **MCP Apps** が、12/16 に Public preview として告知されました。MCP サーバーのツールが「UI つきの結果」を返すと、チャート・図・フォームを会話の中で操作できます。UI を返さないツールは、これまでどおり動きます。

**公式・仕様で分かったこと**

| 項目 | 内容 |
| ---- | ---- |
| 状態 | Public preview（Docs に「変更される可能性あり」と明記） |
| 必要なもの | MCP Apps に対応した MCP サーバー。追加のセットアップは不要 |
| 設定 | Settings > Experimental > Sessions > **MCP Apps**。Off にしたらアプリを再起動。アプリの変更履歴では v1.8.0 から既定で On |
| 見える場所 | 会話の中。「Open in side panel」ボタンがあれば、サイドパネルに開いたままにできる |
| 公式の例 | Datadog（遅延チャート）、Excalidraw（アーキテクチャ図）、GitHub MCP（PR の編集フォーム） |
| UI のないツール | 従来どおり動く |
| 気をつけたい点 | UI は外部サーバーが配るコード。自動承認（YOLO）モードでは、アプリからのツール呼び出しも確認なしで通る |

**実際に試して分かったこと**

| 試したこと | 結果 |
| ---------- | ---- |
| Excalidraw に「リポジトリの構成を図にして」（日本語） | ✅ 会話の中に、図が App として出た。「Open in side panel」「Open in Excalidraw」「Edit」がある |
| サイドパネルで続けて頼む（「ユーザーの箱を足して」） | ✅ サイドパネルの図が更新された |
| Edit で、箱をドラッグして直す | ✅ 編集モードで動かせた |
| MCP Apps を Off にして、同じ依頼 | ⚠️ Excalidraw のツールが**見つからず**、エージェントが `.excalidraw` ファイルを直接作ろうとした |
| 「PR を作って」 | ⚠️ エージェントが `gh pr create` で作って**終わり**。フォームは出ない |
| `create_pull_request` を名指し | ⚠️ 「このセッションでは使えません」。アプリの GitHub MCP は、PR を作るツールを出していなかった |
| GitHub の MCP サーバーを Customize から追加して、もう一度 | ✅ 「Open new pull request」のフォームが出て、Create pull request で PR #2 ができた。タイトルと説明は、フォームの内容どおり |
| 自作サーバーを、WSL のパスのまま登録（Windows のアプリ） | ⚠️ 起動に失敗（`os error 3`）。`wsl.exe` 経由にしたら ✅ |
| 自作ビューのボタン「別の週を読み込む」 | ✅ 確認なしで、データが入れ替わった |
| 自作ビューのボタン「分析してもらう」 | ✅ **送る前に確認ダイアログ**が出た。Send で、エージェントが答えた |
| Three.js のサンプルサーバー（CLI で追加） | ⚠️ アプリには入っておらず、エージェントが three.js を**自作**した（MCP App ではない） |
| アプリに `threejs` を追加して、`show_threejs_scene` を名指し | ✅ App が出て、サイドパネルにも開けた。⚠️ 最初の描画は、**モデルが書いたコードの typo** で Error。エージェントが直して、再描画した |

**この記事で試すこと**

1. Excalidraw の公開サーバーをつないで、リポジトリの構成を図にしてもらう
2. GitHub MCP で PR を作る（編集フォームが出る条件と、最初は出なかった理由）
3. 公式サンプルサーバー（Three.js）をつなぐ（アプリに入れ忘れた話と、描画エラー）
4. FastMCP で、自分の MCP App サーバーを作ってつなぐ

**対象**: GitHub Copilot app（Windows / macOS / Linux）。この記事は、Windows の Copilot app（v1.7.0）と、WSL 上のリポジトリで試しました。アプリ自体は Copilot Free を含む任意のプランで使えます（README の記載）。会社や組織の Copilot を使っている場合は、管理者のポリシーで接続が制限されることがあります（Docs の「Copilot connectors」の説明より。MCP Apps 自体のプラン制限は、Docs に見当たりませんでした）。

## MCP Apps は、普通の MCP ツールと何が違う？

普通の MCP ツールが返せるのは、テキスト・画像・構造化データです。ホスト（Copilot app のようなクライアント）は、それを会話に表示するだけでした。

MCP Apps は、そこに「**ツールが、操作できる画面を一緒に返す**」ルートを足した、MCP の公式拡張です。2025年11月に提案があり、2026年1月26日に、最初の公式拡張として発表されました。VS Code が先に Insiders で対応しています。

![従来のツール結果と MCP Apps の比較（GPT Image 2.5 で作成。画面内のデータはイメージです）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/img-02-text-vs-app.png)

### 仕組みは4ステップ

![MCP Apps が動く4ステップ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/img-01-how-mcp-apps-work.png)

MCP の公式ドキュメントに書かれている流れを、4つに分けるとこうなります。

1. **ツールを呼ぶ**：ツールの定義に `_meta.ui.resourceUri` があり、`ui://` で始まる URI を指している。ホストはツールが呼ばれる前に、この UI を先読みできる
2. **ビューを取得**：ホストが `resources/read` で、その URI の HTML を取りに行く。MIME タイプは `text/html;profile=mcp-app`
3. **sandbox で表示**：Web 系のホストは、HTML を sandbox 付きの iframe に入れて表示する。外部の URL からスクリプトなどを読むなら、`ui://` のリソース側の `_meta.ui.csp` に、許可するドメインを宣言しておく（宣言していないドメインからは読み込めない）
4. **操作を中継**：ビューとホストは、`postMessage` 上の JSON-RPC で会話する。ビューからできるのは、たとえば、サーバーのツール呼び出し（`tools/call`）、チャットへのメッセージ送信（`ui/message`）、モデルへの文脈の追加（`ui/update-model-context`）。サーバーへの呼び出しは、ホストが中継する

ホストが MCP Apps に対応していなければ、ツールの `content`（テキスト）だけが届きます。**テキストだけでも意味が通る結果を返しておく**のが、作る側のお作法になっています。

### 「リンクを貼る」のではダメなの？

公式ドキュメントは、別の Web アプリに飛ばす方式と比べて、次の4点を挙げています。

- **文脈が残る**：ダッシュボードが、その議論の横にある。タブを行き来して、どのチャットだったか迷わない
- **双方向**：ビューからサーバーのツールを呼べて、ホストが新しい結果をビューに押し戻せる
- **ホストの機能を借りられる**：ビューが「この会議を入れて」のような操作を頼むと、ホストがユーザーの同意をとったうえで、すでにつないである機能に回せる
- **安全のための隔離**：ビューは sandbox 付きの iframe の中で動いて、親ページの cookie や DOM には触れない設計になっている（ホストが sandbox を正しく実装していれば、の話です）

### 対応ホストは増えている

MCP の公式ドキュメントが挙げる対応クライアントは、Claude、Claude Desktop、VS Code の GitHub Copilot、Microsoft 365 Copilot、Goose、Postman、MCPJam、Archestra.AI です。そこに、12月16日の告知で、**GitHub Copilot app** も Public preview として加わりました（一覧の記載は、記事を書いた時点のものです）。

ホストごとの対応状況は、MCPJam の [caniuse.dev](https://caniuse.dev/) や、Alpic の [MCP Apps conformance dashboard](https://alpic-ai.github.io/mcp-app-conformance/) で見られます（Microsoft の Pamela Fox さんの記事で紹介されていました）。

## Copilot app の MCP Apps：公式で分かっていること

### 設定と、サイドパネル

GitHub Docs の「Using MCP Apps」には、こう書かれています。

- Copilot がツールを使って MCP App が返ってきたら、**会話の中でそのビューを直接操作できる**（テキストを読む・静止画を見る・リンクで別アプリに移る、の代わりに）
- 「**Open in side panel**」ボタンがあれば、押すとビューを開いたまま会話を続けられる
- 追加のセットアップは要らない。**接続した MCP サーバーが提供していて、MCP Apps の設定が On** なら使える
- 止めるときは、アプリの設定 → **Experimental** → 「Sessions」の下の **MCP Apps** を Off にして、アプリを再起動する

例として、GitHub MCP サーバーで PR を作るときは「**タイトル・説明・ブランチ・レビュアーを編集できるビュー**」が会話に出る、と書かれています。

### アプリの変更履歴から読めること

Copilot app の公開リポジトリ [github/app](https://github.com/github/app) には、`changelog.md` があります。MCP Apps まわりを拾うと、次のことが分かりました。

| バージョン | 内容（changelog.md の記載を要約） |
| ---------- | ---------------------------------- |
| v0.2.21 | 実験機能のひとつとして「MCP apps」が、全ユーザーで On になった |
| v0.2.33 | サーバーが作ったパネルが、**ユーザー操作なしに**チャット送信やツール呼び出しをできてしまう脆弱性を修正。今はクリックなどの操作が必要 |
| v1.1.0 | 自動承認（YOLO）モードでは、MCP App の確認プロンプトが出なくなり、アプリのツール呼び出しとメッセージ送信は自動で承認される |
| v1.7.0 | 全ユーザー向けの「MCP Apps」設定（会話とサイドパネルで表示）が入った |
| v1.8.0 | MCP Apps が**既定で有効**になった |

12月16日の changelog は、こうして育ってきた機能が「Public preview」として正式に告知された日、と読むのが近そうです（これは私の推測です）。YOLO モードの扱いは、あとの「使う前の注意点」でもう一度触れます。

## 準備：Copilot app に MCP サーバーをつなぐ

### Copilot app を用意する

[github/app](https://github.com/github/app#install) から、Windows・macOS・Linux 向けのインストーラーが落とせます。Copilot Free でも使えて、プランがなければ自分のモデルプロバイダーのキー（BYOK）でも動かせる、と README に書かれています。MCP Apps は v1.8.0 から既定で On なので、**最新版にしておけば、基本は設定をいじる必要はありません**。以前に Off にした覚えがあるなら、Experimental の設定を見ておきましょう。

### MCP サーバーを追加する

Docs の手順はこうです。

1. サイドバーの **Customize** をクリック
2. **MCP** を選ぶ
3. 注目のサーバー・トレンドのサーバー・カテゴリから探すか、カスタムサーバーを追加する
4. サーバーを選んで、案内に従ってインストール

入れ終わったサーバーは、Customize の MCP の一覧で確認できます。「Custom configuration」と出て、右に**状態のアイコン**とスイッチがあります。緑のチェックは、つながっている印でした（起動に失敗すると、赤い「!」と「Try again」に変わります）。

![Customize の MCP 画面。追加した excalidraw が並び、緑のチェックが付いている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-01-customize-mcp.png)

Docs には「リポジトリや Copilot CLI に設定してある MCP サーバーは、Copilot app でも自動で使える」とあります。ただし、**Windows のアプリと、WSL の Copilot CLI は、別の環境**でした。設定ファイルが、それぞれ `C:\Users\<ユーザー名>\.copilot\mcp-config.json` と `~/.copilot/mcp-config.json` に分かれていて、WSL の CLI で足したサーバーは、Windows のアプリには入りません（あとで、これにハマりました）。Copilot CLI が入っているなら、CLI で足す手もあります（書式は、Docs の「Adding MCP servers for GitHub Copilot CLI」にあるもので、Copilot CLI 1.0.125 の `copilot mcp add --help` でも同じ形を確認しました）。

```bash
copilot mcp add --transport http excalidraw https://mcp.excalidraw.com/mcp
```

MCP Apps の設定は、設定の **Experimental** にあります。「Sessions」の下の **MCP Apps**（「Show interactive apps from connected MCP servers in conversations and the side panel.」）です。私の環境では、On になっていました。

![設定の Experimental > Sessions に、MCP Apps のスイッチがある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-02-mcp-apps-setting.png)

## 試す① Excalidraw：リポジトリの構成を図にする

[Excalidraw MCP サーバー](https://github.com/excalidraw/excalidraw-mcp)は、手書き風の図をストリーミングで描いて、全画面で編集もできる MCP App です。README には、Claude・ChatGPT・VS Code・Goose などで使える、と書かれています。公開サーバーの URL は `https://mcp.excalidraw.com` です。

ちなみに、`curl` で叩いてみると、ルート URL は `/mcp` に 308 でリダイレクトされて、`/mcp` に MCP の `initialize` を投げると `Excalidraw` という名前で応答が返りました。CLI で足すときは、最初から `/mcp` を指定しておくのが無難です。

### 先に：送られる内容に気をつける

公開サーバー（`mcp.excalidraw.com`）には、**図にする内容が送られます**。Excalidraw MCP のリポジトリには、「ホスト版に、利用規約やデータ保護の記載が見当たらない」という問い合わせの issue（#120、2026-12-06 起票、記事執筆時点で open）が立っています。社外秘の構成図は、公開サーバーに送らないほうが無難です。ローカルで動かす方法は、README の Local に書かれています。この記事では、**ダミーのリポジトリ**だけを送ります。

### つなぐ

Customize の MCP から、カスタムサーバーを追加します。フォームの項目は、**Name**・**Type**（Local / HTTP / SSE）・**URL**・「Advanced configuration」（開かずに、そのままにしました）です。名前は `excalidraw`、Type は **HTTP**、URL は `https://mcp.excalidraw.com/mcp` にして、**Add server** を押します。

![カスタムサーバーの追加。Name・Type（HTTP）・URL を入れて、Add server](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-03-add-excalidraw.png)

### 図にしてもらう

ダミーのリポジトリ（`github-copilot-app-mcp-apps-demo`）を開いたセッションで、こう頼みます。

```text
このリポジトリの構成を、Excalidraw でアーキテクチャ図にして
```

日本語のままで、図が出ました。エージェントは、ツール検索で Excalidraw のツールを見つけて、リポジトリのファイルを読んでから、図を描いています。図は、**会話の中に、「Excalidraw · Draw Diagram」の App として**出ました。

![会話の中に、Excalidraw の図が出た](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-04-excalidraw-inline.png)

図の右上には「**Open in Excalidraw**」と「**Edit**」のボタン、ビューの上には「**Open in side panel**」のリンクがあります。

エージェントの説明は、ブラウザ → web（nginx）→ api、api と worker が共有する volume、という構成でした。末尾に「docker-compose.yml、nginx.conf、worker/reminder.js を読んで作りました。api 側のソースは中身を読んでおらず、ファイル名から判断しています」と書いてあったのは、正直でありがたかったです。

### サイドパネルに移して、続けて頼む

「Open in side panel」を押すと、ビューがサイドパネルに移って、会話の側には「This MCP app view is open in the side panel.」と出ます。

![サイドパネルに開いた図。会話はそのまま左に残る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-05-excalidraw-side-panel.png)

そのまま、チャットで続きを頼めます。

```text
図に「ユーザー」の箱を足して
```

サイドパネルの図に、「ユーザー」の箱と、ブラウザに向かう「操作」の矢印が足されました。

![続けて頼んだら、サイドパネルの図に「ユーザー」の箱が足された](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-16-excalidraw-followup.png)

### Edit で、自分の手で直す

ビューの「Edit」を押すと、編集モードになります。ツールバーと、色・線・フォントなどのパネルが出て、箱をドラッグして動かせました。

![Edit で編集モードに入り、「ユーザー」の箱をドラッグしているところ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-06-excalidraw-fullscreen.png)

### Open in Excalidraw で、ブラウザに開く

「Open in Excalidraw」を押すと、`excalidraw.com` に、同じ図が開きます。ただ、私の環境では、箱の中の長い文字が、端で切れて見えました（`index.html` が `dex.html`、`server.js` が `rver.js` のように）。ブラウザで続きを直すときは、文字の幅を見直す必要がありそうです。

![Open in Excalidraw で開いた excalidraw.com。箱の端で、文字が切れている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-17-excalidraw-open-in-browser.png)

### MCP Apps を Off にして、同じ依頼をする

比較のために、設定の MCP Apps を Off にして、アプリを再起動してから、同じ依頼を送りました。

![MCP Apps を Off にして、同じ依頼をしたとき。「No tools found matching pattern 'excalidraw'」](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-07-excalidraw-apps-off.png)

結果は、「No tools found matching pattern 'excalidraw'」でした。エージェントがツール検索で Excalidraw を探しても、**ツールが1つも見つからなかった**んです。そこで、エージェントは「Excalidraw の MCP ツールはこのセッションで使えないので、`.excalidraw` ファイルを直接生成します」と方針を変えました。

Docs には「UI を返さないツールは、これまでどおり動く」とあります。でも、今回の Excalidraw は、**MCP Apps を Off にすると、ツールごと見えなくなりました**。原因は分かりません（Excalidraw のツールが UI つきだからか、アプリの挙動なのかは、切り分けていません）。MCP Apps を前提にしたサーバーは、Off にすると、**そのサーバーのツールが使えなくなる**ことがある、と覚えておくとよさそうです。

## 試す② GitHub MCP：PR の作成フォームは、サーバーを入れ直したら出た

Docs の例にあった、GitHub MCP サーバーの PR 作成です。Pamela Fox さんの記事でも、GitHub MCP サーバーが MCP App を返す例として挙がっていて、「エージェントが書いた PR の説明を、人が読みやすく直せる」と紹介されています。

### 準備

ダミーのリポジトリに、変更を入れたブランチを1本作って、push しておきます。**この手順では、実際に PR が作られる**ので、書き込み権限のある、中身がダミーのリポジトリで試します。試し終わったら、PR は閉じてブランチも消します。

### フォームが出る条件

GitHub MCP サーバーの Docs（Server Configuration の「MCP Apps」）と実装を読むと、`create_pull_request` がフォームを出すのは、次の条件がそろったときです（実装の `shouldDeferToForm`）。

- MCP Apps が有効（既定で有効。`mcp_apps_disable_form_deferral` というフラグを立てると、フォームを出さずに、すぐ実行する）
- クライアントが、MCP Apps に対応していると伝えている（`io.modelcontextprotocol/ui` の capability）
- 呼び出しが、フォームの送信そのものではない
- 渡された引数が、フォームで扱えるものだけ（owner・repo・title・body・head・base・draft・maintainer_can_modify・reviewers）

つまり、**エージェントが、GitHub MCP の `create_pull_request` を選ぶ**ことが前提です。ここが、思ったより大事でした。

### 最初は、フォームが出なかった

ブランチを push したあと、Copilot app にこう頼みました。

```text
feature/task-stats ブランチの変更で、PR を作って
```

エージェント（このときの Copilot Fusion が選んだモデルは GPT-5.6 Luna でした。Excalidraw のときは Claude Sonnet 5.5 でした）は、`git` と `gh` で差分と既存の PR を確認して、テストを走らせたあと、**`gh pr create` で PR を作りました**。MCP のツールを使っていないので、フォームは出ません。「PR を作成しました: #1」「`npm test` は6件すべて成功しています」と返って、そのまま終わりです。モデルのせいかどうかは、切り分けていません。

![「PR を作って」と頼んだら、`gh pr create` でそのまま作られた](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-14-gh-pr-create-instead.png)

PR の説明は、Summary と Testing の見出しで、エージェントが差分から書いていました。CI（`ci / test`）も、1/1 で通っています。

### GitHub MCP を指定して、もう一度

ツールを名指しして、`gh` を使わないように頼みます。ブランチは、作り直しておきます（前回の PR は閉じました）。

```text
GitHub MCP サーバーの create_pull_request で、feature/task-stats の PR を作って。gh コマンドは使わないで
```

今度は、**「GitHub MCP サーバーの `create_pull_request` は、このセッションでは使えません」**と返ってきました。理由を聞くと、エージェントはこう答えました。

![「create_pull_request は、このセッションでは使えません」。理由を聞いたときの、エージェントの答え](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-22-create-pull-request-unavailable.png)

- このセッションで使える GitHub MCP のツール一覧に、`create_pull_request` が入っていない
- 使えるのは、ファイル内容の取得、automation の管理、Copilot Space の取得、ユーザー検索などで、PR を作るツールはなかった
- ツール検索でも、見つからなかった
- 例外として、**アプリ内蔵の `create_pull_request`** はある。ただし、MCP サーバーのものではなく、現在のブランチ専用

私の環境のアプリに最初から入っていた GitHub のツールは、**PR を作るものを出していませんでした**。Docs の「GitHub MCP サーバーで PR を作ると、編集できるビューが出る」という例は、そのままでは再現できませんでした。アプリ内蔵の `create_pull_request` は MCP サーバーのツールではないので、MCP App のフォームは出ない、のだと思います（これは私の推測です）。

### GitHub の MCP サーバーを足して、もう一度

Customize の MCP 一覧（ディレクトリ）から、**GitHub の MCP サーバー（HTTP）を追加**しました。追加のときの認証の手順は、特にありませんでした。入れたあと、新しいセッションで、同じ依頼をもう一度送ります。

```text
GitHub MCP サーバーの create_pull_request で、feature/task-stats の PR を作って。gh コマンドは使わないで
```

今度は、エージェントがツール検索をしたあと、会話の中に「**GitHub · Open new pull request**」という App が出て、右に「**Needs your input**」と表示されました。**編集できる PR のフォーム**です。

![PR 作成のフォーム。リポジトリ・base・compare・Title・Description・reviewers・Allow maintainer edits・Create pull request が並ぶ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-08-github-pr-form.png)

フォームには、次のものが並んでいます。

- リポジトリの選択（`srohoman-bot/github-copilot-app-mcp-apps-demo`）
- **base** と **compare** のブランチ（`main` ← `feature/task-stats`）
- **Title**（エージェントが入れた「Add task stats」）
- **Description**（Write / Preview の切り替えと、Markdown のツールバーつき。入っていた文は「Adds task statistics (feature/task-stats).」）
- **reviewers**（「No reviewers」のドロップダウン）
- **Allow maintainer edits** のチェック
- 緑の「**Create pull request**」ボタン（横に▼がある。ドラフト用の選択肢だと思いますが、押していません）

Docs にあった「タイトル・説明・ブランチ・レビュアーを編集できる」は、そのとおりでした。フォームの下には、「Help us improve MCP Apps support in the GitHub MCP Server」という、フィードバック用のリンクも出ています。ちなみに、エージェントの文は、「PR 作成フォームを表示しました。内容を確認して Submit を押してください。まだ PR は作成されていません。」でした。

### 送信すると、PR が作られた

「Create pull request」を押すと、App の表示が「**Submitted**」に変わって、「**Pull request created successfully**」と PR のタイトルが出ました。

![送信後。「Pull request created successfully」と、PR のタイトルとリポジトリが出る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-24-pr-form-submitted.png)

GitHub で見ると、PR #2 が作られていて、タイトルは「Add task stats」、説明はフォームに入っていた「Adds task statistics (feature/task-stats).」でした。フォームの内容が、そのまま PR に入っています。CI も通っています。

![GitHub 側の PR #2。タイトルと説明が、フォームの内容どおりに入っている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-09-github-pr-created.png)

フォームの入力欄（Title と Description）は、自分で**書き換えられました**。ただ、この PR #2 は、エージェントが入れた初期値のまま送ったものです。そのため、**書き換えた内容が PR に入ること**までは、この画面では確かめていません。それと、エージェントの「まだ PR は作成されていません」という文は、送信したあとも、そのまま残っていました。エージェントの文は、フォームを出した時点のものなので、PR ができたかどうかは、**App の表示か、GitHub 側で確かめる**ほうが確実です。

エージェントの文章をいったん受け取って、人が整えてから出す。この**ワンクッション**が会話の中で済むのは、地味に便利でした！ただし、**フォームが出るかどうかは、エージェントがどのツールを選ぶか、そもそもツールがあるか次第**です。「PR を作って」だけだと `gh` で作られて、ツールを名指ししても、サーバーがそのツールを出していなければ使えません。

## 試す③ 公式サンプルサーバー：Three.js は、アプリに入れたら出た

MCP Apps のチームが、動作確認用のサーバーを公開しています。3D シーン・シェーダー・地図・チャート・楽譜・PDF と、見せ方のラインナップがかなり広くて、一覧を見ただけでテンション上がりました！

- [MCP Feature Reference Server（example-server.modelcontextprotocol.io）](https://example-server.modelcontextprotocol.io/)

`curl` で叩いてみると、`/threejs/mcp`（Three.js Server）は、MCP の `initialize` に応答しました。サーバーが生きているのは分かりましたが、UI が出るかどうかは、これだけでは分かりません。

### 最初は、サーバーを入れていないのと同じだった

最初は、WSL の CLI で、こう追加しました。

```bash
copilot mcp add --transport http threejs https://example-server.modelcontextprotocol.io/threejs/mcp
```

ところが、Windows の Copilot app で「threejs のツールで、太陽系を見せて」と頼むと、エージェントは threejs のツールを見つけられませんでした。そして、「three.js の専用ツールは見つからなかったため、three.js で太陽系のシーンを自作し、ブラウザキャンバスで開きました」と、**自分で太陽系を作って**、アプリのブラウザで開いたんです。

![threejs のツールが見つからず、エージェントが three.js で太陽系を自作した（MCP App ではない）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-21-threejs-tool-not-found.png)

アプリと CLI は設定ファイルが別なので、**CLI で足した `threejs` は、アプリには入っていませんでした**。このとき出た太陽系は、MCP App ではないので、この記事の「Three.js のサンプル」としては使っていません。

### アプリに追加して、もう一度

Customize の MCP から、アプリにも `threejs` を追加します。Type は HTTP、URL は次のとおりです。

```text
https://example-server.modelcontextprotocol.io/threejs/mcp
```

今度は、ツール名を指定して頼みました。

```text
threejs の show_threejs_scene で、太陽系を見せて
```

エージェントがツール検索で `threejs` を見つけて、会話の中に「**Threejs · Show Three.js Scene**」の App が出ました。右上には、「Open in side panel」のリンクと、全画面にするアイコンがあります。

### 最初の描画は、Error だった

ところが、最初に出たビューは、**灰色の枠の真ん中に「Error: Invalid or unexpected token」と赤い文字**が出ただけでした。

エージェントは、すぐに「コードに `0x aaaaaa` というタイポがあったので、修正して再描画します」と書いて、もう一度ツールを呼びました。直したあとは、太陽と軌道のリング、惑星が描かれました。

![最初のビューは「Error: Invalid or unexpected token」。右のサイドパネルには、直したあとの太陽系が開いている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-10-threejs-side-panel.png)

このエラーの理由は、ツールの定義を見ると分かります。`show_threejs_scene` は、`code` と `height` を受け取って、**「custom Three.js code」で 3D シーンを描く**ツールです。つまり、**描画するコードを、モデルが書いて渡して**います。今回のエラーは、サーバーでもアプリでもなく、**モデルが書いたコードの typo** でした。エラーはビューの中に出て、エージェントはそれを見て直した、という流れです（エージェントがどうやってエラーを知ったのかは、確かめていません）。

最初の呼び出しは、「A newer call with the same input is shown below. **Show app**」と、折りたたまれました。

### 直したあとの表示

直したあとの太陽系が、会話の中に出ました。

![直したあと、会話の中に出た太陽系（Three.js のサンプル）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-23-threejs-inline.png)

会話の中のビューは、縦と横のスクロールバーが付いていて、少し窮屈です。「Open in side panel」でサイドパネルに移すと、広い画面で見られます。操作は、**ドラッグで回転、スクロールでズーム**で、実際に**回転もズームもできました**。

「Datadog のアカウントがない」「Excalidraw に何も送りたくない」という人は、まずここから試すのが手軽だと思います。

### Datadog は、今回は試していません

changelog の例にあった Datadog は、手元にアカウントがないので、今回は試していません。Datadog の公式ブログ（2026-06-09）によると、MCP Apps で次のようなビューが返ります。

- 警告中のモニターを、カードで表示。選ぶと時系列グラフが見られる
- Product Analytics のファネルを、会話の中で探る
- デプロイ後のレイテンシの跳ね上がりを、時系列グラフで見る

ただ、このブログで私が読んだ範囲では、名前が挙がっているのは Claude・Cursor・ChatGPT で、Copilot app は出てきません。Copilot app で動くという話は、12/16 の changelog の記載が根拠です。

## 試す④ 自作：最小の MCP App サーバーを作る

最後は、自分で作ってみます！Python の [FastMCP](https://gofastmcp.com/) を使うと、ツールと UI を、数十行でつなげられます。作るのは、**曜日ごとのコミット数を棒グラフで見せる**サーバーです（データはダミーです）。

- ツール `weekly_commits`：ダミーのデータを返す。結果にテキストの要約をつけておく
- UI `ui://commit-chart/view.html`：棒グラフを描く HTML
- ビューの2つのボタン：**サーバーに新しいデータを取りに行く**（`callServerTool`）、**今の週を Copilot に分析してもらう**（`sendMessage`）

### ツールと UI をつなぐ

ポイントは3つです（`server.py` の抜粋です）。

```python:server.py
VIEW_URI = "ui://commit-chart/view.html"

@mcp.tool(
    app=AppConfig(resource_uri=VIEW_URI),   # ① ツールに、ui:// のビューを紐づける
    annotations={"readOnlyHint": True},
)
def weekly_commits(seed: int | None = None) -> ToolResult:
    ...
    # ② テキストの要約も返す。非対応のホストには、これだけが届く
    return ToolResult(content=summary, structured_content={"days": days})

@mcp.resource(
    VIEW_URI,
    app=AppConfig(csp=ResourceCSP(resource_domains=["https://unpkg.com"])),  # ③ 外部から読むドメインを宣言
)
def commit_chart_view() -> str:
    return VIEW_HTML
```

HTML の側は、`@modelcontextprotocol/ext-apps` の `App` を使います。Pamela Fox さんの記事の書き方にならって、unpkg からバージョンを固定して読み込みました。

```javascript
import { App } from "https://unpkg.com/@modelcontextprotocol/ext-apps@2.0.4/app-with-deps";

const app = new App({ name: "Commit Chart", version: "1.0.0" });

// ツールの結果が届いたら描く
app.addEventListener("toolresult", ({ structuredContent }) => { /* チャートを描く */ });

// ボタン①：ホスト経由で、サーバーのツールをもう一度呼ぶ
await app.callServerTool({ name: "weekly_commits", arguments: { seed: 42 } });

// ボタン②：チャットに、ユーザーとしてメッセージを送る
await app.sendMessage({ role: "user", content: [{ type: "text", text: "傾向を教えて" }] });

await app.connect();
```

<details>
<summary>server.py の全文（クリックして展開）</summary>

```python:server.py
"""Copilot app で MCP Apps を試すための最小サーバー（週ごとのコミット数チャート）。"""

import random

from fastmcp import FastMCP
from fastmcp.apps import AppConfig, ResourceCSP
from fastmcp.tools import ToolResult

VIEW_URI = "ui://commit-chart/view.html"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

mcp = FastMCP("Commit Chart")


@mcp.tool(
    app=AppConfig(resource_uri=VIEW_URI),
    annotations={"readOnlyHint": True},
)
def weekly_commits(seed: int | None = None) -> ToolResult:
    """Show the number of commits per weekday as an interactive bar chart.

    The numbers are dummy data. Pass a different seed to get a different week.
    """
    rng = random.Random(seed)
    counts = [rng.randint(0, 12) for _ in DAYS]
    days = [{"day": d, "commits": c} for d, c in zip(DAYS, counts)]
    busiest = max(days, key=lambda x: x["commits"])
    summary = (
        f"Total {sum(counts)} commits this week (dummy data). "
        f"Busiest day: {busiest['day']} ({busiest['commits']})."
    )
    return ToolResult(content=summary, structured_content={"days": days})


@mcp.resource(
    VIEW_URI,
    app=AppConfig(csp=ResourceCSP(resource_domains=["https://unpkg.com"])),
)
def commit_chart_view() -> str:
    """Interactive bar chart for weekly_commits."""
    return VIEW_HTML


VIEW_HTML = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<style>
  body { font-family: system-ui, sans-serif; margin: 12px; }
  svg { width: 100%; max-width: 480px; height: auto; }
  rect.bar { fill: #6e5ce6; cursor: pointer; }
  rect.bar:hover { fill: #8f82f0; }
  text { fill: currentColor; font-size: 12px; }
  button { margin-right: 8px; padding: 6px 10px; }
  #status { margin-top: 8px; min-height: 1.4em; }
</style>
</head>
<body>
  <svg id="chart" viewBox="0 0 420 220" role="img" aria-label="Commits per weekday"></svg>
  <div>
    <button id="refresh">別の週を読み込む</button>
    <button id="ask">この週を Copilot に分析してもらう</button>
  </div>
  <div id="status"></div>

<script type="module">
  import { App } from "https://unpkg.com/@modelcontextprotocol/ext-apps@2.0.4/app-with-deps";

  const app = new App({ name: "Commit Chart", version: "1.0.0" });
  const status = document.getElementById("status");
  let days = [];

  const SVG_NS = "http://www.w3.org/2000/svg";
  function el(name, attrs, text) {
    const node = document.createElementNS(SVG_NS, name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
    if (text !== undefined) node.textContent = text;
    return node;
  }

  // サーバーから届いた値は、innerHTML ではなく textContent / setAttribute で入れる
  function render() {
    const max = Math.max(1, ...days.map((d) => d.commits));
    const svg = document.getElementById("chart");
    svg.replaceChildren();
    days.forEach((d, i) => {
      const h = (d.commits / max) * 160;
      const x = 20 + i * 56;
      const bar = el("rect", { class: "bar", x, y: 180 - h, width: 40, height: h, rx: 4 });
      bar.addEventListener("click", () => {
        status.textContent = `${d.day}: ${d.commits} commits`;
      });
      svg.append(
        bar,
        el("text", { x: x + 20, y: 172 - h, "text-anchor": "middle" }, String(d.commits)),
        el("text", { x: x + 20, y: 200, "text-anchor": "middle" }, d.day),
      );
    });
  }

  app.addEventListener("toolresult", ({ structuredContent }) => {
    days = structuredContent?.days ?? [];
    render();
  });

  document.getElementById("refresh").addEventListener("click", async () => {
    const result = await app.callServerTool({
      name: "weekly_commits",
      arguments: { seed: Math.floor(Math.random() * 1000) },
    });
    days = result.structuredContent?.days ?? days;
    render();
    status.textContent = "サーバーから新しいデータを取得しました";
  });

  document.getElementById("ask").addEventListener("click", async () => {
    const text = days.map((d) => `${d.day}:${d.commits}`).join(", ");
    const res = await app.sendMessage({
      role: "user",
      content: [{ type: "text", text: `この週のコミット数（${text}）から、傾向を一言で教えて` }],
    });
    status.textContent = res.isError ? "ホストに拒否されました" : "Copilot に送りました";
  });

  await app.connect();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    mcp.run(show_banner=False)
```

</details>

### 私の側で確認できたこと

:::note info
FastMCP 4.2.10 の MCP クライアントから、このサーバーに `tools/list`・`resources/list`・`resources/read`・`tools/call` を呼んで、次を確認しました。

- ツールの `_meta` に、`ui.resourceUri = "ui://commit-chart/view.html"` が入っている
- リソースの MIME タイプが `text/html;profile=mcp-app`、`_meta.ui.csp.resourceDomains` に `https://unpkg.com` が入っている
- `tools/call` の結果に、テキストの要約（`content`）と、チャート用のデータ（`structuredContent`）の両方が入っている
- stdio で起動できる
- ビューの JavaScript は、`App` を差し替えた jsdom 上で、描画・棒のクリック・2つのボタンの動きを確認した。`addEventListener("toolresult")`・`callServerTool`・`sendMessage` の引数の形は、ext-apps 2.0.4 の型定義と照らし合わせた

そして、**Windows の Copilot app でも、実際に描画されて、ボタンも動きました**（このあとの画面です）。
:::

このビューは、仕組みを見せるための最小の形です。外部の `unpkg.com` から読み込む作りなので、本番なら、バンドルして自分のサーバーから配るのが安心です（CSP で許可したドメインのコードは、そのまま信頼することになります）。サーバーから届いた値は、`innerHTML` ではなく `textContent` で入れています。

### つないで、動かす

必要なものは、Python 3.11 以上（FastMCP 4.2 の要件）です。`requirements.txt` の中身は `fastmcp>=4.2` の1行だけです。ファイルは、上の折りたたみから `server.py` として保存するか、公開リポジトリ [shahin99991/Qiita-github](https://github.com/shahin99991/Qiita-github) の `github-copilot-app-mcp-apps/demo-server/` から取れます。

```bash
cd github-copilot-app-mcp-apps/demo-server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
copilot mcp add commit-chart -- "$(pwd)/.venv/bin/python" "$(pwd)/server.py"
```

Windows なら、`.venv\Scripts\Activate.ps1` で有効にして、コマンドには `.venv\Scripts\python.exe` と `server.py` のフルパスを渡します。`copilot` コマンドがない場合は、Customize → MCP → カスタムサーバー（Local）に、同じコマンドを入れます。

### Windows の Copilot app で、WSL に置いたサーバーを動かすとき

私は、Copilot app を Windows で動かして、サーバーのコードと仮想環境は WSL に置いていました。最初に、アプリの Local のフォームに、WSL のパスをそのまま入れました。

![Add MCP Server（Local）。Command に WSL の `.venv/bin/python`、Arguments に `server.py` を入れた](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-18-commit-chart-add-wsl-path.png)

すると、こうなりました。

![WSL のパスを登録したら、「failed to spawn MCP server process … 指定されたパスが見つかりません（os error 3）」と出た](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-15-commit-chart-spawn-error.png)

Windows のプロセスは、`/home/...` のパスを起動できません。**`wsl.exe` 経由で起動する**と動きます。Command を `wsl.exe` にして、Arguments の先頭に `--exec` を足します。

```json
"commit-chart": {
  "type": "local",
  "command": "wsl.exe",
  "args": ["--exec", "/home/<user>/.../.venv/bin/python", "/home/<user>/.../server.py"],
  "tools": ["*"]
}
```

直したら、状態のアイコンが、緑のチェックに変わりました。

![wsl.exe 経由に直したら、commit-chart が緑のチェックになった](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-19-commit-chart-ok.png)

`wsl.exe --exec` で起動して、`initialize` と `tools/list` を stdio で送ったときも、`weekly_commits` が返ってきました。stdout には JSON-RPC だけが流れるので、`mcp.run(show_banner=False)` にしてあるのがポイントです。

### グラフが、会話の中に出た

Copilot app で、こう頼みます。

```text
commit-chart の weekly_commits で、今週のコミット数を見せて
```

エージェントがツール検索で `commit-chart-weekly_commits` を見つけて呼ぶと、会話の中に、**「Commit Chart · Weekly Commits」の App** として、棒グラフとボタン2つが出ました。ビューの下には、ツールの結果のテキスト（`content`）をもとにした「今週のコミット数は合計 51 件です（ダミーデータ）。最も多い日は火曜日で 12 件でした。」という文も出ています。

![自作サーバーのチャートが、会話の中に出た](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-11-own-server-chart.png)

その下には、エージェントが自分で描いたチャートも出ましたが、これは MCP App ではありません。

### 「別の週を読み込む」を押す

ビューから `callServerTool` でサーバーが呼ばれて、棒グラフが別の週のデータに入れ替わりました。ステータスには「サーバーから新しいデータを取得しました」と出ます。**確認のダイアログは、出ませんでした**。

![「別の週を読み込む」を押したあと。グラフが入れ替わった](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-12-own-server-refresh.png)

この `weekly_commits` には、`readOnlyHint: True` を付けています。確認が出なかったのが、そのせいかどうかは、切り分けていません。

### 「この週を Copilot に分析してもらう」を押す

こちらは、押すと**確認のダイアログが出ました**。

> Send this message from the commit-chart app?
> The agent will receive it as a message from you. The app wrote it, so check it before sending.

エージェントには、**あなたからのメッセージとして**届くこと、アプリが書いた文なので送る前に確認すること、が書かれていて、送る文面（`この週のコミット数（Mon:1, Tue:7, …）から、傾向を一言で教えて`）も見えます。選べるのは「A. Send」と「B. Don't send」です。

![ビューのボタンを押すと、「Send this message from the commit-chart app?」と確認が出る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-20-send-message-consent.png)

Send を選ぶと、ビューのステータスが「Copilot に送りました」になって、チャットには「commit-chart app」からのメッセージとして文面が出て、エージェントが答えました。「週の後半（木・日）に集中し、日曜が最多の10件。月・金は1件と少なく、波の大きい傾向です（合計35件）」でした（足し算は合っています）。

![Send のあと。チャットに「commit-chart app」のメッセージが出て、エージェントが答えた](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/demo-13-own-server-send-message.png)

ビューが書いた文が、**ユーザーのメッセージとして、エージェントに届く**わけです。確認がなければ、ビューの作者が、エージェントに指示を出せてしまいます。この確認は、そのための歯止めだと思います（これは私の読みです）。

## 海外の情報も見てみた

### Microsoft の開発者ブログ：作る側のコツ

Microsoft の Pamela Fox さんが、12/15 に「Interactive MCP Apps, now in the GitHub Copilot app」を書いています。

- MCP Apps を返す有名なサーバーとして、Sentry・Datadog・Figma・Logfire・Excalidraw・X・GitHub MCP サーバーが挙がっている
- 作る側のコツとして、**複数のホスト（Copilot app・Claude Desktop・ChatGPT）で見え方を確かめる**、**MCP Apps に非対応のホストでも、テキストだけで意味が通るようにする**、**ビューからサーバーやホストに返す動き（`tools/call`・`ui/update-model-context`・`ui/message`）を全部試す**、**ホストがどの機能を持っているかを起動時に確かめる**、といった点がある
- 自作のサーバーを監査するツールとして、Alpic Beacon・Manufact・Ora・MCPJam の CLI が紹介されている。公式の適合テストはまだなく、ツールごとに見る項目が違うので、複数試すのがよい、とのこと

### VS Code：1月から先行していた

VS Code の公式ブログ（2026-01-26）では、「VS Code is the first major AI code editor with full MCP Apps support」として、Insiders での提供が発表されています。デモは、ドラッグで並べ替えるリスト・CPU プロファイルのフレームグラフ・フィーチャーフラグの選択画面。Storybook の MCP サーバーが対応して、エージェントのチャットの中でコンポーネントのプレビューが見られる例も紹介されていました。

### Claude：ツール全体を横や全画面で開く

Claude の changelog（2026-11-10）では、「interactive connectors」で、コネクターのツール全体を、会話の横や全画面で開けるようになったと書かれています。Interactive connectors は MCP Apps の上で動いていて、アプリ用ツールや埋め込みサイトの対応は、開発者向けに Public preview だそうです。**会話の横に開いたまま作業する**という考え方は、Copilot app のサイドパネルと同じ方向だと感じました。

### Hacker News：「静的な UI を貼るのは、違う気がする」

MCP Apps の提案記事の HN スレッド（2025-11-23、執筆時点で 192 ポイント・121 コメント）は、意見が割れていて面白いです。

- 「LLM の良さは、静的なツールを、動的で柔軟な画面に変えてくれることでは。そこに静的な UI を貼るのは、逆向きでは」という慎重な意見
- 「Skills が出てきて、CLI を渡せば済む場面も多い。UI は、あくまで助言として出す程度なら歓迎」という意見
- スレッドを立てた人（ChatGPT Apps 向けの開発ツールを作っている人）からは、「LLM が UI をその場で作れる段階には、まだ来ていない。Doom のような UI は、事前に作ったものでないと難しい」という返信

私は、どちらの意見も分かるな、と思いました。ただ今回の Copilot app の例（Datadog のチャート、Excalidraw の図、PR の編集）は、**「文章では確認しづらいもの」を見せるための UI** なので、HN で出ていた懸念とは、ちょうどぶつからない場面だと思います。

### セキュリティ：UI は「外部のコードが動く」

Replyant（Elena Marsh さん、2026-07、10月に更新）の解説は、「文字列がモデルに渡る」から「**サーバーが作った JavaScript が、クライアントで動く**」に変わる、という点をまず指摘しています。そのうえで、信頼の境界を3つに分けています。

| 境界 | 起こりうること | 守り方 |
| ---- | -------------- | ------ |
| iframe | sandbox の許可が広すぎて、脱出される | 厳しい `sandbox` 属性、CSP |
| postMessage | 偽造したメッセージが、ホストに通る | 送信元の確認、JSON-RPC の形の検証 |
| 同意 | クリックジャッキングで、別のツール呼び出しを承認させられる | 実際のツール名と引数を人に見せる |

ほかにも、`updateModelContext` 経由のプロンプトインジェクションや、承認後に UI が差し替えられる攻撃（rug pull）が挙がっています。Replyant の記事は、MCP の仕様の前提を「ビューからの操作を、**直接のツール呼び出しと同じ同意の経路**に通すこと」と説明していて、sandbox や postMessage の守りが弱いと、その同意が意味を持たなくなる、という整理でした。

Copilot app の側では、前に書いたとおり、v0.2.33 で「ユーザー操作なしの送信・呼び出し」が塞がれています。自作のビューで試すと、**メッセージ送信（`sendMessage`）には、確認のダイアログが出ました**。一方、`callServerTool` でツールを呼び直すときは、確認は出ませんでした（`readOnlyHint` を付けたツールだったからかもしれません）。YOLO モードでは、この確認が自動で通る、とアプリの変更履歴にあります。**どこまで確認が出るか**は、Docs に詳しい記載が見当たらなかったので、自分のサーバーで挙動を見ておくと安心です。

## 使う前の注意点

![使う前に押さえたい6つのポイント（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/img-03-six-checks.png)

- **Public preview**。画面や操作は、変わる前提で
- **UI を返すのは、サーバー側**。MCP Apps に対応していないサーバーをつないでも、見た目は変わらない
- **ホストごとに、見え方や機能が違う**。同じ MCP App でも、Claude と Copilot app で同じとは限らない。自分で作るなら、テキストの要約も返しておく
- **UI は、外部サーバーが配るコード**。sandbox と CSP はあるが、つなぐサーバーは信頼できるものだけにする
- **機密は送らない**。Excalidraw の公開サーバーは、データの扱いの記載が見当たらないという issue が出ている
- **YOLO（自動承認）モードでは、ビューからのツール呼び出しも確認なしで通る**。外部サーバーをつないだセッションでは、使わないほうが安心

補足を3つ。

- **エージェントは、MCP のツールを使わずに、別の方法で済ませる**ことがあります。今回も、「PR を作って」は `gh pr create` で作られて、threejs が入っていないときは three.js を自作して、MCP Apps を Off にしたときは `.excalidraw` ファイルを直接作ろうとしました。使いたいツールは、名前を指定して頼むのが確実です。ビューに渡るコードを、モデルが書くツール（Three.js のサンプル）は、**最初の描画でエラーが出る**こともあります
- 止めたいときは、**Settings > Experimental > Sessions > MCP Apps** を Off にして、アプリを再起動します。ただし、Excalidraw のように、Off にするとツールが見えなくなるサーバーもありました
- 会社や組織の Copilot を使っている場合は、接続が管理者のポリシーで制限されることがあります（Docs の「Copilot connectors」の説明より。MCP Apps 自体のプラン制限は、Docs に見当たりませんでした）

## まとめ

- **MCP Apps** は、ツールの結果に「操作できる UI」を付ける MCP の公式拡張です。ツールが `ui://` のビューを指し、ホストが sandbox 付きの iframe で表示して、操作は `postMessage` でホストに渡り、サーバーへはホストが中継します
- **Copilot app** では、12/16 に Public preview として告知されました。Excalidraw の図は、会話の中にも、サイドパネルにも出て、「ユーザーの箱を足して」と続けて頼めました。GitHub MCP の PR フォームも、Three.js のサンプルも、サーバーを入れて名指しすれば出ました。自作のビューも、会話の中に描画されて、ボタンも動きました
- **ハマったのは4つ**でした。「PR を作って」は `gh` で作られてフォームが出ない。最初のアプリの GitHub のツールには、`create_pull_request` がなかった（Customize から GitHub の MCP サーバーを足したら、フォームが出て、PR が作れた）。CLI で足した `threejs` は、アプリには入らない。WSL のパスは、Windows のアプリから起動できない（`wsl.exe` 経由にする）
- ビューからの**メッセージ送信には、確認ダイアログ**が出ました。自分で作るなら、**ツールに `ui://` のビューを紐づけて、テキストの要約も返す**のが基本です。FastMCP なら、数十行で作れます

私は、今回の更新を**「ツールの結果が、文章から画面になった」**更新だと読みました。これまでは、エージェントが調べた結果を、人が文章から頭の中で図にしていました。Excalidraw の図が会話の横に出て、そのまま「箱を足して」と頼めるなら、確かめる作業がかなり短くなりそうです。

その一方で、ビューは外部のコードです。便利さと引き換えに、**何をつなぐかを決めるのが、人の仕事として増える**と思います。「使う前の注意点」の6つのうち、特に、信頼できるサーバーだけつなぐこと、機密を送らないこと、YOLO モードの扱いは、先に決めておきたいところです。

まずは、Excalidraw をダミーの内容でつないで、会話の中で触る感覚を確かめるのがおすすめです！

## 参考

- [MCP Apps in the GitHub Copilot app（GitHub Changelog, 2026-12-16）](https://github.blog/changelog/2026-12-16-mcp-apps-in-ghcp-app-public-preview/)
- [Customizing the GitHub Copilot app：Using MCP Apps（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app#using-mcp-apps)
- [Adding MCP servers for GitHub Copilot CLI（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers)
- [github/app（GitHub Copilot app の公開リポジトリ・changelog.md）](https://github.com/github/app/blob/main/changelog.md)
- [MCP Apps overview（Model Context Protocol）](https://modelcontextprotocol.io/extensions/apps/overview)
- [modelcontextprotocol/ext-apps（MCP Apps の仕様と SDK）](https://github.com/modelcontextprotocol/ext-apps)
- [excalidraw/excalidraw-mcp（Excalidraw MCP App サーバー）](https://github.com/excalidraw/excalidraw-mcp)
- [MCP Feature Reference Server（公式サンプルサーバー）](https://example-server.modelcontextprotocol.io/)
- [Interactive MCP Apps, now in the GitHub Copilot app（Microsoft Developer Community Blog, 2026-12-15）](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/interactive-mcp-apps-now-in-the-github-copilot-app/4582202)
- [Giving Agents a Visual Voice: MCP Apps Support in VS Code（VS Code Blog, 2026-01-26）](https://code.visualstudio.com/blogs/2026/01/26/mcp-apps-support)
- [Datadog MCP Apps: Interactive experiences in AI workflows（Datadog, 2026-06-09）](https://www.datadoghq.com/blog/datadog-mcp-apps/)
- [Interactive connectors can now open the whole tool in Claude（Claude Changelog, 2026-11-10）](https://claude.com/changelog/interactive-connectors-full-tool)
- [MCP Apps: Extending servers with interactive user interfaces（Hacker News, 2025-11-23）](https://news.ycombinator.com/item?id=46020502)
- [MCP Apps: Sandboxed UIs and Their New Attack Surface（Replyant, 2026-07）](https://replyant.com/lab/mcp-apps-ui-attack-surface/)
- [Terms and data protection for using the hosted MCP server in a commercial product（excalidraw/excalidraw-mcp #120）](https://github.com/excalidraw/excalidraw-mcp/issues/120)
- [Server Configuration：MCP Apps（github/github-mcp-server）](https://github.com/github/github-mcp-server/blob/main/docs/server-configuration.md#mcp-apps)
- [Introducing MCP Apps Support in Insiders Mode（github/github-mcp-server Discussion #2048）](https://github.com/github/github-mcp-server/discussions/2048)
- [FastMCP：MCP Apps](https://gofastmcp.com/docs/apps/overview)

**関連する自分の記事**

- [チャットは“ほぼ”間違った UI？ GitHub Blog「When chat is the wrong UI」を読んで、Canvas で自作ツールを作ってみた](https://qiita.com/shahin0809/items/38c3709c05ae7ab3adb1)
- [エージェントの返答を「見て分かる」形で受け取る：VS Code の /html-preview と /vscode-ui、画面添付と Mark Up を整理した](https://qiita.com/shahin0809/items/2719c0039c4e947cf05d)
- [PR artifacts と Agent Merge：エージェントが作った PR を、証跡つきでレビューする](https://qiita.com/shahin0809/items/9e0bf9daed8d313f064d)
