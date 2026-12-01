---
title: VS Code 1.147 の Model routers：モデルを自分で選ばなくていい？ Auto・Fusion との違いと when の書き方
tags:
  - VSCode
  - GitHubCopilot
  - AIエージェント
  - LLM
  - GitHub
private: false
updated_at: '2026-12-02T01:14:28+09:00'
id: 2edc0e50a787d391caca
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ一日目！ロホマン シャヒンです！

この記事は、[VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops) の1日目です。VSCode/GitHubオタクのMicrosoft Student Ambassador/Github Copilot User Group Japan運営として、12/25 まで毎日1本、実際に触った結果つきで書いていきます！

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

2026年11月18日にリリースされた **VS Code 1.147** のリリースノートには、こんな一文があります。

> Have a task in mind but not ready to send it? This week, save requests as drafts or schedule them for later. When you're ready, let a model router match the task to your preferred model.
>
> （出典: [Visual Studio Code 1.147](https://code.visualstudio.com/updates/v1_147)）

最後の「let a model router match the task to your preferred model」が、この記事の主役の **Model routers**（Experimental）です。

モデルの選択って、地味に面倒じゃないですか。「この質問に Opus は大げさかな」「このバグ修正は軽いモデルだと手戻りしそう」と毎回ピッカーの前で悩んで、気づいたら一番強いモデルのまま全部やっていた、みたいなことが私は何度もありました。

「だったら、モデルを自分で選ばなくていい仕組みがあるのでは？」と思って調べると、VS Code と GitHub Copilot には、いまこの手の仕組みが3つ並んでいます。**Auto**、**Copilot Fusion**、そして今回の **Model routers** です。名前が似ていて、最初はかなり混乱しました。

この記事では、公式ドキュメント、microsoft/vscode の Issue と PR、海外の記事を読んで、次の3点を整理しました。

- Model routers で何が書けて、どう振り分けられるのか
- Auto・Fusion・ルーター・個別モデルの違いと、使い分けの考え方
- まだ荒削りな部分（実際に出ている報告つき）

対象読者は、Agents ウィンドウで Copilot を使っていて、モデルの切り替えが面倒になってきた人です。Model routers は Experimental なので、2026年12月1日時点の情報だと思って読んでください。

## TL;DR

![Model routers の流れを、依頼・決定用モデル・route の3段で示した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/img-00-tldr-overview.png)

**何が起きた？**
VS Code 1.147 で、「どの種類の作業にどのモデルを使うか」を YAML に書いておくと、決定用モデルが依頼ごとに合う route を選んでくれる **Model routers**（Experimental）が入りました。

**押さえておきたいポイント**

| 項目 | 内容 |
| ---- | ---- |
| 何をするもの | ✅ 自分が書いた `when`（どんな依頼か）と `model` の組で、依頼を振り分ける |
| 設定 | ✅ `chat.copilot.modelRouter.enabled`。YAML は `~/.agents/model-routers/` に置く |
| 作り方 | ✅ チャットで `/model-router` と書いて、自然言語から作らせることもできる |
| Auto・Fusion との違い | ✅ Auto と Fusion は **Copilot が**選ぶ。ルーターは**自分のルールで**選ぶ |
| 既定の動き | ⚠️ **最初のメッセージで route が決まり、そのチャットはずっと同じ**。途中で動かすには `switching: auto` |
| 迷ったとき | ⚠️ 判断がつかないときは**先頭に書いた route** が使われる |
| 保証 | ❌ 振り分けはモデルの判断。結果もコストも、公式が「保証しない」と書いている |
| コスト | ⚠️ モデルを切り替えるとプロンプトキャッシュが切れ、クレジットが増えることがある |

**対象**: Agents ウィンドウの Copilot harness セッション。リリースノートは 1.147（Stable）の機能として紹介していますが、公式ドキュメントのルーターの節には「Insiders で使える」と書かれています。決定用モデルの設定などは、Insiders（1.149）に入っている段階です。自分の環境で設定が見えるかを、先に確かめてください。

## モデル選びを「誰が決めるか」で分けると4つある

最初に、全体の地図を作っておきます。

![個別モデル・Auto・Copilot Fusion・Model routers を、モデルを決める人で比べた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/img-01-who-decides.png)

VS Code のドキュメント（[AI language models in VS Code](https://code.visualstudio.com/docs/agent-customization/language-models)）の整理を、表にするとこうなります。

| 仕組み | 決める人 | 動き | 向いている場面 |
| ------ | -------- | ---- | -------------- |
| 個別モデル | あなた | ピッカーで選んだモデルをそのまま使う。思考の深さ（effort）やコンテキストサイズも選べる | 特定の能力が要る作業 |
| **Auto** | Copilot | 依頼ごとに、タスクの複雑さとモデルの空き状況から**1つのモデル**を選ぶ | 普段使い。細かく選びたくないとき |
| **Copilot Fusion** | Copilot | 1つのモデルで済ませることも、複数のモデルを組み合わせる（下書き→批評→修正など）こともある。最終回答は1つ | しっかり検証したい、大きめの作業 |
| **Model routers** | あなたのルール | 自分で書いた `when` と `model` の組に従って振り分ける | 「この種類の作業はこのモデル」と、好みが決まっているとき |

ここで面白いのは、Fusion の公式説明です。GitHub Docs には、こう書かれています。

> Copilot Fusion is an intelligent runtime model router and orchestrator.
>
> （出典: [About GitHub Copilot Fusion](https://docs.github.com/en/copilot/concepts/models/copilot-fusion)）

つまり Fusion も「ルーター」なんですよね。ただし、ルールを決めるのは GitHub です。VS Code の Model routers は、**そのルールを自分で書ける版**と考えると、位置づけがすっきりします。VS Code のドキュメントにも、似たことが書いてあります。

> Unlike Auto or Fusion, which choose models for you, a model router uses your own model choices and routing criteria.
>
> （出典: [AI language models in VS Code](https://code.visualstudio.com/docs/agent-customization/language-models#_use-model-routers)）

Fusion の中身も、少しだけ書いておきます。Fusion は依頼ごとに、次の3パターンから実行方法を選びます（出典は上の GitHub Docs）。

| パターン | 動き |
| -------- | ---- |
| Single | 1つのモデルが解く |
| Cascade | 効率のいいモデルが下書きし、判定役が「採用するか、強いモデルに上げるか」を決める |
| Critique | 1つのモデルが下書きし、複数のモデルが並行して批評、その結果をもとに元のモデルが修正する |

効果が大きい分、Cascade や Critique は Single より時間もクレジットもかかります。「簡単な依頼にはレビューを挟まない」設計だと公式は説明していますが、とにかく **Fusion は GitHub が決めた流れ、ルーターは自分が決めた流れ**、というのが一番の違いです。

## Model routers でできること

### 1.147 で入った基本形

設定は `settings.json` に1行です。

```json
{
  "chat.copilot.modelRouter.enabled": true
}
```

ルーターは、`~/.agents/model-routers/` に置く YAML ファイルです。リリースノートの例が、これです。

```yaml
version: 1
description: Opus to build, GPT-6 Luna for quick questions.
routes:
  - model: opus
    when: Building or changing code over many steps, such as a feature, a bug fix, or a refactor.
  - model: gpt-6-luna
    when: Quick answers and small chores, such as where something is or what a setting does.
```

「どんな依頼のときに（`when`）、どのモデルで（`model`）」の組を並べるだけです。置いたルーターは、**Copilot harness のセッションのモデルピッカー**に出てきます。

つくり方は2通りあります。

1. YAML を自分で書く（Windows なら `%USERPROFILE%\.agents\model-routers\`、ファイル名は `daily-driver.model-router.yaml` のように小文字・数字・ハイフン）
2. チャットで `/model-router` を使い、自然言語で頼む

2つ目は、たとえばこう書きます（公式ドキュメントの例です）。

```text
/model-router Use a reasoning model for debugging and multi-file changes, and a faster model for small edits. Choose models available to my account.
```

スキルが YAML を作って、`check_model_router` というツールで検証までしてくれます。モデルピッカーの **Routers > Create a Router** からも、同じ依頼文が入力欄に入る形で始められます。

![Routers タブに Daily Driver が表示された画面。右の Details から中身を見られる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-02-model-picker-routers.png)

### route に書けること

ルーターの追跡 Issue（[microsoft/vscode#349730](https://github.com/microsoft/vscode/issues/349730)）と公式ドキュメントから、書ける項目を拾いました。

| 項目 | 内容 |
| ---- | ---- |
| `routes` | 2〜10個。迷ったときは**先頭の route** が使われる |
| `model` | モデル ID、モデルファミリー（`opus` なら使える最新の Opus）、または優先順に試すリスト（例: `[opus, haiku]`） |
| `when` | どんな依頼向けか。自然言語で書く。`examples` で補足もできる |
| `effort` | 思考の深さ。書かなければ、ルーターが依頼ごとに選ぶ。トップレベルに `effort: off` を書くとモデルの既定になる |
| `context-size: long` | そのモデルが持っていれば、大きいコンテキストウィンドウで動かす |
| `name` | route に名前をつける。同じモデルを effort 違いで2回使うときに便利 |
| `guidance` | その route のとき、メインのエージェントに渡す指示（手順、使ってほしい skills や custom agents） |
| `switching: auto` | 途中で route を移れるようにする（次の節で説明） |

公式ドキュメントの「Daily Driver」の例を、そのまま載せておきます。モデル名は自分のアカウントで使えるものに変えてください。

```yaml
version: 1
display-name: Daily Driver
description: Reasoning for multi-file work, faster responses for small edits.
routes:
  - name: build
    model: opus
    effort: high
    when: Debugging, implementing features, or changing behavior across files.
    guidance: Inspect the relevant code before editing. Run the relevant tests after changes.
  - name: quick
    model: haiku
    effort: low
    when: Small, well-defined edits, such as renaming a local variable or updating a comment.
```

`guidance` が個人的にはおもしろいと思いました。「重い仕事のときは、先にコードを読んでから編集して、テストも回して」と route ごとに書けるので、モデルの切り替えと**作業のやり方の切り替え**が一緒にできます。ただし公式は「guidance は手順や権限を強制するものではない」と書いています。お願い、くらいの強さです。

## 振り分けの仕組み：決定用モデルが「when」を読む

### 誰が route を選んでいる？

route を選ぶのは、**決定用モデル**（decision model）です。1.147 では `gpt-6-luna-decisions` が固定で、依頼文と各 route の `when` を読んで、「どの route が合うか」を判定します。選ばれた route のモデルで、そのままチャットが走ります。

この判定の中身が、Insiders だとのぞけるようになっています。microsoft/vscode の Issue に報告されていた例では、2つの route のスコアが `deep 0.62 / quick 0.38` のように出ていました（[#351175](https://github.com/microsoft/vscode/issues/351175)）。足すと1になる、確率に近い値です。

### 既定は「最初のメッセージで固定」

ここは勘違いしやすいところです。公式ドキュメントの説明はこうです。

> By default, the first message after you select a router determines its route for the rest of the chat.
>
> （出典: [AI language models in VS Code](https://code.visualstudio.com/docs/agent-customization/language-models#_use-model-routers)）

最初に「この正規表現の意味は？」と聞くと quick に決まって、その後に「同時実行に強い保存層を設計して」と頼んでも、そのチャットは quick のままです。仕事の重さが途中で変わる使い方だと、これは困ります。

そこで使うのが、トップレベルの `switching: auto` です。

![既定の動きと switching: auto の動きを、quick と deep の帯で比べた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/img-02-route-timing.png)

`switching: auto` にすると、2通目以降の依頼も判定の対象になって、**仕事の中身が大きく変わったとき**に別の route へ移ります。「続けて」のような短い返事は、いまの route のままです。

Insiders のテスト手順（[#351045](https://github.com/microsoft/vscode/issues/351045)）には、もう少し具体的な基準が書かれていました。

> When the chat stayed, the turn ends with the rule that kept it, such as "The chat stayed on quick: a route must score 0.6 or more to move it."
>
> （出典: [microsoft/vscode#351045](https://github.com/microsoft/vscode/issues/351045)）

別の route に移るには、その route のスコアが **0.6 以上**必要、というルールです。ふわっと動くのではなく、しきい値があるんですね。ただ、これは Insiders のテスト Issue に書かれた内容で、正式なドキュメントには載っていません。今後変わる可能性があります。

### 判断できなかったとき、使えないモデルのとき

公式ドキュメントには、失敗したときの動きも表になっています。

| 状況 | 動き |
| ---- | ---- |
| route のモデルが全部使えない | その route は**飛ばされる** |
| ルーターのファイルが不正、または使えるモデルが1つもない | チャットは**いまのモデルのまま**で、通知が出る |
| 最初の依頼で判定できない | **先頭の route** が使われ、通知が出る |
| 2通目以降の判定に失敗 | いまの route を保つ |

先頭の route が「保険」になるので、**一番安全に使えるモデルを先頭に書く**のがよさそうです。公式ドキュメントも「Put your preferred fallback first」と書いています。

## when の書き方で、結果は変わる

ルーターの出来は、ほぼ `when` の書き方で決まります。決定用モデルが読むのは、あなたが書いた文章だからです。

追跡 Issue の「今後の予定」には、こういう項目がありました。

> Authoring help: have the check tool point out a `when` that names a topic instead of the work
>
> （出典: [microsoft/vscode#349730](https://github.com/microsoft/vscode/issues/349730)）

「話題ではなく、仕事の種類を書いてほしい」ということです。チェックツールで指摘できるようにしたい、というくらい、つまずきやすい点なんだと思います。

![when に「話題」を書く悪い例と、「仕事の大きさ」を書く良い例を比べた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/img-03-when-writing.png)

たとえば、次の2つの route があるとします。

```yaml
# 迷いやすい書き方（話題で分けている）
routes:
  - model: opus
    when: データベースに関する依頼
  - model: haiku
    when: フロントエンドに関する依頼
```

「データベースを使うフロントエンドの修正」は、どちらにも当てはまってしまいます。これを仕事の大きさで書き直すとこうなります。

```yaml
# 決めやすい書き方（仕事の大きさで分けている）
routes:
  - model: haiku
    when: 変数のリネームやコメント修正など、1ファイルで終わる小さな編集や、設定・仕様の質問
    examples:
      - この設定って何を変えるものだっけ？
  - model: opus
    when: 複数ファイルにまたがる実装や、原因調査が要るバグ修正
```

先頭に haiku を置いたのは、判定に迷ったときの保険を軽いモデルにしたい場合の例です。重いモデルを保険にしたいなら、順番を逆にします。コストと手戻りのどちらを避けたいかで決めるところです。

それでも意図と違う route に振られるときは、公式ドキュメントの案内どおり `/model-router` に「`when` が重なっていないか見て、代表的な `examples` を足して」と頼むのが早そうです。編集した基準を試すときは、**新しいチャット**で試してください（既定では route が最初のメッセージで固定されるため）。

### Insiders で入った変更（playbooks など）

1.147 の後も、ルーターは microsoft/vscode の main でどんどん変わっています。12月1日時点で、私が確認できたものを挙げます。いずれも、Stable の 1.147 にあるとは限りません。

| 変更 | 内容 | 出典 |
| ---- | ---- | ---- |
| 決定用モデルを設定に | `chat.copilot.modelRouter.decisionModel`。既定は `gpt-6-luna-decisions`。PR の説明には、アカウントが使えれば `microsoft-decision-1-1` なども指定できる、とある | [PR #350784](https://github.com/microsoft/vscode/pull/350784) |
| 決定の中身を見る | ルーティングの表示がピルになり、選ぶと「決定用モデルに何を送って、何が返ったか」を読み取り専用チャットで見られる | [PR #350931](https://github.com/microsoft/vscode/pull/350931) |
| playbooks | `routes` の代わりに `playbooks` で、`feature` / `bugfix` / `quick` のように**仕事の種類に名前をつけて**書ける。1つのチャットでは最初に選んだ playbook で固定（`switching: auto` とは併用不可） | [PR #347525](https://github.com/microsoft/vscode/pull/347525) |
| 使えない route に警告 | モデルが使えず飛ばされた route を、モデルピッカー上で警告する | [PR #349732](https://github.com/microsoft/vscode/pull/349732) |
| YAML の補完と診断 | ルーターのファイルに、補完と問題の表示が付く | [PR #350794](https://github.com/microsoft/vscode/pull/350794) |

playbooks の例は、PR の説明からそのまま載せます。

```yaml
version: 1
description: Opus for feature work and bug fixes, Haiku for quick questions.
playbooks:
  feature:
    when: Building something new or changing behavior across files.
    main: claude-opus-5.5
    effort: high
  bugfix:
    when: Something is broken, such as a failing test or a crash.
    main: claude-opus-5.5
  quick:
    when: Questions, lookups and small one-file edits.
    main: claude-haiku-5.5
```

モデルではなく「仕事の種類」に名前をつけて考える人向けの書き方、と説明されていて、さきほどの「`when` は仕事で書く」という話と相性がよさそうです。

## 試してみる手順

ここからは、手元で動かすときの流れです。検証日は2026年12月1日、環境は Windows の Agents ウィンドウ（Copilot harness、This Computer）です。試したサンプルは [srohoman-bot/Router-Demo](https://github.com/srohoman-bot/Router-Demo) に置いてあります。ルーターの YAML と、軽い依頼・重い依頼の文面が入っています。

### 実際に試した結果

自分の環境で、`Daily Driver`（quick は Claude Haiku 4.5、deep は Claude Opus 5.5・High、`switching: auto`）を選んで、同じチャットで続けて2つの依頼を送りました。サンプルの Todo API（Node.js、わざとバグを2つ入れたもの）を開いた状態です。

| 依頼 | 選ばれた route | モデル | 所要時間 | 消費 |
| ---- | -------------- | ------ | -------- | ---- |
| README の API 表から、完了にするエンドポイントを聞く（一文で） | quick | Claude Haiku 4.5 | 22秒（2ステップ） | 4.3 credits |
| 「完了済みが返る」「2回 complete すると挙動がおかしい」を調べて、修正して、テストも足す | deep | Claude Opus 5.5・High | 約4分（30ステップ） | 57.8 credits |

2つ目の routing line には、`Daily Driver switched from Claude Haiku 4.5 to its deep route on Claude Opus 5.5 · High effort` と出ました。**quick から deep へ、1回で移りました。** Issue で報告されていた「軽い route に居座る」動きは、この2回では出ていません。ただし2回だけの結果なので、ルーターの判定が安定しているとまでは言えません。

消費の差（4.3 と 57.8）は、依頼の重さも、使ったモデルも、ステップ数も違うので、そのまま「ルーターで何倍安くなった」とは比べられません。分かるのは、**軽い質問は軽いモデルで数秒で終わり、重い依頼は重いモデルで時間とクレジットをかけた**、という振り分けの形です。

deep の route は、バグの原因を特定して、修正と新しいテストまで進めてくれました（元の4件のテストに、追加分を足して11件）。「原因」と「修正内容」を分けて報告してくれたので、レビューもしやすかったです。

ここから、各手順を順に見ていきます。

1. `settings.json` に `"chat.copilot.modelRouter.enabled": true` を足す。設定画面で検索すると、**Preview** と **Advanced** のラベルが付いた「Model Router: Enabled」が出ます（リリースノートは Experimental と書いていますが、設定画面の表示は Preview でした）。「Applies to all profiles」とあるので、プロファイルごとに設定する必要はありません

   ![設定画面で chat.copilot.modelRouter.enabled をオンにした様子](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-01-enable-model-router.png)

2. Agents ウィンドウでローカルのフォルダーを開き、**Copilot** のチャットを新しく始める
3. **先に `~/.agents/model-routers/` フォルダーを作っておく**（Windows なら `%USERPROFILE%\.agents\model-routers\`）。私の環境では、フォルダーがない状態で `/model-router` に作らせたところ、サンドボックスが書き込みを拒否して、YAML の案が表示されただけで終わりました。スキルが作ってくれるのはファイルで、フォルダーまでは作れない場合があります

   ```powershell
   New-Item -ItemType Directory -Force "$env:USERPROFILE\.agents\model-routers"
   ```

4. モデルピッカーの **Routers > Create a Router** を選ぶ。ルーターがまだ1つもないと、次のような画面になります

   ![ルーターがまだない Routers タブ。Create a Router ボタンが見える](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-09-routers-empty.png)

5. 入力欄に `/model-router` が入るので、続けて好みを書いて送る。名前、route 名、保存先、検証までを書いておくと、思いどおりに作られます

   ```text
   /model-router Create a router named demo-router. Use a reasoning model for debugging and multi-file changes, and a faster model for quick questions and small edits. Choose models available to my account. Add switching: auto. Name the routes quick and deep. Write it to ~/.agents/model-routers/ and run check_model_router on it.
   ```

   ![/model-router に、名前・route 名・保存先・検証までを書いて送る入力欄](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-10-model-router-prompt.png)

6. ファイル作成と tool 実行の承認を求められるので、内容を確認して許可する

   ![demo-router.model-router.yaml の作成を許可するダイアログ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-11-create-file-approval.png)

7. 作成後、スキルが `check_model_router` で検証して、結果を報告してくれる。私の環境では「警告なしで有効」と返り、`deep`（Claude Opus 5.5・High、フォールバックは Sonnet）と `quick`（Claude Haiku 4.5）の2 route になりました。完了まで 29 秒、11.2 credits でした

   ![/model-router が demo-router を作り、check_model_router で有効と確認した報告](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-12-router-created.png)

   ここで1つ気づいたことがあります。スキルは **`deep` を先頭に書き、その理由を「迷ったときは先頭の route が使われるので、判断がつかない依頼を安いモデルに流さないため」と説明**しました。順番を指定していなかったので、「`quick` を先にしたければ言って」とも書かれています。先頭が保険になる、というのは、公式ドキュメントの説明どおりの動きです
   
8. モデルピッカーの **Routers** からルーターを選ぶ。**Details** を開くと、route ごとのモデル・effort・コンテキストサイズ、`switching` の有無、ファイルへのリンクが見える

   ![ルーターの Details。route・モデル・effort・switching が見える画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-03-router-details.png)

9. 軽い質問と重い依頼を送る。`switching: auto` なら、同じチャットで続けて送っても route が動きます。回答の上に「〇〇 picked its quick route on …」のような **routing line** が出て、どの route が選ばれたか分かる。回答の末尾（フッター）には、実際に答えたモデルと、そのターンの消費が出る

   ![軽い質問で quick route が選ばれたときの routing line](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-04-routing-line-quick.png)

   ![同じチャットで重い依頼を送って、Haiku 4.5 から deep route（Opus 5.5・High）に切り替わった結果](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-05-routing-line-deep.png)

10. routing line のピルを選ぶと、決定用モデルに何が送られて、各 route のスコアがどうだったかを見られるはずです（microsoft/vscode の PR #350931 の説明による。Insiders の機能で、私の環境では未確認です）
11. 使ったクレジットを確かめる。回答のフッターに、そのターンの消費が出る（上の画像の `4.3 credits` と `57.8 credits`）。チャット入力欄のコンテキストウィンドウのコントロールを選ぶと、**Session Info** に **Session Cost**（セッション合計）が出る、と公式ガイドにあります

「同じ依頼を、ルーター・Fusion・単体モデルで流して比べる」ときは、あとで説明する Compare Models が使えます。

## まだ荒削りなところ（実際に出ている報告つき）

![ルーターを組む前に確認したい5つのこと。有効化・対象・route の数・モデル名・保証がないこと](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/img-05-checklist.png)

公式も「早い段階で、フィードバックが形を作る」と書いている機能です。microsoft/vscode の Issue を見ると、実際に気になる報告がいくつも出ていました。

**① 軽い route に居座る**

[microsoft/vscode#351175](https://github.com/microsoft/vscode/issues/351175) では、`switching: auto` のルーターで、最初に quick に振られたチャットが、**明らかに重い依頼（深い調査と設計）**を送っても quick のままだった、という報告が出ています。スコアは `deep 0.62 / quick 0.38` でした。逆に、deep のチャットが些細な質問でも deep のまま、という報告もあります。この Issue は、12月1日時点で Close されています。

この Issue には、別のテスターのコメントもありました。

> I had to try ~5 times with increasing complexity to get it to switch.
>
> （出典: [microsoft/vscode#351175](https://github.com/microsoft/vscode/issues/351175) のコメント）

route が切り替わるまで、依頼を重くしながら5回くらい試した、という内容です。これが自分の使い方でも起きるかは分かりません。手元で確かめる価値がある点です。

**② 回答が二重に見える**

[microsoft/vscode#351185](https://github.com/microsoft/vscode/issues/351185) は、カスタムのルーターを使ったモデルが、**2回答えたように見える**という報告です。まだ Open です。

**③ モデル名の書き間違い**

存在しないモデル名を書いた route が、以前は警告なしで黙って別の route に落ちていました（[#347052](https://github.com/microsoft/vscode/issues/347052)）。これは修正されて、いまは警告が出ます。ルーターを作るときは、`/model-router` に検証させるのが安全です。

**④ 決定用モデルは差し替えにくい**

1.147 では `gpt-6-luna-decisions` 固定でした。自分のインフラのモデルを決定用モデルに使いたい、という要望（[#349143](https://github.com/microsoft/vscode/issues/349143)）が Open のままです。さきほどの `decisionModel` の設定で変更はできますが、選べるのは**アカウントが使える決定用モデル**で、BYOK のエンドポイントを指定する話とは別です。

**⑤ コストは保証されない**

ここが一番気になるところです。公式ドキュメントは、こう書いています。

> Switching models resets the prompt cache and can increase AI credit usage. Guidance changes, higher effort, and larger context windows can also add cost.
>
> （出典: [AI language models in VS Code](https://code.visualstudio.com/docs/agent-customization/language-models#_use-model-routers)）

軽いモデルに振り分けて安くなる、とは限りません。切り替えのたびにキャッシュが切れるので、`switching: auto` で route が何度も動く使い方は、思ったより高くつくことがあります。概念ページにも「ルーティングと guidance はモデルの判断なので、特定の結果やコストを保証しない」と書かれています。

ルーターは「節約の仕組み」ではなく、**好みのモデルの使い分けを自動化する仕組み**だと思っておくほうが、期待とのずれが少ない気がします。

## 海外の情報・話題から見えること

公式の外でも、「モデルを自動で振り分ける」話はかなり盛り上がっています。

**Copilot Fusion のベンチマーク（GitHub 公式と第三者）**

GitHub の Changelog（[2026-11-17](https://github.blog/changelog/2026-11-17-github-copilot-fusion-updates-more-availability-benchmarks-and-models/)）によると、Terminal-Bench 4.1 で Copilot Fusion Max は **71.2%** で、Opus 5.5 と Fable 5.2 を5.4ポイント上回り、コストは Fable 5.2 より88%、Opus 5.5 より57%低い、という発表でした。

第三者の評価もあります。Artificial Analysis は10月28日の記事で、Coding Agent Index で Fusion が Claude Code の Opus 5.5（max）より約2ポイント低いスコアで、タスクあたりのコストは $5.59 対 $11.42 と報告しています（[出典](https://artificialanalysis.ai/articles/github-copilot-fusion-orchestrates-anthropic-and-openai-models-to-balance-performance-and-cost)）。

注意点が2つあります。まず、これは **Fusion**（GitHub が作った仕組み）の数字で、自分で書いた Model routers の性能ではありません。次に、Terminal-Bench の数字はベンダー（GitHub）の発表です。DEV Community の解説記事（[Copilot Fusion Beats Opus 5.5, Fable 5.2 on Terminal-Bench 4.1](https://dev.to/shamuddin/copilot-fusion-beats-opus-55-fable-52-on-terminal-bench-41-13dg)）は、信頼区間が差の端にかかるので「ほぼ確実だが、鉄板ではない」と注意しています。

**割引の期限が、情報源によって違う**

この DEV の記事は、Fusion の 30% 割引が 11月30日までと書いています。一方、GitHub Docs の Fusion のページには、「2026年12月31日まで、有料プランのユーザーは Fusion のモデル費用が30%割引」と書いてありました（2026-12-01 に確認）。期限が絡む話は、公式の最新ページを見るのがよさそうです。

**ルーターを自作するのは、そもそも難しい**

Hacker News の Ask HN（[How does one build an LLM router with a labelled set of 100 tasks?](https://news.ycombinator.com/item?id=50575992)、2026-11-20）が、ちょうどこの話でした。投稿者は、100個のタスクにルーブリックを付けて、「各タスクで、合格ラインを超える一番安いモデル」まで分かっているのに、ルーターが作れないと書いています。

> The main issue from a conceptual standpoint is that one cannot fully predict how hard a task is until you are into the task
>
> （出典: Ask HN の投稿より）

「タスクがどれだけ難しいかは、始めてみるまで分からない」という指摘です。コメントでは、「安いモデルが合格ラインを超えるか」という**二択の問題にして、自信がなければ強いモデルへ回す**という助言や、**依頼を出す前に手に入る特徴だけを使う**べきだという助言が出ていました。

これは Model routers の「最初のメッセージで route が決まる」という既定の動きに、そのままつながります。**最初の一言から作業の重さを見抜くのは、決定用モデルにも難しい**。だから `switching: auto` があり、先頭の route が保険になっていて、Insiders の Issue で「軽い route に居座る」報告が出る、という流れです。

**「自分のルーターを持ち込みたい」という要望**

microsoft/vscode の [#325844](https://github.com/microsoft/vscode/issues/325844)（2026-07-14、Open）は、OpenRouter の Fusion Router のような、**複数のモデルを裏でまとめるルーターのエンドポイント**を、VS Code から BYO で使いたいという要望です。「モデルを選ぶ」から「ルーターを選ぶ」へ、という流れは、VS Code の外でも進んでいます。

## Model comparison の改善（Preview）：選ぶ前に比べる

「どれを使うか」を決める材料としては、Model comparison（Preview）も 1.147 で扱いやすくなりました。同じ依頼を複数のモデルに流して、結果を並べて見られる機能です。

- **比較がチャットの下に残る**: エージェントに頼んだ比較が、そのチャットの下に表示される。応答に **Open Comparison** が出る
- **比較の設定をホバーで確認**: リポジトリ・隔離方式・ベースブランチ・各試行のモデルと effort・judge・synthesizer が、ホバーで見える

公式ドキュメント（[Compare model results](https://code.visualstudio.com/docs/agents/run/compare-models)）で、気になった点を3つ拾いました。なお、**この機能は、私はまだ実際に動かせていません**。以下は公式ドキュメントとリリースノートの内容です。

- **2〜10個のモデル**を並べられる。同じモデルを effort 違いで複数入れることもできる
- judge の**スコアカードは、時間とトークン量は出すが、クレジットや金額は測らない**。クレジットは、別途 [Check credit usage](https://code.visualstudio.com/docs/agents/guides/choose-a-model#_check-credit-usage) の方法で確認する
- リポジトリでの比較は、**worktree のセッションが Allow all（ツールの承認なし）で動く**。実行前に、承認とサンドボックスの設定を確認する

そして、もう1つ気づいたことがあります。**公式ドキュメント同士で、Fusion の扱いが食い違っています**（2026年12月1日に確認）。

| ページ | 記述 |
| ------ | ---- |
| [Compare model results](https://code.visualstudio.com/docs/agents/run/compare-models) | Fusion と、対応する effort のティアも選べる。**Auto は不可** |
| [Compare and choose models](https://code.visualstudio.com/docs/agents/guides/choose-a-model) | **Compare Models は Fusion も Auto も提供しない**。別々のセッションで比べる |

どちらが最新かは、私は確かめられていません。**Compare Models** を開いて Fusion が選べるか、手元で確認するのが確実です。選べなければ、ガイドの案内どおり、別セッションで同じ依頼を流して比べることになります。

## 結局どれを使う？

![Auto・Fusion・Model routers・個別モデルを選ぶための、はい・いいえのフローチャート](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/img-04-which-to-use.png)

公式ドキュメントと、ここまで読んだ内容から、私なりに整理した使い分けです。

| こんなとき | 選ぶもの | 理由 |
| ---------- | -------- | ---- |
| とりあえず任せたい | **Auto** か Fusion Standard | 公式ガイドも、迷ったら Fusion か Auto を勧めている |
| 大きめで、しっかり検証したい作業 | **Fusion High / Max** | 複数モデルでのレビューが入る。時間とクレジットは増える |
| 「この作業はこのモデル」と好みが決まっている | **Model routers** | 自分のモデル選びと基準を、そのまま書ける |
| 特定の能力（画像、大きなコンテキストなど）が要る | **個別モデル** | 選んだモデルが確実に動く |
| どれがいいか分からない | **Compare Models** | 時間・手戻り・クレジットまで含めて比べる |

公式のガイドには、こうも書かれていました。「すでに、繰り返す作業ごとに好きなモデルがあるなら、Fusion や Auto ではなくルーターを作る」。**自分の好みが決まっているか**が、ルーターを選ぶかどうかの分かれ目だと思います。

逆に、好みがまだないなら、いきなりルーターを組むより、Auto や Fusion を使いながら「どの依頼でどのモデルが選ばれたか」を観察して、そこからルールを作るほうが、`when` が書きやすくなる気がします。

## まとめ

- Model routers（Experimental、`chat.copilot.modelRouter.enabled`）は、**自分が書いた `when` と `model` の組**で依頼を振り分ける。Auto・Fusion は Copilot が決める、ルーターは**自分のルールで**決める、という違い
- 振り分けるのは決定用モデル（1.147 では `gpt-6-luna-decisions`）。既定では**最初のメッセージで route が決まり、そのチャットはずっと同じ**。途中で動かすなら `switching: auto`
- `when` は「話題」ではなく**仕事の種類や大きさ**で書く。迷ったときの保険として、**先頭の route** を何にするかも設計に入る
- コストと結果は保証されない。**モデルの切り替えでキャッシュが切れて、クレジットが増える**ことがある。節約の仕組みとしてではなく、使い分けの自動化として使う
- Insiders では、決定用モデルの設定、決定のスコアの確認、playbooks など、変化が速い。Experimental なので、Issue を見ながら試すのがよさそう
- 迷ったら、Model comparison で同じ依頼を並べて、**時間・手戻り・クレジット**まで見て決める

私は「ルーターで全部おまかせ」になるというより、「**Auto や Fusion で傾向を見て、自分の好みが固まったらルーターに書き出す**」という使い方が合っていると感じました。まずは route を2つだけのルーターから始めて、routing line を眺めるのが、一番分かりやすいと思います。

Experimental の機能なので、触ってみて違和感があったら、公式も [microsoft/vscode に Issue を出してほしい](https://github.com/microsoft/vscode/issues) と書いています。みなさんの `when` の書き方や、うまく振り分けられた例があれば、ぜひコメントで教えてください！

## 参考

- [srohoman-bot/Router-Demo（検証用の Todo API とルーターの YAML）](https://github.com/srohoman-bot/Router-Demo)
- [Visual Studio Code 1.147](https://code.visualstudio.com/updates/v1_147)
- [AI language models in VS Code（Use model routers）](https://code.visualstudio.com/docs/agent-customization/language-models#_use-model-routers)
- [Language models in VS Code（概念ページ）](https://code.visualstudio.com/docs/agents/concepts/language-models)
- [Compare and choose models for your coding tasks](https://code.visualstudio.com/docs/agents/guides/choose-a-model)
- [Compare model results](https://code.visualstudio.com/docs/agents/run/compare-models)
- [About GitHub Copilot Fusion（GitHub Docs）](https://docs.github.com/en/copilot/concepts/models/copilot-fusion)
- [About GitHub Copilot auto model selection（GitHub Docs）](https://docs.github.com/en/copilot/concepts/models/auto-model-selection)
- [Route and orchestrate models with GitHub Copilot Fusion（GitHub Changelog, 2026-10-28）](https://github.blog/changelog/2026-10-28-route-and-orchestrate-models-with-github-copilot-fusion/)
- [GitHub Copilot Fusion updates: more availability, benchmarks, and models（GitHub Changelog, 2026-11-17）](https://github.blog/changelog/2026-11-17-github-copilot-fusion-updates-more-availability-benchmarks-and-models/)
- [GitHub Copilot Fusion orchestrates Anthropic and OpenAI models（Artificial Analysis）](https://artificialanalysis.ai/articles/github-copilot-fusion-orchestrates-anthropic-and-openai-models-to-balance-performance-and-cost)
- [Copilot Fusion Beats Opus 5.5, Fable 5.2 on Terminal-Bench 4.1（DEV Community）](https://dev.to/shamuddin/copilot-fusion-beats-opus-55-fable-52-on-terminal-bench-41-13dg)
- [Ask HN: How does one build an LLM router with a labelled set of 100 tasks?](https://news.ycombinator.com/item?id=50575992)
- [microsoft/vscode#349730 Model routers（追跡 Issue）](https://github.com/microsoft/vscode/issues/349730)
- [microsoft/vscode#351045 Test: Model router decisions in chat](https://github.com/microsoft/vscode/issues/351045)
- [microsoft/vscode#351175 Model router: a chat on the quick route stays there even for clearly hard requests](https://github.com/microsoft/vscode/issues/351175)
- [microsoft/vscode#351185 Model with custom router appears to have answered twice](https://github.com/microsoft/vscode/issues/351185)
- [microsoft/vscode#349143 Model routers: allow a custom (BYOK) endpoint as the decision model](https://github.com/microsoft/vscode/issues/349143)
- [microsoft/vscode#325844 Feature request: Support bring-your-own-model (BYO) routers](https://github.com/microsoft/vscode/issues/325844)
- [microsoft/vscode#347052 Model router with an unknown model shows no warning and silently falls back](https://github.com/microsoft/vscode/issues/347052)
- [PR #347525 Model router: playbooks as named routes](https://github.com/microsoft/vscode/pull/347525)
- [PR #350784 Model router: make the decision model a setting](https://github.com/microsoft/vscode/pull/350784)
- [PR #350931 Show a model router's decisions from the chat it routes](https://github.com/microsoft/vscode/pull/350931)
