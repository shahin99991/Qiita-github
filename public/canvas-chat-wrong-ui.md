---
title: >-
  チャットは“ほぼ”間違った UI？ GitHub Blog「When chat is the wrong UI」を読んで、Canvas
  で自作ツールを作ってみた
tags:
  - GitHubCopilot
  - VSCode
  - canvas
  - AIエージェント
  - GitHub
private: false
updated_at: '2026-12-08T05:18:33+09:00'
id: 38c3709c05ae7ab3adb1
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

<!--
【タイトル候補】
1. チャットは“ほぼ”間違った UI？ GitHub Blog「When chat is the wrong UI」を読んで、Canvas で自作ツールを作ってみた
2. 「stage and commit」を毎回 AI に頼むのをやめたい：Canvas で作る自分専用ツール
3. チャット欄の外に出る：GitHub Blog「When chat is the wrong UI」の要点と、VS Code での試し方

【画像について】
- img-00 〜 img-03 は GPT Image（最新モデル）で生成した解説図
- demo-01 〜 demo-06 は 2026/12/7 に撮った実機のスクリーンショット（demo-06 はパスの一部をぼかし済み、demo-05 は 3 枚を縦に結合）
- 元のスクショは images/_original/（.gitignore 済み）に退避
- 公開前に canvas-chat-wrong-ui/images/ を GitHub に push して raw URL を有効化すること

【公開前チェック】
- demo-procedure.md の「公開前チェック」を確認
-->

## はじめに

こんにちは！一人アドカレ７日目のロホマン シャヒンです！
この記事は、次の2つの Advent Calendar 2026 の７日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)
- [GitHub Copilot Advent Calendar 2026](https://qiita.com/advent-calendar/2026/github-copilot)

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

GitHub Blog に、「[When chat is the wrong UI](https://github.blog/ai-and-ml/github-copilot/when-chat-is-the-wrong-ui/)」（Burke Holland さん）という記事が出ています。タイトルどおり、「チャットって、たいていの場面で最適な UI じゃないよね？」という話です。

ブログの中に、こんな一節があります。

> Stop asking GPT-5.6 Sol Max to "stage and commit".

「stage and commit」のような操作を、毎回エージェントに頼むのはやめよう、という呼びかけです。ちなみに僕は、長いタスクを自律的にやらせるときは完全にエージェントに任せていますが、細かい変更や小規模なタスクでの Git 操作は、VS Code の標準機能の Source Control や GitLens などで済ませています（たまにめんどくさいときは、チャットで任せています(-_-;)笑）。なので、この指摘は自分の悩みというより、「ブログの言っていることを、実際に手を動かして確かめてみたい」という動機で読みました。

この記事は、**ブログの流れに沿って、書かれている例を VS Code で作ってみる**記事です。ブログの要点を整理しつつ、Connect 4、「stage and commit」のボタン化、SQLite ビューアの 3 つを、実際に作って動かします。

この記事で分かること:

- ブログの主張（チャットが標準になった理由と、Canvas が向いている場面）を、原文に沿って整理したもの
- Canvas が「小さなフルスタックアプリ」と呼ばれる理由
- 「毎回頼む」を「一度作る」に変える考え方と、損得の測り方
- ブログの例を VS Code で再現した 3 つのデモ（Connect 4、Git 操作パネル、SQLite ビューア）と、その実測値
- 公式が挙げている Canvas の活用例と、実務で使えそうな場面

:::note warn
この記事は、ブログの内容を日本語で整理して、自分の環境（2026年12月7日時点の VS Code）で試した記録です。ブログで紹介されている画面は「GitHub Copilot アプリ」のものです。VS Code では、Canvases は Copilot ハーネスのセッションで使える機能（1.142 時点では Preview、設定 `chat.canvases.enabled` を ON）として案内されています。バージョンによって仕様が変わる可能性があるので、実際に試す前に[公式ドキュメント](https://docs.github.com/en/copilot/how-tos/github-copilot-app/working-with-canvas-extensions)も見てください。
:::

## TL;DR

![チャットだけの作業から、Canvas で自分専用の UI を作る流れを示した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/img-00-tldr-overview.png)

**ブログの主張**
チャットは「みんなが何をしたいか分からない」から生まれた万能 UI。でも、**自分が何をしたいか分かっている作業**なら、専用の画面を作ったほうがいい。その専用画面が Canvas です。

**試した 3 つのこと**

| 試したこと | 結果 |
| --- | --- |
| Connect 4 を作る | ✅ 約 3 分半・60.2 クレジットで作成。エージェントが Canvas のアクションで手を打てた |
| Git 操作パネルを作る | ✅ 63 クレジットで作成。パネルでのステージ・コミットは **0 クレジット**。チャットで頼んだときは 1 回 3.2〜7.6 クレジット |
| SQLite ビューアを作る | ✅ 1 回の指示で作成（47.4 クレジット）。読み取り専用 |

**損得の目安**: 今回の環境では、Git パネルは **約 14 回使うと元が取れる**計算でした（チャット側が Haiku 4.5、作成側が Sonnet 5.5、チャットは文脈がほぼ空という条件つきです。普段のセッションでは、もっと早く元が取れるはずです）

**対象環境**: VS Code（Copilot ハーネスのセッション、`chat.canvases.enabled` ON）。検証は 2026年12月7日に実施。クレジットの数字は、チャットの応答画面に表示された値です

## ブログの主張を 3 行にまとめる

ブログの流れは、ざっくりこんな感じです。

1. チャットが AI の標準 UI になったのは、最初に人が馴染んだのと、「何に使うか分からない人」に対する万能な入口だったから
2. でも、**自分が何をするか分かっている**なら、その作業に合った UI を作るほうがいい
3. その UI を、エージェントに作ってもらえるのが **Canvas**

ちなみに、ブログ全体がちょっとふざけたトーンで、読んでいて楽しかったです。冒頭の「AI の実験は始まってもう 176 年…いや、まだ 3 年？」という掴みから笑いました。このノリは日本語にすると伝わりにくいので、原文もぜひ。

## Canvas は「小さなフルスタックアプリ」

ブログでは、Canvas を「GitHub Copilot アプリの中で動く、ブラウザの枠がない小さなフルスタックアプリ」と説明しています。ここが大事なポイントです。

![Canvas の画面側とサーバー側、そしてエージェントとの双方向のつながりを示した構造図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/img-01-canvas-architecture.png)

画面（UI）だけの Web ページと違って、**サーバー側のコード**を持っています。だから、外部 API を呼んだり、手元のマシンでコードを実行したりできます。そして、エージェントはそのサーバー側とやりとりできます。つまり、

- あなたは画面のボタンを押す
- エージェントは、Canvas が公開している「アクション」を呼ぶ
- どちらの操作も、**同じ状態**に反映される

という構造です。公式 Docs でも、カンバンの例で「人は UI で動かす、エージェントは `get_board` / `add_card` / `move_card` を呼ぶ」と説明されています。

作り方はシンプルで、`/create-canvas` スキルに、**人が何をできて、エージェントが何をできるか**を書くだけです。保存先は 2 種類あります。

| スコープ | 場所 | 使いどころ |
| --- | --- | --- |
| リポジトリ | `.github/extensions/` | チームで共有する Canvas |
| ユーザー | `~/.copilot/extensions/` | 自分のマシンだけで使う Canvas |

## 「エージェントを道具にしない」という発想

ブログの中でも、いちばん主張が強い部分です。

> When chat is the primary interface, it encourages you to use the agent to do everything. This is often just a pure waste of tokens. It's almost always better to have the agent build a tool where all future interactions are free vs treating the agent itself as the tool.

日本語にすると、こんな意味です（要約・意訳は僕によるものです）。

> チャットが主役だと、何でもエージェントにやらせたくなる。それは多くの場合、トークンの無駄になる。エージェントに**ツールを作らせて**、以降の操作をタダにするほうがいい。

![毎回チャットで頼む場合と、一度だけ Canvas を作らせる場合のコストの違いを比較した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/img-02-agent-as-tool.png)

ブログの例では、Winget のパッケージ管理 UI が出てきます。レジストリの検索、ローカルのパッケージのインストール・アンインストールまでできるのに、**AI は入っていません**。ブログには "There's no AI here, but that's the point." と書かれています。一度作ってしまえば、あとの操作はボタンを押すだけ、ということです。

もちろん、作るときにはクレジットがかかります。ちなみに別の公式ブログ（[How canvases make agentic workflows visible, steerable, and cost-efficient](https://github.blog/ai-and-ml/github-copilot/how-canvases-make-agentic-workflows-visible-steerable-and-cost-efficient/)）では、作り込んだ Canvas で約 2,000〜3,000 AI クレジットかかった例が紹介されています。だから「何でも Canvas にしよう」ではなく、**何度も繰り返す操作**ほど元が取れる、という考え方になります。

## 実際に作ってみる

ここからは、VS Code で試す 3 つのデモです。先に、前提をそろえておきます。

- Copilot ハーネスのセッションで、`chat.canvases.enabled` を ON にしている（設定を変えたら、**新しいセッション**を作る）
- 試す場所は、壊れてもいい検証用のリポジトリ
- 設定や開き方の詳しい手順は、[前の記事](https://qiita.com/shahin99991/items/81e6a6737b2254bdc6ed)にまとめています

### デモ 1: Connect 4 でエージェントと対戦する

ブログの最初の例です。Connect 4（四目並べ）を Canvas にして、エージェントと対戦します。ブログでは、次のプロンプトで作っています。

```text
Create a new canvas that uses the Connect 4 game to demonstrate the ability for the user to interact with the canvas for the canvas to talk to the agent and for the agent to control the canvas
```

今回は、同じ内容を日本語で、少し具体的にして送りました。

```text
/create-canvas Connect 4 の Canvas を作って。
- 私がボードをクリックして駒を置ける
- エージェントが、アクションで自分の手を打てる
- 勝敗が決まったら、画面に結果を表示する
```

送ると、エージェントが 48 ステップ・約 3 分 23 秒で Canvas を作ってくれました。右下に出ている消費は **60.2 クレジット**（Claude Sonnet 5.5）です。作った場所は `.github/extensions/connect4/` で、アクションは `get_state` / `drop_piece` / `new_game` の 3 つでした。

![/create-canvas で Connect 4 の Canvas を依頼して、作成が終わったチャット画面（赤枠が完了報告）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-01-connect4-prompt.png)

Canvas を開くと、チャットの横に盤面が出ます。僕は先手の赤で、いちばん左の列に置きました。

![チャットの横に開いた Connect 4 の Canvas（盤面を手で操作できる状態）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-02-connect4-board.png)

画面の表示が「エージェントの番です ― アクションで打つのを待っています」に変わったので、チャットで「あなたの番です。Canvas のアクションで打ってください」と送りました。すると、エージェントが `drop_piece` を呼んで、真ん中の列（4 列目）に黄色を打ちました。

![エージェントが Canvas のアクションを呼んで手を打った直後の盤面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-03-connect4-agent-move.png)

ちなみに、作成中のエージェントの動作確認で、アクション呼び出しが 1 回失敗して、タイミングを見直してリトライする場面もありました（チャットのログに出ていました）。生成直後の Canvas は、最初から完璧というより「動くけれど、細かいところは育てていく」感じです。

ここで分かるのは、**ゲームそのものより、「画面を触る人」と「アクションを呼ぶエージェント」が同じ状態を共有している**という点です。これが、チャット欄だけだと難しい部分なんですよね。

### デモ 2: 「stage and commit」をボタンにする

次が、この記事のメインです。ブログが「毎回エージェントに頼むのはやめよう」と名指ししていた **"stage and commit"** を、Canvas のボタンにしてみます。

なお、ブログに Git パネルの Canvas が載っているわけではありません。ブログの「ツールを作らせれば、以降の操作はタダ」という考え方を、**この操作に当てはめたらどうなるか**を試す、という位置づけです。小さな Git 操作は、普段は Source Control などの標準機能で済ませているので、これは「考え方の検証」です。

```text
/create-canvas Git 操作パネルの Canvas を作って。
- 変更ファイルの一覧と、ファイルごとの diff を表示する
- チェックを入れたファイルだけをステージできる
- コミットメッセージを入力して、コミットボタンで確定できる
- git の操作は、この画面のボタンだけで完結させる
- reset や force push のような破壊的な操作は入れない
```

最後の 2 行が大事です。Canvas は手元でコードを実行できる分、**破壊的な操作を最初から入れない**のが安全です。

![Git 操作パネルの Canvas（変更ファイルの一覧、diff、コミットメッセージ欄が並んでいる）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-04-git-panel.png)

作成には 33 ステップ・約 3 分 29 秒で、消費は **63 クレジット**（Claude Sonnet 5.5）でした。アクションはエージェントが読むだけの `get_status` と `get_diff` の 2 つで、`reset` / `checkout` / `clean` / `push` / `--amend` / `--force` は実装していない、と報告されています。

できたパネルでは、ファイルを選ぶと diff が出て、「選択をステージ」でステージできます。

![ファイルにチェックを入れて diff を確認し、「選択をステージ」とコミットメッセージ欄を使う画面（赤枠）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-04b-git-panel-stage.png)

試しに `extension.json` をステージして、メッセージを書いてコミットしてみました。

![パネルの下部に「コミットしました (5e6bc3c)。」と表示された画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-04c-git-panel-committed.png)

この間、**エージェントへの問い合わせは発生していません**。クレジットも 0 でした。

ちなみに、Workspace スコープで作ったので、Canvas 自身のファイル（`.github/extensions/git-ops-panel/` 配下の 7 個）が、パネルの「変更ファイル」に未ステージの新規ファイルとして並んでいます。個人用なら `~/.copilot/extensions/` に作るか、`.gitignore` に入れておくと、パネルがすっきりします。

ブログは「以降の操作はタダ」と書いていますが、作るのにもクレジットがかかります。そこで、「元が取れるか」を実際に測ってみました。やったのは次の 3 つです。

1. チャットで「変更を確認して、コミットしておいて」を、変更を作りながら 3 回頼む
2. `/create-canvas` で Git パネルを作る（上の 63 クレジット）
3. パネルで同じ操作をする

![チャットで「変更を確認して、コミットしておいて」を 3 回頼んだときの応答。右下の赤枠が消費クレジット（7.6 / 3.2 / 3.4）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-05-credits-chat-3runs.png)

| 方法 | 回数 | 消費 | 1 回あたり | モデル |
| --- | --- | --- | --- | --- |
| チャットで頼む | 3 回 | 7.6 + 3.2 + 3.4 = 14.2 クレジット | 約 4.7 クレジット | Claude Haiku 4.5 |
| Canvas を作る | 1 回だけ | 63 クレジット | - | Claude Sonnet 5.5 |
| Canvas のボタンで操作 | 何回でも | 0 クレジット | 0 | （AI は使わない） |

損益分岐は、63 ÷ 4.7 ≒ **約 13.3 回**、つまり**14 回目から元が取れる**計算です。ただし、これは**チャット側にとって有利な条件**で測った数字です。理由は、下の注意点に書きます。

:::note info
💡 ここでの数字は**自分の環境での測定値**です。次の点に注意してください。

- チャット側は **Haiku 4.5**、Canvas の作成は **Sonnet 5.5** と、モデルが違います。チャットも Sonnet 5.5 で頼んでいたら、1 回あたりは高くなって、損益分岐はもっと早くなるはずです（測っていません）
- **今回のチャットは、会話の文脈がほとんど溜まっていない状態**で頼んでいます。検証用の小さなリポジトリで、変更も「`a.txt` に 1 行足しただけ」でした。実際の開発では、そのセッションまでに会話やファイルの内容、ツールの実行結果などの**コンテキストがたくさん溜まっている**ことが多いはずです。チャットは、依頼のたびにその溜まった文脈を踏まえて処理されるので、同じ「コミットしておいて」でも、**普段のセッションでは 1 回あたりの消費はもっと高くなる**と思います（これも測っていません）。つまり、実際の損益分岐は 14 回よりも、早く来る可能性が高いです
- Canvas のほうが必ず安い、という保証が公式にあるわけではありません
:::

Canvas の作成は、Connect 4 が 60.2、Git パネルが 63、SQLite ビューアが 47.4 クレジットでした。**どれも「文脈が空に近い Haiku でのコミット 10〜13 回分」に相当する**ので、1 日に何度も繰り返す操作でないと、元は取りにくそうです。ただ、文脈が溜まったセッションで毎回頼んでいる人ほど、チャット側の 1 回あたりが重くなるので、Canvas に逃がしたときの差は、今回の数字より大きくなるはずです。ブログの「何度も使う操作ほど元が取れる」という主張は、数字で見ても納得でした。

### デモ 3: SQLite を、チャットに頼まず自分で触る

ブログには、SQLite のデータベースを触る Canvas も出てきます。エージェントにクエリを頼むのではなく、**自分で SQL を書いて結果を見る**ための画面です。ブログでは、補完（IntelliSense）も付けていました。

```text
/create-canvas SQLite ビューアの Canvas を作って。
- ./sample.db を開いて、テーブル一覧を左に表示する
- SQL を入力して実行し、結果を表で表示する
- 読み取り専用（SELECT だけ実行できる）にする
```

1 回の指示で、17 ステップ・約 2 分 26 秒で作成できて、消費は **47.4 クレジット**（Claude Sonnet 5.5）でした。外部パッケージなしで、Node.js 組み込みの `node:sqlite` を使っています。左にテーブル一覧、右上に SQL 入力、下に結果の表が出ます。

![SQLite ビューアの Canvas（テーブル一覧、SQL 入力欄、結果の表）。ファイルパスの一部はぼかしています](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/demo-06-sqlite-viewer.png)

「読み取り専用」にしておくと、うっかり `DELETE` を流す事故を防げます。生成時の確認では、DB を読み取り専用で開き、実行前に単一の `SELECT` / `WITH` 文だけを通すチェックもかけていて、`DELETE FROM articles` は拒否されたと報告されていました（僕自身は、この拒否の画面までは撮っていません）。ブログでも、この SQLite の Canvas は**一発で作れた**と書かれています。僕の環境でも、1 回の指示でそのまま動きました。

## ワークフロー全体を Canvas にする

ブログの後半では、さらに踏み込んだ例が出てきます。筆者の開発の流れです。

![リサーチから仕上げまでの 6 ステップを、エージェントが進める区間と人が承認する区間に分けて示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/img-03-workflow-gates.png)

筆者のプロセスは、リサーチ → プロトタイプ → 計画 → 実装 → 反復 → 仕上げ、の 6 ステップだそうです。ただ、毎回キーボードの前にいる必要はなくて、**エージェントが進められるところは任せて、レビューが必要なときだけ人が呼ばれる**ようにしたい。そのための Canvas を作って、動画で紹介しています（[YouTube](https://www.youtube.com/watch?v=wuNpyX20MmA)）。

なお、上の図のどこで人が承認するか（計画と仕上げ）は、僕のイメージで描いた例です。ブログでは、この Canvas を「GitHub Issue を状態の保存先にして、決まった手順で進める調整役がいて、人の承認ポイントを組み込んだもの」と説明しています。

ブログでも触れられていますが、これは**作り込みに丸一日かかった**そうです。ここは気軽にまねするというより、「チャットの外に出ると、ここまでできるんだな」と知っておく感じがちょうどいいと思いました。

## 実務で使えそうな場面

ブログの例は Connect 4 や SQLite など、軽いものが中心です。「仕事で使うとしたら、どんな場面？」という疑問も湧くので、まず公式が挙げている例を見て、そのあとで僕が「使えそう」と思った場面を足します。

### 公式が挙げている例

[How to build interactive experiences with canvases](https://github.blog/ai-and-ml/github-copilot/how-to-build-interactive-experiences-with-canvases/)（GitHub Blog、2026-07-21）には、プロンプトつきで 5 つの例が載っています。

| 例 | やること | 実務での使いどころ |
| --- | --- | --- |
| Issue triage helper | リポジトリの Issue をカード形式で 1 枚ずつ出して、右にスワイプで採用、左で却下 | 溜まった Issue / PR の仕分け |
| Interactive codebase diagram | コードの構造を、ホバー・ドラッグ・絞り込みできる図にする | 新しく入った人のオンボーディング、改修前の影響範囲の把握 |
| Sessions worktree view | 全セッションと git worktree を一覧にして、使用中か放置かを示し、ボタンで掃除する | エージェントを並行で動かしたあとの後片付け |
| Agent prompt coach | 過去のプロンプトを分析して、足りない文脈や誤字を指摘する | チームでのプロンプトの質の底上げ |
| Knowledge finder | Slack / Teams / メール / ドキュメントを横断して、あるファイルや話題に詳しい人を探す | 「これ、誰に聞けばいい？」の解消 |

[公式ドキュメント](https://docs.github.com/en/copilot/how-tos/github-copilot-app/working-with-canvas-extensions)にも、次のような用途が並んでいます。

- エージェントとカードを追加・移動できる**カンバンボード**
- リポジトリの課題を要約する **Issue トリアージボード**
- 1 日の予定、優先する Issue / PR、エージェントセッションの起動と監視を 1 画面にまとめる **Markdown Canvas**
- GitHub security 拡張の、**コードスキャンのアラートを見て修正する Canvas**

また、ブログ「[How canvases make agentic workflows visible, steerable, and cost-efficient](https://github.blog/ai-and-ml/github-copilot/how-canvases-make-agentic-workflows-visible-steerable-and-cost-efficient/)」では、Site Studio や Java Modernization Studio のような、**複数ステップの作業を画面に出して、人の承認ポイントを入れる**使い方が紹介されています。

### 僕が「これは使えそう」と思った場面

ここからは、今回の 3 つのデモと、公式の例を見て、**僕が実務で使えそうだと思った場面**です。まだ実際には試していないものが多いので、あくまでアイデアとして読んでください。

| 場面 | Canvas にするもの | 根拠にしたデモ・例 |
| --- | --- | --- |
| リリース前の確認 | チェック項目の一覧と、担当・完了の状態。エージェントは `get_status`、人はボタンで完了にする | デモ 2 のパネルの形（状態を見せて、ボタンで進める）。公式 Docs の例にも release checklist が出てくる |
| 本番に近い DB の調査 | 読み取り専用の SQL ビューア。`SELECT` だけを通す | デモ 3。うっかり更新する事故を、画面の設計で防げる |
| 毎週やる定型の確認 | 同じ画面を開いて、ボタンを押すだけで結果が出る | ブログの「繰り返す操作は、ツールにすればタダ」の考え方 |
| チームへの共有 | `.github/extensions/` に入れて、リポジトリごと配る | 保存先のスコープ（リポジトリ / ユーザー）の違い |
| 判断が必要な自動化 | 進捗と承認ゲートを 1 画面に出して、人は判断のところだけ見る | ブログ後半のワークフローの例 |

一例として、僕は前の記事（[VS Code に Canvas が来た](https://qiita.com/shahin99991/items/81e6a6737b2254bdc6ed)）で、記事のネタ・執筆中・レビュー・公開済みを並べた**カンバン Canvas**（`.github/extensions/qiita-article-board/`）を作って、このリポジトリに入れています。エージェントが記事のカードを足して、僕が手でレーンを動かせるので、「同じものを人とエージェントの両方が触る」というのが、一番実感しやすい使い方でした。

### 作る前に確認する 3 つの質問

作ると決める前に、僕は次の 3 つを自分に聞くようにしています。

1. **何度も繰り返す操作か？** 作成には 47〜63 クレジットかかったので、1〜2 回しかやらないなら、チャットのほうが安いです
2. **状態を見ながら操作したいか？** 一覧・進捗・差分のように、「見る」ことが大事な作業は向いています
3. **人とエージェントの両方が触るか？** 片方だけなら、普通のツールや CLI で足りることも多いです

3 つのうち 2 つ以上が「はい」なら、Canvas にする価値がありそうです。逆に、全部「いいえ」なら、チャットか既存のツールのままで十分だと思います。

## 向いている場面、向いていない場面

ブログの内容をもとに、僕が整理した表です（ブログ自体に、この表があるわけではありません）。

| 場面 | チャット | Canvas |
| --- | --- | --- |
| 何をするか決まっていない、探りながら進める | ◎ | △ |
| 同じ操作を何度も繰り返す | △ | ◎ |
| 状態（進捗、カード、DB）を見ながら操作したい | △ | ◎ |
| 一回きりの質問 | ◎ | ✕（作るのが割に合わない） |
| エージェントと人が同じものを触りたい | △ | ◎ |

ブログのタイトルは「チャットは間違った UI」ですが、本文では「少なくともたいていの場面では」と控えめに書かれています。**チャットで意図を伝えて、Canvas で見て触る**、という分担が現実的です。

## 気をつけたいこと

- **Canvas はコードです。** 手元で実行できるぶん、生成されたコードは一度読んでおきたいです。特に `.github/extensions/` に入れてチームで共有するなら、レビューを通してからがいいと思います
- **破壊的な操作は最初から入れない。** どうしても入れるなら、承認ステップを挟みます
- **作るコストは、思ったより大きい。** 今回の 3 つは、47〜63 クレジットでした。作る前に「何回使うか」を考えておくと、後悔しにくいです
- **Canvas 自身のファイルが、作業ツリーに出る。** Workspace スコープで作ると、Git の変更一覧に出てきます
- **最初の出来は version 1 と考える。** 使いながら、アクションを足したり減らしたりして育てます
- **VS Code と Copilot アプリで、提供状況が違うことがある。** 使えるハーネスや設定は、最新の Docs で確認してください

## まとめ

- ブログの主張は、「自分が何をするか分かっているなら、チャットより専用の UI のほうがいい」
- Canvas は、画面とサーバー側を持つ小さなアプリで、エージェントと人が同じ状態を触れる
- 毎回頼む操作は、**一度 Canvas にすると、以降の操作にエージェントの利用がいらなくなる**
- ただし、作るコストはあります。今回は 47〜63 クレジットで、Git パネルは**約 14 回使うと元が取れる**計算でした（文脈が溜まった普段のチャットなら、もっと早いはずです）
- なので、**繰り返す操作**から Canvas にするのがおすすめです。まずは Connect 4 か SQLite ビューアあたりの、小さなものから試すのが良さそうです

まずは、自分がチャットで頼みがちな操作を数えるところから始めてみてください。皆さんの「毎回頼んでいるやつ」は何でしたか？ よければ、コメントで教えてください！

## 参考

- [When chat is the wrong UI（GitHub Blog、2026-09-24）](https://github.blog/ai-and-ml/github-copilot/when-chat-is-the-wrong-ui/)
- [Working with canvas extensions in the GitHub Copilot app（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/github-copilot-app/working-with-canvas-extensions)
- [How canvases make agentic workflows visible, steerable, and cost-efficient（GitHub Blog）](https://github.blog/ai-and-ml/github-copilot/how-canvases-make-agentic-workflows-visible-steerable-and-cost-efficient/)
- [How to build interactive experiences with canvases（GitHub Blog）](https://github.blog/ai-and-ml/github-copilot/how-to-build-interactive-experiences-with-canvases/)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを2つ紹介させてください。どちらも参加無料です。

### 12/9(水) MS Tech Camp #26：GitHubを学ぼう

**学生・初学者向けの GitHub 勉強会**です（社会人の方も参加できます）。GitHub の基本と全体像、GH-900 とキャリアの話、学生目線の GH-900 ＆ GH-300 合格体験談、現場で活きる GitHub 活用術まで、約75分で一気に学べます。私も、オープニングと合格体験談で登壇します。

- 日時: 2026年12月9日(水) 21:00〜22:15
- 形式: オンライン（Microsoft Teams）、参加費無料
- 参加方法: カメラ OFF・ミュートでOK。質問は Teams のチャットで受け付けます
- 🔗 [MS Tech Camp #26 GitHubを学ぼう（connpass）](https://mspjp.connpass.com/event/412037/)

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot のモデル選びやコスパ、Metrics Viewer の進化、サポート業務での使い方など、10分 LT 2本と、25分のセッション2本をお届けします。初参加の方も、聞くだけの方も大歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

※ 内容やタイムテーブルは、変更になる場合があります。最新の情報は、各 connpass のページを確認してください。
