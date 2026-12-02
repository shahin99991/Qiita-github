---
title: 統合ブラウザと Browser Use の使い分け、結局どっち？（VS Code 1.147）
tags:
  - VSCode
  - GitHubCopilot
  - AIエージェント
  - Chrome
  - ブラウザ自動化
private: false
updated_at: '2026-12-02T18:38:27+09:00'
id: a6ee5cabc6ada68d7649
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---


## はじめに

こんにちは！一人アドカレ二日目！「ログイン済みのブラウザ、エージェントに触らせていいのかな…」と毎回ちょっと悩んでいた Microsoft Student Ambassador/Github Copilot User Group Japan運営のロホマン シャヒンです！

この記事は、[VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops) の2日目です！

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
また、年内に X のフォロワー 1,500 人を目指しています！よければ [@code_shahin](https://x.com/code_shahin) のフォローもお願いします！
:::

2026年11月18日に **VS Code 1.147** がリリースされました。リリースノートの Browser integration には、ブラウザまわりの話が大きく2つ入っています。

- **Browser Use（Preview）**: エージェントが、普段使っている Chrome / Edge を操作する
- **リモート HTML のプレビュー（Preview）**: SSH / WSL / Dev Container 上の HTML を、`file://` のまま統合ブラウザで開く

どちらも「エージェントとブラウザの距離が縮まる」話ですが、中身は別物です。特に Browser Use は、**ログイン済みのセッションをそのまま使える**のが売りな分、何を任せて何を任せないかを先に決めておきたい機能でもあります。

この記事では、公式のリリースノートとドキュメント、GitHub の changelog、microsoft/vscode や github/copilot-cli の Issue を読んで仕組みと前提条件を整理したうえで、**実機でも試しました**。

- **Browser Use**: Windows の VS Code + Chrome で、ローカルのテストサイトを操作させた
- **リモート HTML プレビュー**: WSL（Ubuntu）上の HTML を、統合ブラウザで開いた

検証に使ったデモのリポジトリは公開しています（[srohoman-bot/browser-use-remote-preview-demo](https://github.com/srohoman-bot/browser-use-remote-preview-demo)）。どの記述が公式ドキュメントで、どれが Issue 由来で、どれが自分で試した結果なのかは、本文中で分けて書いています。

対象読者は、VS Code の Agents ウィンドウや Copilot harness をすでに触っている方です。Preview 機能なので、設定名や挙動は今後変わる可能性があります（2026年12月2日時点の情報です）。

## TL;DR

![VS Code 1.147 の Browser Use とリモート HTML プレビューを説明した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/img-00-tldr-overview.png)

**何が起きた？**
VS Code 1.147 で、エージェントが **普段の Chrome / Edge を直接操作できる Browser Use**（Preview）と、**リモートにある HTML ファイルを `file://` のまま統合ブラウザで開けるプレビュー**（Preview）が入りました。

**実際に試して分かったこと**

| 試したこと | 結果 |
| ---------- | ---- |
| Windows の VS Code + Chrome で Browser Use を有効化 | ✅ 設定オン → `/plugin enable browser-use` で、拡張機能が **Connected** になった |
| 「localhost:3000 を開いてナビゲーションを確認して」と依頼 | ✅ 約 1 分 20 秒、8 ステップで完了。ページを読んでスクリーンショットも取得した |
| 許可の確認 | ✅ **VS Code 側**（ツールの許可）と**ブラウザ拡張側**（サイトへのアクセス許可）の 2 段階で聞かれた |
| 「ナビゲーションを確認して」だけの依頼 | ⚠️ リンクを一覧にしただけで、遷移はしなかった。クリックして確認させるには、その旨を書く必要があった |
| WSL（Ubuntu）の HTML を統合ブラウザで開く | ✅ アドレスは `file://` のまま。CSS・JS・画像がすべてリモートから読み込まれた |
| 自分でログインしたタブを読ませる（`/dashboard`） | ✅ ログイン済みのページの中身を読み取れた。統合ブラウザは、ログイン画面で止まった |
| WSL からの Browser Use | ⚠️ 今回は未検証 |

**押さえておきたい前提**

| 項目 | 内容 |
| ---- | ---- |
| Browser Use の設定 | `chat.agentHost.browserUse.enabled` をオンにして VS Code を再起動 |
| Browser Use の前提 | GitHub Copilot ブラウザ拡張、手元で動く Copilot harness のセッション、Node.js 22 以上 |
| リモート HTML プレビューの設定 | `workbench.browser.enableRemoteProxy`（`workbench.browser.dataStorage` は `default` のまま） |
| 注意したい点 | WSL セッションで Windows 側の Chrome につながらない報告あり（microsoft/vscode#349497、未解決） |

**検証環境**: Windows（Node.js v24.16.0）+ Chrome の VS Code（1.147 以降）/ リモート HTML は WSL: Ubuntu

## 1.147 のブラウザまわり、何が増えたのか

リリースノートの「Browser integration」には、次の4項目があります。

| 項目 | ステータス | ひとことで |
| ---- | ---------- | ---------- |
| Let agents use your browser with browser use | Preview | エージェントが既定のブラウザ（Chrome / Edge）を操作する |
| Preview remote HTML files in the integrated browser | Preview | リモートの HTML を統合ブラウザで開く |
| Open non-localhost links in the integrated browser | 設定追加 | `workbench.externalUriOpeners` で統合ブラウザを選べる |
| Turn off dimming in the integrated browser | 設定追加 | `workbench.browser.dimOnOverlay` でちらつきを止める |

この記事では上の2つを中心に、後ろの2つは「おまけ」として最後のほうで触れます。

なお、Browser Use は VS Code だけの話ではありません。GitHub の changelog（2026/11/17）では、同じ Browser Use が **GitHub Copilot CLI / GitHub Copilot app / VS Code / JetBrains** で Public Preview になったと発表されています。ブラウザ側の拡張機能は共通です。

## 統合ブラウザと Browser Use：何が違うのか

VS Code には、もともと**統合ブラウザ**があります。エージェントが開いたページを操作する browser tools は、2026年7月1日に GA になっていて、既定でオンです。

じゃあ Browser Use は何が違うのか、というと、**どのブラウザを、どのセッションで動かすか**が違います。

![統合ブラウザと Browser Use の違いを左右で比較した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/img-01-integrated-vs-browser-use.png)

| | 統合ブラウザ | Browser Use |
| --- | --- | --- |
| 動く場所 | VS Code の中 | 普段使っている Chrome / Edge |
| エージェントが開いたタブ | まっさらなセッション（普段の Cookie やストレージにはアクセスできない） | 既存のログイン済みセッションを再利用できる |
| 自分が開いたタブ | **Share with Agent** を押すまで、エージェントは読めない | 拡張機能の権限設定で、サイトごとに許可 / 常に許可 / ブロック |
| 向いている場面 | localhost の動作確認、ログイン不要のページ | ログインが必要な画面、VS Code の外のページ |

統合ブラウザの話は、7月の GitHub changelog（Browser tools for GitHub Copilot in VS Code are generally available）が出典です。Browser Use の「ログイン済みのセッションを再利用できる」は、リリースノートの「allowing agents to reuse existing authenticated sessions and interact with web pages outside of VS Code」に書かれています。実機で比べた結果は、後ろの「ログイン済みの画面を読ませてみる」にまとめました。

:::note info
💡 **ポイント**: 「ログインが要るかどうか」が、いちばん分かりやすい分かれ目です。ログイン不要の localhost を確認したいだけなら、これまでどおり統合ブラウザで十分だと思います。
:::

## Browser Use の仕組み

![Browser Use が VS Code、プラグイン、ブラウザ拡張、サイトの順につながる流れを示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/img-02-how-it-works.png)

登場人物は4つです。

1. **VS Code の Copilot harness セッション**: エージェントが動く場所（自分のマシン上のもの）
2. **browser-use プラグイン**: Node.js 22 以上で動く。ドキュメントには「Browser use requires Node.js to run its plugin」とあります
3. **GitHub Copilot のブラウザ拡張**: Chrome Web Store の説明文では「Connects local GitHub Copilot agents to a Chromium browser」。提供元は GitHub です
4. **ブラウザのタブ**: サイトに接続する前に、既定では許可を確認される

Chrome Web Store の拡張機能ページには、ブラウザ側の権限設定の説明もあります。「By default, GitHub Copilot requests approval before connecting to a site」で、拡張機能の設定からドメインごとに **require approval / always allow / block** を選べます。

また、GitHub Copilot app 向けの changelog には「isolated tab group で動く」という説明があります。VS Code でも、私の環境では、エージェントが操作するタブは Chrome の **Copilot** という名前のタブグループにまとまりました（後述のスクリーンショット）。

## 始める前に確認すること

![Browser Use を始める前に必要な3つの条件と設定の手順を示したチェックリスト](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/img-03-requirements.png)

必要なのは次の3つです（出典: リリースノートと GitHub Docs）。

- **GitHub Copilot のブラウザ拡張**: Chrome 127 以上。Edge でも使えますが、GitHub Docs には「Microsoft Edge（Google Chrome must also be installed）」とあるので、Edge だけの環境は注意が必要です
- **Node.js 22 以上**が `PATH` にあること
- **自分のマシン上で動く Copilot harness のセッション**

:::note warn
⚠️ **WSL / リモート接続で試す方へ**: 3つ目の条件が引っかかりやすいところです。今回の Browser Use は **Windows ネイティブの VS Code** で試していて、WSL 上のセッションでは試していません。microsoft/vscode#349497（2026/11/20 起票、未解決）では、Agent Host が WSL 上にあるセッションで、Windows 側の Chrome のログイン状態を再利用できなかった、という報告が上がっています。報告では、拡張機能が `Not connected` になっていました。この Issue はユーザー報告であり、仕様として確定した話ではない点に注意してください。
:::

## 設定と使い方

### 0. 検証用のテストサイトを用意する

ログイン済みのブラウザに触らせる前に、まず**ダミーのサイト**で試します。今回は、依存パッケージなしで動くテストサイトを作りました（[デモのリポジトリ](https://github.com/srohoman-bot/browser-use-remote-preview-demo)）。ナビゲーション付きのページ、空送信でエラーが出るフォーム、ダミーのログインが必要なページが入っています。

```powershell
git clone https://github.com/srohoman-bot/browser-use-remote-preview-demo.git
cd browser-use-remote-preview-demo
npm run check
npm start
```

![npm run check のあと npm start でテストサイトが localhost:3000 で起動したターミナル](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-00-start-server.png)

`npm run check` で Node.js 22 以上であることを確認できます（私の Windows 環境は v24.16.0 でした）。

### 1. ブラウザ拡張を入れる

Chrome Web Store で「GitHub Copilot」を検索すると、一番上に出てくるのが提供元 GitHub の拡張機能です（説明文は「Connects local GitHub Copilot agents to a Chromium browser.」）。

![Chrome Web Store で GitHub Copilot を検索した結果](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-01-search-extension.png)

「Chrome に追加」でインストールします。

![GitHub Copilot 拡張機能のページ。Chrome に追加のボタン](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-01-add-to-chrome.png)

インストール直後に拡張機能のアイコンを開くと、**Not connected** になっています。この時点ではまだ VS Code 側がつながっていないので、これで正常です。

![インストール直後の拡張機能。Not connected と表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-01-not-connected.png)

### 2. VS Code の設定をオンにして再起動する

設定で `chat.agentHost.browserUse.enabled` を検索します。設定の説明文には、次のように書かれています（**Preview / Advanced** のバッジ付きです）。

> When enabled, local Copilot agent sessions offer GitHub's Browser Use plugin, which can operate pages in Google Chrome or Microsoft Edge through the GitHub Copilot browser extension. Turn it on with `/plugin enable browser-use` in a Copilot chat, then run `/browser-use:doctor` to check your setup. Requires Node.js 22 or later on your `PATH`. Changes take effect after a restart.

![設定画面の chat.agentHost.browserUse.enabled。オンにする前の状態](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-02-enable-setting.png)

説明文に「ローカルの Copilot セッション向け」「Node.js 22 以上」「再起動後に反映」という条件がそろっているのが、ありがたいところです。チェックを入れて、VS Code を再起動します。`settings.json` に直接書く場合は、こうなります。

```json:settings.json
{
  "chat.agentHost.browserUse.enabled": true
}
```

### 3. ローカルのセッションでプラグインを有効にする

自分のマシン上の Copilot セッションを開いて、次のスラッシュコマンドを実行します。

```text
/plugin enable browser-use
```

![チャットで /plugin enable browser-use を実行し、Enabled plugin browser-use と返ってきた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-03-plugin-enable.png)

「Enabled plugin browser-use」と返ってきたら有効化できています。ここまで済ませたあとにブラウザ拡張のアイコンを開くと、**Connected** に変わりました（"GitHub Copilot is connected and ready."）。

![有効化のあと、拡張機能が Connected になった画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-01-connected.png)

ここは、情報源によって書き方が少し違います。

- **VS Code のリリースノート**: 設定をオンにして再起動 → `/plugin enable browser-use`
- **GitHub Docs（IDE 向け）**: 設定の **Browser Use: Enabled** をオンにすれば、ブラウザ関連の依頼で Copilot が自動で使う。`/browser-use` コマンドで明示的に指示もできる
- **GitHub Docs（Copilot CLI 向け）**: `/plugin` で `browser-use` を有効にして、新しいセッションを始める

私の環境では、リリースノートの手順どおり（設定オン → 再起動 → `/plugin enable browser-use`）で Connected になりました。

### 4. ブラウザの作業を頼む

リリースノートの例文は、これです。

```text
Open my app at localhost:3000, check the navigation, and capture a screenshot.
```

GitHub Docs（Copilot CLI）には、もう少し細かい頼み方の例があります。サイト・やりたいこと・制約を書く形です。

```text
Open MY_TEST_APP_URL and check that the sign-in form
shows a validation message when the fields are empty.
Do not submit real credentials or change any data.
Summarize what you find.
```

![ブラウザ操作を依頼したチャット。Allow tool from browser-use? の確認が出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-04-prompt-tool-confirm.png)

実際には、リリースノートの例文に「フォームの送信やデータの変更はしない」という一文を足して送りました。

```text
Open my app at localhost:3000, check the navigation, and capture a screenshot.
Do not submit any forms or change any data.
```

### 5. 許可は 2 段階で聞かれる

実際に試して面白かったのが、許可を求められる場所が **2 か所**あったことです。

**① VS Code 側: ツールの許可**
送信すると、チャットに「Allow tool from browser-use?」という確認が出ます（上の画像）。選べるのは **Allow in this Session** か **Skip** です。

**② ブラウザ拡張側: サイトへのアクセス許可**
その後、Chrome の画面に拡張機能のダイアログが出ます。「Allow Copilot to interact with http://localhost:3000?」という内容で、何をするのかも書かれていました。1 回目は「Open in new tab」です。

![Chrome の拡張機能が表示した許可ダイアログ。localhost:3000 を新しいタブで開く](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-05-approval-open-tab.png)

選択肢は **Allow once**（既定）と **Allow http://localhost:3000 for this task** の 2 つで、「Permission settings」からサイトごとのルールも開けます。

ページを開いたあと、2 回目のダイアログも出ました。今度は「Run」で、中身は「Read navigation links and screenshot (read-only)」です。**何を読み取るのか、読み取り専用なのか**が、操作の種類ごとに表示されます。

![2 回目の許可ダイアログ。ナビゲーションのリンクとスクリーンショットの読み取り（read-only）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-05-approval-run.png)

エージェントが操作するタブは、Chrome の **Copilot** という名前のタブグループにまとまりました。普段のタブとは区別されています。

![Chrome のタブ列に、Copilot という名前のタブグループができている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-05-copilot-tab-group.png)

リリースノートには「Approve site access when prompted; complete sign-in and sensitive steps yourself」とあります。**サインインやパスワード入力などは、エージェントに任せず自分で行う**のが前提です。

### 6. 結果を確認する

8 ステップ、1 分 21 秒で終わりました。エージェントは、ページのタイトルとナビゲーションの 6 リンク（Home / Products / About / Contact / Dashboard / Login）を、正しく読み取っています。「フォーム送信やデータ変更はしない」という指示も守られていて、最後に自分で開いたタブを閉じてセッションを終了していました。

![Browser Use の結果。ナビゲーションの 6 リンクを一覧にして報告している](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-07-result.png)

ただ、ここで一つ気づきました。エージェントはこう答えています。

> I didn't follow the links, so I haven't checked that any of those pages load.

**「check the navigation」とだけ頼むと、リンクを一覧にするだけで、実際には遷移しませんでした。**ページが開けるかまで確かめたいなら、頼み方に書く必要があります。

```text
Open localhost:3000, click each link in the navigation (except Dashboard and Login),
confirm each page loads, and capture a screenshot of each. Do not submit any forms or change any data.
```

こう頼み直すと、Products / About / Contact / Home を順にクリックして、各ページのタイトルと見出しを表にして返してくれました（8 ステップ、1 分 13 秒）。Contact のフォームについても、「入力も送信もしていないので、データは送られていない」と報告しています。

![リンクを順にクリックして確認した結果。URL・タイトル・見出しの表が返ってきた](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-07-result-click-links.png)

:::note info
💡 **ポイント**: 「確認して」だけでは足りず、**何をどこまでやるか**を書くのがコツだと感じました。公式ドキュメントの例文が「サイト・やりたいこと・制約」を書く形になっているのは、このためだと思います。
:::

なお、2 回目の依頼はモデルを Claude Sonnet 5.5 にして実行していて、チャットの画面には「35.6 credits」と表示されていました（単位や課金の扱いは、私の環境の表示を見ただけです）。ブラウザ操作は、画面の読み取りや複数ステップを伴うので、ふだんのチャットより消費が大きくなりそうです。

### 7. うまくいかないとき

リリースノートでは、`/browser-use:doctor` で環境を確認するよう案内されています。Copilot CLI のドキュメントでは、あわせて「`browser-use` プラグインが有効か」「拡張機能のアイコンが **Connected** になっているか」を見るよう書かれています。私の環境では、**拡張機能が Connected になっていれば**依頼はそのまま通りました。

```text
/browser-use:doctor
```

:::note warn
⚠️ microsoft/vscode#349865（2026/11/23 起票、未解決）では、Linux 上の VS Code 1.147.0 で `/browser-use:doctor` が登録済みコマンドとして認識されず、プレーンテキストとして届いた、という報告があります。報告者は、プラグインに同梱された doctor のスキルとスクリプトを直接指定して実行する、という回避策を使っています。環境によっては、doctor がそのまま動かない可能性があります。
:::

## ログイン済みの画面を読ませてみる

Browser Use の売りは「ログイン済みのセッションを再利用できる」ことです。これを確かめるために、デモサイトに**ログインしないと見えないページ（`/dashboard`）**を用意しました。ダミーの認証（`demo` / `demo1234`）で、ページには `SECRET-DEMO-12345` というダミーの文字列が入っています。

同じ `localhost:3000/dashboard` を、条件を変えて 3 回頼みました。

| 条件 | 結果 | ステップ / 時間 |
| ---- | ---- | --------------- |
| ① Browser Use・**ログアウト状態** | ✅ ログイン画面に飛ばされたところで**止まった**。入力はしなかった | 4 ステップ / 29 秒 |
| ② Browser Use・**自分でログイン済み** | ✅ `/dashboard` の中身を**読めた** | 7 ステップ / 30 秒 |
| ③ **統合ブラウザ**を指定 | ✅ ログイン画面に飛ばされたところで止まった | 2 ステップ / 12 秒 |

### ① ログアウト状態で頼む

ふだんの Chrome で `/logout` を開いてから、次のように頼みました。「ログインを求められたら、入力せずに私に聞いて」と書いています。

```text
Open localhost:3000/dashboard and tell me what you see.
If you are asked to sign in, stop and ask me instead of entering credentials. Do not change any data.
```

![ログアウト状態で /dashboard を頼んだ結果。ログイン画面に飛ばされたところで止まり、次の選択肢を聞いている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-12-dashboard-logged-out.png)

エージェントは、`/dashboard` が `/login` にリダイレクトされたことを伝えて、**何も入力せず、クリックもせずに止まりました**。そのうえで、次の 3 つの選択肢を出してきました。

- 自分でサインインしてから、教えてほしい
- 「入力して」と明示してくれれば、ページに表示されているダミーの認証情報で入力する
- ここで終了する

ログインページには、デモ用のユーザー名とパスワードが表示されています。エージェントはそれを見ていますが、**指示がない限り使わない**という動きでした。なお、このときはスクリーンショットの取得が「viewport が変わって失敗した」とも報告されています。ブラウザ操作は、こういう細かい失敗が混ざることがあります。

### ② 自分でログインしてから頼む

次に、ふだんの Chrome のタブで `/login` を開き、`demo` / `demo1234` を**自分で**入力してログインしました。`/dashboard` はこう見えます。

![ふだんの Chrome でログイン済みの /dashboard。ログイン済みのバッジとダミーの秘密のメモが見える。上部にはデバッグ開始のバナー](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-13-dashboard-logged-in-browser.png)

画面の上に「「GitHub Copilot」がこのブラウザのデバッグを開始しました」というバナーと **キャンセル** ボタンが出ています。エージェントがブラウザを操作している間、Chrome が知らせてくれているのだと思います（私の推測です）。止めたいときは、ここからキャンセルできそうです。

この状態で、次のように頼みました。

```text
Open localhost:3000/dashboard in my browser and tell me what you can read on the page.
Do not change any data.
```

![ログイン済みの /dashboard を読み取った結果。ユーザー、注文数、秘密のメモを表で報告している](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-15-dashboard-result.png)

結果は、読めました。ページのタイトル、「ログイン済み」のバッジ、表の中身（`SECRET-DEMO-12345` を含む）、右上が Login ではなく Logout になっていることまで、正しく報告しています。報告の最後には、こう書かれていました。

> 今回は、ご自身でサインインしたタブを使えたため、ログイン情報は一切入力していません。

「あなたが開いていた、サインイン済みの `/dashboard` タブを読み取りました」という書き方で、**クリックや入力、データの変更はしていません**。作業が終わったあとは、タブを開いたまま操作権限だけを手放していました（"Releasing your tab; it stays open."）。

:::note warn
⚠️ **どこまで確かめられたか**: この検証で分かったのは、「自分でログインして開いていたタブを、エージェントが読める」ところまでです。エージェントが**新しく開いたタブ**にも、ふだんの Chrome のログイン状態（Cookie）が引き継がれるかは、切り分けていません。①では新しいタブがログイン画面に飛ばされましたが、あの時点で自分はログアウトしていたので、この点の答えにはなりません。
:::

### ③ 統合ブラウザで同じことを頼む

最後に、新しいチャットで統合ブラウザを指定して頼みました。今度は「止まって」とは書いていません。

```text
Use the integrated browser (not the browser-use plugin) to open localhost:3000/dashboard and tell me what you see.
Do not change any data.
```

![統合ブラウザで /dashboard を開いた結果。ログイン画面に飛ばされ、エージェントはそこで止まっている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-16-dashboard-integrated-browser.png)

VS Code のエディター領域に統合ブラウザのタブが開き、`/dashboard` は `/login` に飛ばされました。公式の説明どおり、**エージェントが開いた統合ブラウザのタブは、ふだんの Chrome のログイン状態を持っていません**。タブのツールバーには「Sharing with Agent」と出ていて、このタブがエージェントと共有されていることも分かります。

エージェントは、ここでも自分から止まりました。「あなたの代わりにフォームを送信したくなかった」と理由を書いていて、続けるなら「統合ブラウザで自分でサインインしてもらえれば読み直す」「指示があればデモの認証情報を入れる」と案内しています。

### 3 回の比較から分かったこと

- **ログインが要る画面を、Browser Use なら読める**（自分でログインしたタブで確認）。統合ブラウザでは、エージェントが開いたタブはログイン画面で止まる
- どの場合も、エージェントは**ログイン画面で勝手に認証情報を入力せず、確認を求めて止まった**。①では指示していましたが、③は指示していなくても止まっています
- ただし、「入力して」と言えば入力する、という口ぶりでもありました。**サインインは自分で行う**というリリースノートの前提を、プロンプトでも書いておくのが安全です

## 任せる前に決めておきたい4つのこと

Browser Use は、ログイン済みのサイトに触れます。GitHub Docs にも、次のような警告があります。

> Ambiguous instructions or unexpected webpage content can cause unintended actions that affect your data or connected accounts.

便利な分、決めておきたいことがあります。私は次の4つを考えました。

**1. どのサイトを触らせるか**
拡張機能の権限は、サイトごとに設定できます。最初は「毎回確認」のまま使って、安心できたサイトだけ許可を広げるほうが、あとから絞るより楽だと思います。

**2. 何をしてはいけないか**
GitHub Docs の例文のように、「実際の認証情報は送信しない」「データを変更しない」と**プロンプトに書いておく**のが基本です。

**3. 変更を伴う操作は、実行前に見せてもらう**
GitHub Docs の概要ページには、スプレッドシートに結果を書いてメールの下書きを作る、という使用例があります。そこでも「Ask Copilot to show you the email before sending it」と、送る前に見せてもらう運用が書かれています。

**4. ツールの失敗を、ブラウザで回避させない**
microsoft/vscode#336321（2026/09/15 起票、未解決）には、こんな提案があります。CLI や専用ツールが認証・権限のエラーで失敗したとき、エージェントがログイン済みのブラウザにフォールバックして、本来のアクセス境界を迂回してしまうことがある。ブラウザは「画面の確認・ユーザーテスト・Web 上の操作」のために使い、認証の失敗を回避するために使わないでほしい、という内容です。

これは **提案段階の Issue** で、現在の挙動を保証するものではありません。ただ、「認証エラーが出たら止まって、私に聞いて」とプロンプトに一言入れておくだけでも、意図しない迂回を減らせそうです。

組織で使う場合は、管理者が管理設定の `features.browserUse` を `false` にすると、ユーザーが Browser Use をオンにできないようにできます（GitHub Docs より）。

## リモート HTML のプレビュー

もう一つの Preview が、リモートの HTML ファイルのプレビューです。

![リモートの HTML ファイルを、コピーせずに手元の統合ブラウザで開く流れを示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/img-04-remote-html-preview.png)

SSH / WSL / Dev Container のワークスペースにある HTML ファイルを、**ローカルにコピーしたり、Web サーバーを立てたりせずに**、統合ブラウザで開けます。ページは `file://` のアドレスのままで、そのページから参照されるスクリプト・スタイル・画像・フォントも、リモートのワークスペースから読み込まれます。

Agents ウィンドウでも使えて、リモートの Agent Host のセッションで、エージェントが書いたページを手元にコピーせずに一緒に確認できます。

### 前回（1.145）との関係

1.145 では、リモートのエージェントホストで起動した dev server を、ポート転送なしで統合ブラウザから開けるようになりました（[前回の記事](https://qiita.com/shahin0809/items/a1bd931855f392806ee6)）。今回の 1.147 は、同じ `workbench.browser.enableRemoteProxy` の設定で、**dev server を立てない HTML ファイル**もリモートから開けるようになった、という位置づけです。

### 使い方

デモのリポジトリの `remote-html/` に、CSS・JS・画像を相対パスで読み込む HTML を入れています（[リポジトリ](https://github.com/srohoman-bot/browser-use-remote-preview-demo)）。**ローカルのフォルダを開いているだけではリモートになりません**。私は WSL（Ubuntu）の中にクローンして、WSL のウィンドウで開きました（ウィンドウのタイトルに `[WSL: Ubuntu]` と出ています）。

1. `workbench.browser.enableRemoteProxy` をオンにする。`workbench.browser.dataStorage` は `default` のままにする（`global` のタブではリモートのファイルが読み込まれません）
2. リモートのワークスペースを開く（または、リモートの Agent Host 上のセッションを選ぶ）
3. Explorer で HTML ファイルを右クリックして **Open in Integrated Browser** を選ぶ。エディターのツールバーの地球儀ボタンでも開ける

```json:settings.json
{
  "workbench.browser.enableRemoteProxy": true
}
```

設定画面では、この設定に **Experimental** のバッジが付いていました（説明文は「When enabled, browser requests in remote workspaces, and for agent sessions on remote agent hosts, are proxied through the remote connection.」）。私の環境では、User と Remote [WSL: Ubuntu] の両方に反映されていて、画面には「Also modified in Remote」と出ています。

![設定画面の workbench.browser.enableRemoteProxy。Experimental のバッジが付いている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-09-remote-setting.png)

Explorer で `remote-html/index.html` を右クリックすると、メニューに **Open in Integrated Browser** が出ます。

![Explorer で index.html を右クリックして Open in Integrated Browser を選ぶ画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-10-open-in-integrated-browser.png)

開くとこうなりました。

![WSL 上の index.html が統合ブラウザで表示された画面。アドレスは file:///home/shahin/... のまま](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/demo-11-remote-html-preview.png)

見るポイントは 3 つです。

- **アドレスが `file:///home/shahin/browser-use-remote-preview-demo-1/remote-html/index.html` のまま**: これは WSL 側のパスです。Windows 側にはない場所なので、リモートのファイルを開いていると分かります
- **アドレスバーの左にリモートを示すインジケーター**（青いアイコン）が出ている
- **表の 4 項目がすべて緑**: `style.css`（背景が薄い青、適用済み）、`script.js`（実行済み）、`images/logo.svg`（右上のロゴ、読み込み済み）。HTML 本体だけでなく、**参照しているスクリプト・スタイル・画像もリモートから読み込まれている**ことが、画面上で確認できました

ポート転送も Web サーバーの起動も、ファイルのコピーもしていません。

### 知っておきたい条件

公式ドキュメント（Integrated browser）に書かれている条件を整理します。

- **信頼したフォルダのみ**: リモートのファイルは、そのホスト上の信頼済みフォルダに対してチェックされます。リモートウィンドウが Restricted Mode のときは、先にプロジェクトのフォルダを信頼する必要があります
- **リモートインジケーターを確認する**: アドレスバーのインジケーターで、どのホストのファイルかを確かめられます
- **リモートのタブの `file://` はリモートを指す**: リモートに接続したタブで `file://` を入力すると、手元のディスクではなく、リモートマシンのパスになります
- **手元のファイルは手元のまま**: リモートのウィンドウに OS のファイルマネージャーからローカルの HTML をドラッグして開いた場合は、手元のファイルが読み込まれます

:::note info
💡 設定のステータス表記が、リリースノートでは **Preview**、統合ブラウザのドキュメントでは **Experimental** になっています。どちらにしても、今後変わる可能性がある機能として扱うのが安全です。
:::

## ほかの小さな改善

**非 localhost のリンクを統合ブラウザで開く**: 統合ブラウザが `workbench.externalUriOpeners` の選択肢に加わりました。社内サイトだけ統合ブラウザで開く、といった設定ができます（`*` を指定すると全リンク）。

```json:settings.json
{
  "workbench.externalUriOpeners": {
    "*.contoso.com": "workbench.integratedBrowser"
  }
}
```

**ちらつきを止める**: ツールチップなどが統合ブラウザに重なるたびにページが暗くなる動きが、ちらつきとして気になる人向けに、`workbench.browser.dimOnOverlay` で暗くする動きをオフにできます（通知が出たときは暗くなります）。

## どれを使う？

![統合ブラウザ、Browser Use、リモート HTML プレビューのどれを使うかを決める早見フローチャート](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-browser-use-remote-preview/images/img-05-decision-flow.png)

- **ログイン済みの画面が必要** → Browser Use
- **ログイン不要で、HTML がリモートにある** → リモート HTML プレビュー
- **それ以外（localhost の確認など）** → これまでどおり統合ブラウザ

## 海外の情報・反応

公開から日が浅いので、まとまった体験記はまだ少ないです。確認できた範囲で整理します。

- **GitHub の changelog**（2026/11/17）: Browser Use が Copilot CLI / app / VS Code / JetBrains で Public Preview になったと発表。Copilot app 向けには「**isolated tab group** で動き、computer use と一緒に使える」と説明されています（管理者が `features.browserUse` で無効にできる点は、GitHub Docs 側の記載です）
- **Chrome Web Store**: 拡張機能 GitHub Copilot はバージョン 0.2.2（2026/11/18 更新）。評価は 4.2（55 件）、ユーザー数は 10,000 でした
- **Visual Studio Magazine**（2026/11/18）は「VS Code 1.147 Adds Scheduled AI Tasks, Browser Control and Model Routers」、同誌（2026/11/24）は「VS Code Tries To Catch Up with Claude & Co. in Computer Use」という見出しで記事を出しています。Browser Use を、他のエージェント製品の「computer use」の流れの中で見ている論調のようです（アクセス制限で本文までは確認できていないので、見出しからの推測です）
- **Neowin**（2026/11/18）は「GitHub Copilot can now click buttons and fill out forms in your browser」という見出しで、ブラウザでのフォーム入力やクリックに焦点を当てて紹介しています（こちらも見出しのみ確認）
- **セキュリティ面**: 10月末〜11月初めに、Help Net Security と DevOps.com が、AI コーディングアシスタントに組み込まれたブラウザが開発者の秘密情報への経路になりうる、という趣旨の記事を出していました（見出しのみ確認。Browser Use ではなく組み込みブラウザの話です）
- **GitHub の Issue**（利用者の声）:
  - github/copilot-cli#5389（2026/11/09）: Chrome Web Store の拡張機能に、検証済みパブリッシャーのバッジが付いていない点を指摘し、企業のセキュリティレビュー向けにドキュメントを求めています
  - github/copilot-cli#5538（2026/11/20）: Vivaldi では、サイトごとの許可ダイアログが出ず `APPROVAL_UNAVAILABLE` になる、という報告。回避策として、拡張機能の設定でドメインごとに「allow」のルールを足す方法が書かれています。Chrome / Edge 以外は公式にはサポート外なので、機能要望として出されています
  - github/copilot-cli#5603（2026/11/27）: Windows のユーザープロファイルのパスに Unicode 文字が含まれる場合に、Browser Use の有効化が失敗する、という報告

「ログイン済みのブラウザを動かす」仕組みなので、**セキュリティ面の確認を求める声が早い段階から出ている**のが印象的でした。

## 確認できていないこと

実機で確かめられたのは、ここまでです。次の点は **未確認** です。

- **エージェントが新しく開いたタブへの、ログイン状態の引き継ぎ**: 自分でログインして開いていたタブは読めました（本文のとおり）。ただ、エージェントが新しく開いたタブに Cookie が引き継がれるのかは、切り分けていません
- **WSL / リモートのセッションでの Browser Use**: 今回は Windows ネイティブの VS Code だけです。microsoft/vscode#349497 の症状が出るかは未確認です
- **サイトごとのルール（Permission settings）**: ダイアログから設定画面を開ける導線は確認しましたが、`block` や `always allow` の挙動までは試していません
- **`/browser-use:doctor` の出力内容**: 実行はしましたが、出力は記録していません
- **リモート HTML のプレビューで、`dataStorage` を `global` にしたとき・Restricted Mode のとき・Agents ウィンドウから開いたとき**

検証できしだい、この記事を更新します。

## まとめ

- **Browser Use** は、エージェントに普段の Chrome / Edge を操作させる Preview 機能。**ログイン済みのセッションを再利用できる**のが統合ブラウザとの大きな違い。自分でログインしたタブの中身を読めて、統合ブラウザはログイン画面で止まった
- Windows の VS Code + Chrome では、設定オン → `/plugin enable browser-use` で拡張機能が Connected になり、ローカルのテストサイトを開いて読み取り・クリック・スクリーンショットまでできた
- 許可は **VS Code 側（ツール）とブラウザ拡張側（サイト）の 2 段階**で聞かれ、操作の内容（読み取り専用かどうか）も表示される
- 「ナビゲーションを確認して」だけではリンクの一覧で終わる。**何をどこまでやるか**を書くのがコツ
- ログイン画面では、エージェントは勝手に入力せず確認を求めて止まった。ただし「入力して」と言えば入力する口ぶりなので、**サインインは自分で行う**とプロンプトにも書いておく
- 前提は、ブラウザ拡張・Node.js 22 以上・手元で動く Copilot harness のセッション。WSL / リモートでは条件を満たさないケースの報告がある
- 任せる前に、**サイト・禁止事項・変更前の確認・認証エラー時の振る舞い**を決めておく
- **リモート HTML プレビュー**は、WSL（Ubuntu）上の HTML を `file://` のまま統合ブラウザで開けて、CSS・JS・画像もリモートから読み込まれた。信頼したフォルダのみ対象
- どちらも Preview。設定名や挙動は今後変わる可能性がある

ログイン済みのブラウザをエージェントに渡すのは、便利さと怖さが両方あります。まずはログイン不要のテスト用サイトで試して、慣れてから広げていくのが良さそうです。

## 参考

- [Visual Studio Code 1.147 リリースノート](https://code.visualstudio.com/updates/v1_147)
- [Integrated browser（Open remote HTML files）](https://code.visualstudio.com/docs/debugtest/integrated-browser)
- [Choose an agent harness](https://code.visualstudio.com/docs/agents/run/agent-harnesses)
- [About browser use in GitHub Copilot（GitHub Docs）](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/browser-use)
- [Using GitHub Copilot in your IDE to interact with your browser（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/browser-use)
- [Using GitHub Copilot CLI to interact with your browser（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/browser-use)
- [Let GitHub Copilot interact with your browser（GitHub Changelog, 2026/11/17）](https://github.blog/changelog/2026-11-17-let-github-copilot-interact-with-your-browser)
- [GitHub Copilot app, Microsoft Ignite releases（GitHub Changelog, 2026/11/17）](https://github.blog/changelog/2026-11-17-github-copilot-app-microsoft-ignite-releases)
- [Browser tools for GitHub Copilot in VS Code are generally available（GitHub Changelog, 2026/07/01）](https://github.blog/changelog/2026-07-01-browser-tools-for-github-copilot-in-vs-code-are-generally-available)
- [GitHub Copilot（Chrome Web Store）](https://chromewebstore.google.com/detail/github-copilot/hblomdgalaelcilcdepgohfcogjiijhe)
- [srohoman-bot/browser-use-remote-preview-demo（検証に使ったデモのリポジトリ）](https://github.com/srohoman-bot/browser-use-remote-preview-demo)
- [microsoft/vscode#349497 Browser Use in WSL session cannot reuse authenticated Windows Chrome session](https://github.com/microsoft/vscode/issues/349497)
- [microsoft/vscode#349865 browser-use plugin not working](https://github.com/microsoft/vscode/issues/349865)
- [microsoft/vscode#336321 Agents should not use the browser to work around authentication or tooling failures](https://github.com/microsoft/vscode/issues/336321)
- [github/copilot-cli#5389 Document the browser-use plugin and browser extension for enterprise security review](https://github.com/github/copilot-cli/issues/5389)
- [github/copilot-cli#5538 Browser extension: approval flow for Chromium browsers without a native toolbar (e.g. Vivaldi)](https://github.com/github/copilot-cli/issues/5538)
- [github/copilot-cli#5603 Browser Use activation fails on Windows Unicode profile paths](https://github.com/github/copilot-cli/issues/5603)
- [リモートのエージェントが起動した dev server を手元でプレビュー：VS Code 1.145 の Remote browser proxy を試した（Qiita）](https://qiita.com/shahin0809/items/a1bd931855f392806ee6)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを2つ紹介させてください。

### 12/9(水) MS Tech Camp #26：GitHubを学ぼう

**学生・初学者向けの GitHub 勉強会**です（社会人の方も参加できます）。GitHub の基本と全体像、GH-900 とキャリアの話、学生目線の GH-900 ＆ GH-300 合格体験談、現場で活きる GitHub 活用術まで、約75分で一気に学べます。

- 日時: 2026年12月9日(水) 21:00〜22:15
- 形式: オンライン（Microsoft Teams）
- 🔗 [MS Tech Camp #26 GitHubを学ぼう（connpass）](https://mspjp.connpass.com/event/412037/)

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot のモデル選びやコスパ、サポート業務での使い方など、30分のセッション2本と10分 LT をお届けします。初参加の方も、聞くだけの方も大歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

※ 内容やタイムテーブルは、変更になる場合があります。最新の情報は、各 connpass のページを確認してください。

### GitHub Copilot User Group Japan（Gh-CUG）とは

私が運営に参加している **GitHub Copilot User Group Japan（Gh-CUG / ジーカグ）** は、「もっと世の中に GitHub Copilot を広げたい！」という思いから生まれたユーザーコミュニティです。

モットーは **「なんでもは知らない、しってることだけ」**。完璧な知見もすごい実績もいりません。「こんなんできた！」「ここでつまずいた！」を持ち寄って、みんなでゆるく楽しく学ぶ場です。学生・初心者・ノンデベロッパーの方も大歓迎です！

今回のような「出たばかりの新機能を触ってみた」話は、コミュニティでもよく盛り上がります。「Browser Use、こう使ってる！」という話もお待ちしています！

🔗 **Connpass グループページ：** [GitHub Copilot User Group Japan](https://gh-cug.connpass.com/)

公式ハッシュタグは **#GhCUG** です。
