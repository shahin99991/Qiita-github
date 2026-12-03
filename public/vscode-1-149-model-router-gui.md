---
title: モデル選びを自動化！VS Code 1.149 の Model router を GUI で作って、判断の点数を見てみた
tags:
  - VSCode
  - GitHubCopilot
  - AIエージェント
  - LLM
  - GitHub
private: false
updated_at: '2026-12-03T21:04:47+09:00'
id: 4dfccad3a722dd03914c
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ三日目のロホマン シャヒンです！

この記事は、[VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops) の3日目です。

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
また、年内に X のフォロワー 1,500 人を目指しています！よければ [@code_shahin](https://x.com/code_shahin) のフォローもお願いします。
:::

2026年12月2日にリリースされた **VS Code 1.149** のリリースノートには、Model routers についてこう書かれています。

> Since we introduced model routers in 1.147, we've made them easier to find, create, and understand.
>
> （出典: [Visual Studio Code 1.149](https://code.visualstudio.com/updates/v1_149#_model-router-configuration-editor-experimental)）

1.147 で入った Model routers は、「どんな依頼にどのモデルを使うか」を **YAML に書く**機能でした。前回の記事（[VS Code 1.147 の Model routers：モデルを自分で選ばなくていい？](https://qiita.com/shahin0809/items/2edc0e50a787d391caca)）でも書いたんですが、正直、最初のハードルは YAML でした。置き場所を覚えて、ファイル名の規則を守って、`when` の書き方で悩んで……と、モデルを選ぶのを楽にしたいだけなのに、設定のほうが重い感じがあったんですよね。

1.149 では、そこがフォームで済むようになりました。しかも「なぜそのルートが選ばれたのか」を、チャットの横で見られます。

この記事では、検証用の小さな Todo API（[srohoman-bot/Model-Router-Demo](https://github.com/srohoman-bot/Model-Router-Demo)）を使って、実際にフォームでルーターを作って動かしました。公式のリリースノートとドキュメント、microsoft/vscode のテスト Issue、海外のルーティング研究のまとめもあわせて読んで、次の3点を整理しています。

- フォームで Model router を作る手順と、できあがる YAML の中身
- 作ったルーターを選ぶ方法と、判断理由（点数）の読み方
- フォームだけでは足りない場面と、今のところ気をつけたい点

対象読者は、前回の YAML 版が面倒で止まっていた人です。Model routers は Experimental（ドキュメント上は preview）なので、2026年12月3日時点の情報として読んでください。

## TL;DR（ここだけ読めばOK）

![Model router 設定エディタで「作る・選ぶ・確かめる」の3ステップを示した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/img-00-tldr-overview.png)

**何が変わった？**
VS Code 1.149 で、Model router を **フォームで作って**、**モデルピッカーの Routers タブから選んで**、**ルーティング行から判断理由（各 route の点数）を見られる**ようになりました。作ったルーターは、これまでと同じ `~/.agents/model-routers/` の YAML ファイルとして保存されます。

**実際に試して分かったこと**

| 試したこと | 結果 |
| --------- | ---- |
| フォームで3つの route を作る | ✅ Create すると、一覧とモデルピッカーの Routers タブにすぐ出た |
| フォームが書く YAML | ✅ Name は `display-name` に入り、ファイル名は**小文字**に。モデルは `claude-sonnet-5.5` のような**正確な ID** で保存された |
| 軽い質問（正規表現の意味） | ✅ quick に 0.88 → Haiku 4.5。決定は 1.2 秒 |
| 重い依頼（バグ調査と修正） | ✅ deep に 0.99 → Opus 5.5・High。決定は 0.9 秒、2つの不具合を見つけて修正まで |
| Route switching のトグル | ✅ オンにすると YAML に `switching: auto` が入った（切り替わりの挙動そのものは未検証） |
| `when` を消したルーターを Edit with AI で直す | ⚠️ 直った。ただ、Sonnet 5.5 で 44 秒・18.7 credits と、小さな修正にしては重め |
| Haiku に Effort を付ける | ⚠️ Haiku 4.5 は effort 非対応で、`effort` を書くと無視される警告が出る |

**対象**: デスクトップ版 VS Code の Copilot harness セッション。ドキュメントには「Insiders で使える」と書かれていますが、リリースノートは Stable の 1.149 に載せていて、Stable 1.149.0 で使っている報告も Issue にあります。設定が見えるかは、自分の環境で確かめてください。

## 前回の YAML 版を30秒でおさらい

1.147 のルーターは、YAML ファイルでした。こんな形です。

```yaml
version: 1
description: Opus to build, GPT-6 Luna for quick questions.
routes:
  - model: opus
    when: Building or changing code over many steps, such as a feature, a bug fix, or a refactor.
  - model: gpt-6-luna
    when: Quick answers and small chores, such as where something is or what a setting does.
```

「どんな依頼のときに（`when`）、どのモデルで（`model`）」の組を並べて、`~/.agents/model-routers/` に `<名前>.model-router.yaml` として置きます。依頼ごとに決定用のモデルが `when` を読んで、合う route を選ぶ仕組みです（詳しくは[前回の記事](https://qiita.com/shahin0809/items/2edc0e50a787d391caca)に書きました）。

仕組みは分かりやすいんですが、使う側からすると、こういう面倒がありました。

- フォルダの場所とファイル名の規則を覚える必要がある
- どのモデル ID が自分のアカウントで使えるのか、書く前に分からない
- 作った後に「今どんなルーターがあるのか」を一覧で見る場所がない
- なぜその route になったのか、外から見えない

1.149 は、この4つを順番に潰してくれた感じです。

## 1.149 で入ったもの

リリースノートの内容を、画面の場所別に整理するとこうなります。

![フォームの入力と YAML ファイルが、保存と Open File で行き来できることを示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/img-01-form-and-yaml.png)

| 場所 | できること |
| ---- | ---------- |
| モデルピッカーの **Routers** タブ | ルーターを選ぶ。**Details** で route の中身を見る。**New Router** でチャットを離れずに作り始める。ピッカーの検索では、ルーターも一緒にヒットする |
| **Chat: Manage Language Models** の **Model Routers** タブ | ルーターと route の一覧、検索、**Add Router** のフォーム、**Route switching** のオン・オフ、**Edit with AI** |
| 応答の上の**ルーティング行** | どの route とモデルが選ばれたかの表示。選ぶと判断の中身が横に開く |
| `chat.defaultModel` | `model-router:<ファイル名>` と書くと、新しいチャットを常にそのルーターで始める |

ここから、実際に作る順番で見ていきます。

## フォームでルーターを作る

### 0. 設定をオンにする

最初に、設定を有効にします。検証用のリポジトリには `.vscode/settings.json` に入れてありますが、ユーザーの `settings.json` に書いても同じです。

```json
{
  "chat.copilot.modelRouter.enabled": true
}
```

ドキュメントには、**Copilot** のチャット（Chat ビューか Agents ウィンドウ）を開いてから進める、と書かれています。Local harness など別の harness のセッションでは、ルーターは出てきません。

設定エディタで `chat.copilot.modelRouter.enabled` を検索すると、1件だけ出てきます。説明には「Copilot in Agent Host sessions offers each model router in `~/.agents/model-routers/` as a model.」とあって、ルーターが**モデルの1つとして**ピッカーに並ぶ、という意味です。`Preview` と `Advanced` のラベルが付いていて、`(Applies to all profiles)` なので、プロファイルを切り替えても有効のままです。

![設定エディタで chat.copilot.modelRouter.enabled を検索してチェックを入れた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-01-enable-setting.png)

### 1. Model Routers タブを開く

開き方は2通りあります。

1. コマンドパレット（`Ctrl+Shift+P`）から **Chat: Manage Language Models** を実行する
2. モデルピッカーの **Routers** タブで **Create a Router**（すでにあるなら **New Router**）を選ぶ

![コマンドパレットで Chat: Manage Language Models を選んだ画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-02-manage-language-models.png)

開いたモーダルの上に、**Language Models** と **Model Routers** の2つのタブが並びます。右側の **Model Routers** を選びます。

![Language Models の画面。上の Model Routers タブを赤枠で示している](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-02b-model-routers-tab.png)

ちなみに、**Language Models** タブの一覧にも、作ったルーター（画像の `Daily Driver` や `demo-router`）が、Copilot Fusion などと並んで出てきます。ルーターが、モデルの仲間として扱われているのが分かります。

**Model Routers** タブには、ルーターの一覧と、上に次の説明文が出ています。

> A model router sends each chat to the route that best matches your request. Vague or overlapping routes send chats to the wrong model, so run the /model-router skill on a new router to tighten its wording.

「あいまいな route や、重なった route は、違うモデルに送ってしまう。新しいルーターには `/model-router` スキルを走らせて、言葉を引き締めて」という意味です。UI のほうから、`when` の書き方が大事だと言ってきているのが面白いところです。

![Model Routers タブの一覧。過去に作ったルーターが並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-03-model-routers-list.png)

画像には、以前の検証で作ったルーターも並んでいます。各ルーターの行に **Route switching** のトグルと、**…**（More Actions）があります。

### 2. Add Router のフォームを埋める

右上の **Add Router** を押します。

![Model Routers タブの Add Router ボタンを赤枠で示した画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-04-add-router-button.png)

フォームの入力欄は、公式ドキュメントと画面によると次のとおりです。

| 場所 | 入力欄 | 意味・メモ |
| ---- | ------ | ---------- |
| ルーター | **Name** | ルーターの名前。ピッカーや一覧に出る名前になり、保存先は `<name>.model-router.yaml`。同じ名前があると、作成できない |
| ルーター | **Description** | ルーターの説明 |
| route | **Name** | route の名前（任意）。同じモデルを複数の route に使うときに要る |
| route | **Model** | 使うモデル。自分のアカウントで使えるものから選ぶ |
| route | **Effort** / **Context** | 思考の深さとコンテキストの大きさ（任意）。どちらも `Default` のままなら、ルーターが決める |
| route | **When to use it** | **どんな仕事のときにこの route を使うか**。ルーターの肝になる欄 |
| route | **Guidance** | その route のとき、メインのエージェントに伝えたい手順（任意） |

route は **Add Route** で足せて、**最大10個**です。フォームの **Routes** の見出しには、こう書かれています。

> A chat runs on the route that fits its first message. For each route, describe the work a request involves, not just its topic.

「チャットは、**最初のメッセージ**に合う route で動く。route には、話題ではなく、**依頼が求める仕事**を書いて」という説明です。`when` を「Python の話」のような話題で書かず、「複数ファイルにまたがる不具合の調査」のように**仕事の種類**で書くのがコツ、ということですね。

そして、Route 1 の見出しには **Used when no route clearly fits**（どの route も当てはまらないときに使う）と出ます。公式ドキュメントの注意とも合っています。

> Put your preferred fallback route first: when no route clearly fits a chat's first request, the router uses the first available route.
>
> （出典: [Automatic model selection and routing in VS Code](https://code.visualstudio.com/docs/agent-customization/automatic-model-selection#_create-and-select-a-router)）

**決められなかったときは、先頭の route が使われます**。先頭は「ふつうの作業なら、ここで困らないモデル」にしておくのが安全そうです。

今回は、Name を `daily-driver-DEMO` にして、3つの route を入れました。

| route 名 | モデル | Effort | When to use it |
| -------- | ------ | ------ | -------------- |
| everyday（先頭＝フォールバック） | Claude Sonnet 5.5 | Medium | Everyday coding tasks, such as adding a small feature or answering a question about the code. |
| quick | Claude Haiku 4.5 | Default | Small, well-defined edits and quick lookups, such as a rename, a typo, or where something is defined. |
| deep | Claude Opus 5.5 | High | Debugging a failure or changing behavior across several files, including finding the root cause first. |

`When to use it` は、公式ドキュメントの例に合わせて英語で書いています。

![3つの route を入力したフォーム。それぞれを赤枠で囲んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-05-form-routes.png)

quick の Effort を `Default` のままにしているのは、Haiku 4.5 に effort の設定がないからです。このデモ用に、`check_model_router`（`/model-router` スキルが使う検証ツール）で試したところ、Haiku の route に `effort: low` を書くと「Claude Haiku 4.5 has no reasoning effort setting, so effort `low` is ignored.」という警告が出ました。effort は、**対応しているモデルにだけ**指定します。使えるモデルと対応する effort の一覧は、`/model-router` に「ルーターを check して」と頼むと見られます。

:::note warn
1つ引っかかりやすい点があります。**同じモデルを複数の route に使うときは、route に Name を付ける必要があります**。テスト Issue（[#351174](https://github.com/microsoft/vscode/issues/351174)）では、Add Route で足した route が1つ目と同じモデルから始まり、Create が「`claude-sonnet-5.5` is already in route 1; each model belongs to one route, unless the routes have a `name`.」で失敗する、という報告がありました。修正済みとのコメントがありますが、迷ったら route に名前を付けておけば避けられます。
:::

フォームの一番下の **Create** を押せば完成です。

![フォームの下端。Create ボタンを赤枠で示している](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-05b-create-button.png)

### 3. 一覧とYAMLを確認する

Create すると、一覧に `daily-driver-DEMO` が出てきます。公式ドキュメントによると、新しいルーターや編集したルーターは、リロードなしで反映されます。route の先頭には **(default)** と付いていて、フォールバックの route が一目で分かります。

![Create 後の Model Routers 一覧。daily-driver-DEMO と3つの route が並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-06-router-created-list.png)

ここで、フォームが書いた YAML を開いてみました。保存先は `~/.agents/model-routers/`（Windows なら `%USERPROFILE%\.agents\model-routers\`）です。`Open File` か、コマンドパレットの **Chat: Open Model Routers Folder** から開けます。

```yaml
version: 1
display-name: daily-driver-DEMO
description: Sonnet for everyday work, Haiku for small edits, Opus for deep debugging.
routes:
  - name: everyday
    model: claude-sonnet-5.5
    effort: medium
    when: Everyday coding tasks, such as adding a small feature or answering a question about the code.
  - name: quick
    model: claude-haiku-4.5
    when: Small, well-defined edits and quick lookups, such as a rename, a typo, or where something is defined.
  - name: deep
    model: claude-opus-5.5
    effort: high
    when: Debugging a failure or changing behavior across several files, including finding the root cause first.
```

（実際のファイルの画像から、後で Route switching をオンにして増えた `switching: auto` の行を除いたものです。）

![フォームが書いた daily-driver-demo.model-router.yaml。赤枠は Route switching をオンにしたあとに増えた switching: auto の行](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-07-generated-yaml.png)

手で書いた YAML との違いが、3つありました。

1. **Name は `display-name` に入る**。ファイル名は `daily-driver-demo.model-router.yaml` と、**小文字**になっていた（入力は `daily-driver-DEMO`）
2. **`model` は、`sonnet` のようなファミリー名ではなく、`claude-sonnet-5.5` という正確な ID** で保存される
3. Effort を `Default` にした quick には、`effort` の行が入らない

2 つ目は、地味に大事だと思います。公式ドキュメントには、「ファミリー名は使える中で**最新の版**を指し、正確な ID は**特定の版**を指す」とあります。フォームで作ったルーターは版が固定されるので、新しいモデルが出たときに自動で乗り換えたいなら、YAML の `model` を `sonnet` のようなファミリー名に書き換える必要があります。

`*.model-router.yaml` を開くと、キーと値の補完が効いて、検証エラーは Problems パネルに出ます。

## 作ったルーターを選ぶ

### Routers タブから選ぶ

モデルピッカーを開いて **Routers** タブに移ると、作ったルーターが並びます。下には **New Router…** もあります。

![モデルピッカーの Routers タブ。daily-driver-DEMO を含む3つのルーターと New Router… が出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-08-picker-routers-tab.png)

検索欄にルーター名の一部（画像では `Daily`）を入れると、ルーターが `Routers` というラベル付きで絞り込まれます。

![ピッカーの検索欄に Daily と入れて、ルーターが絞り込まれた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-08b-picker-search.png)

ルーターの行にカーソルを合わせると、右に **Details** が出ます。

![ルーターの行に出る Details を赤枠で示した画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-09a-details-button.png)

開くと、route ごとのモデルと effort、**Route switching** の状態（今は Off）、**Edit Router** へのリンクが見えます。

![daily-driver-DEMO の Details。3つの route のモデルと effort、Route switching: Off が見える](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-09-router-details.png)

Details の右上には **Pin Model** のボタンもあります。よく使うルーターは、ピン留めしておけそうです。

### 毎回選ぶのが面倒なら chat.defaultModel

新しいチャットを常にルーターで始めたいなら、`chat.defaultModel` に `model-router:` と、ルーターの名前を書きます。

```json
{
  "chat.defaultModel": "model-router:daily-driver-demo"
}
```

公式ドキュメントでは、`model-router:` のあとは**ファイル名から `.model-router.yaml` を除いた部分**です。今回のファイル名は小文字の `daily-driver-demo.model-router.yaml` でしたが、私の `settings.json` には、Name のとおり `daily-driver-DEMO` と書いていました。

![settings.json に chat.defaultModel を model-router:daily-driver-DEMO と書いた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-14-default-model-setting.png)

大文字・小文字をどう扱うかは、確かめていません。迷ったら、ファイル名どおり（小文字）に書いておくのが無難です。Name は、後から設定に打ちやすい、小文字のハイフンつなぎにしておくとよさそうです。

## 「なぜそのモデル？」をルーティング行で見る

1.149 でいちばん面白いと思ったのが、ここです。ルーターを選んで依頼を送ると、応答の上に**ルーティング行**が出ます。選ばれた route・モデル・effort が書かれています。

![ルーティングの流れを、依頼・決定用モデルの点数・選ばれた route で示した概念図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/img-02-routing-decision.png)

（この図は概念図で、点数はイメージです。実際の画面は、このあとに載せます。）

リリースノートによると、ルーティング行を選ぶと、判断の中身がチャットの横に開きます。見られるのは次の4つです。

- 提示された route
- 決定用モデルが各 route につけた**点数**
- あなたのメッセージと一緒に送られた内容
- 判断にかかった時間

### 軽い質問は quick へ

最初に、軽い質問を送りました。`daily-driver-DEMO` を選んだ新しいチャットで、「この正規表現 `^\d{3}-\d{4}$` は何にマッチする？ 一文で。」です。

![軽い質問のチャット。ルーティング行は「daily-driver-DEMO picked its quick route on Claude Haiku 4.5」](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-10a-routing-line-quick.png)

ルーティング行には、`daily-driver-DEMO picked its quick route on Claude Haiku 4.5` と出ました。応答には処理時間の `4s` が表示されて、内容は「3桁の数字、ハイフン、4桁の数字の形式（例：123-4567）」。合っています。

ルーティング行を選ぶと、判断のパネルが横に開きます。

![quick を選んだ判断パネル。quick 0.88、everyday 0.11、deep 0.01](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-11a-decisions-quick.png)

### 重い依頼は deep へ

次に、検証用の Todo API に入れてある不具合を調べてもらう、重い依頼を新しいチャットで送りました。

> `GET /todos?done=false` が、完了済みの todo を返すことがあります。また、同じ todo を2回 complete すると挙動がおかしいです。ストアとサーバーを丁寧に調べて、原因を特定し、修正して、再発を防ぐテストも足してください。

![重い依頼のチャット。ルーティング行は「daily-driver-DEMO picked its deep route on Claude Opus 5.5 · High effort」](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-10b-routing-line-deep.png)

ルーティング行は `picked its deep route on Claude Opus 5.5 · High effort`。19 ステップ・1分56秒で、2つの不具合の原因（クエリ文字列の `"false"` が真偽値として扱われること、`completeTodo` が値を反転させること）を特定して、修正とテストの追加まで進みました。

判断のパネルは、こうです。

![deep を選んだ判断パネル。Sent with the message、Routes offered (3)、deep 0.99 などが並ぶ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-11b-decisions-deep.png)

### 2つの判断を並べると

| 依頼 | 選ばれた route | 点数（quick / everyday / deep） | 決定にかかった時間 | 結果 |
| ---- | -------------- | ------------------------------- | ------------------ | ---- |
| 正規表現の意味 | quick（Haiku 4.5） | 0.88 / 0.11 / 0.01 | 1.205 秒 | 処理時間 4s と表示 |
| 不具合の調査と修正 | deep（Opus 5.5・High） | 0.00 / 0.01 / 0.99 | 947 ms | 1分56秒、修正とテスト追加まで |

パネルには、次の内容が出ていました。

- **Sent with the message**: 依頼と一緒に決定用モデルへ送った内容。今回は `Facts` として「Attached: 1 document · Workspace: Model-Router-Demo (srohoman-bot/Model-Router-Demo)」と、**ワークスペース名とリポジトリ名**、添付ファイルの数が出ていた
- **Routes offered (3)** / **Instructions: model** / **Instructions: effort**: 折りたたまれた項目。提示された route と、決定用モデルへの指示
- **Picked deep** と、`gpt-6-luna-decisions answered in 947ms`: 決めたモデルと、かかった時間
- 点数の表と、今回のターンの印（**This turn**）
- **Effort**: 「2.0 on a scale from 0 (low) to 4 (max). Not used: the deep route sets High.」。effort も決定用モデルが点数をつけていて、route に `effort` が書いてあれば、そちらが優先される

2つとも、**迷いのない点数**でした。ただ、これは「軽い質問」と「重い調査」という、両極端の依頼を選んだからです。「小さな機能追加」のように、everyday か deep か迷う依頼で、点数がどうなるかは、まだ試していません。`when` を直す手がかりとして使えるのは、**そういう迷う依頼のときの点数**だと思います。

もう1つ、気づいた点があります。**ワークスペース名とリポジトリ名が、決定用モデルへの入力に含まれる**ことです。社外に出したくない名前のリポジトリで使うときは、判断パネルの「Sent with the message」で、何が送られているかを確認しておくと安心です。

## Route switching：途中でルートを変えるか

ルーターの既定の動きは、**最初のメッセージで route が決まって、そのチャットはずっと同じ**です。途中で作業の種類が変わっても、動きません。

![Route switching のオフとオンで、チャットの途中の route がどう変わるかを比べた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/img-03-route-switching.png)

途中で動かしたいときは、Model Routers タブでルーターの行にある **Route switching** をオンにします。

![Route switching のトグルをオンにした画面（赤枠）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-12-route-switching-toggle.png)

オンにしたあとの YAML を開くと、トップレベルに **`switching: auto`** の行が増えていました（さきほどの YAML の画像の、赤枠の行です）。YAML で書くのと同じ結果ですね。

公式ドキュメントの補足は、2つ押さえておくと迷いません。

- 「ok, continue」のような短い続きの返事は、今の route のまま
- 判断基準（`when`）を直したら、**新しいチャットで**試す

### 切り替わりにくい？ Issue から分かったこと

この記事の検証では、**トグルのオンと YAML への反映まで**を確かめて、実際に途中で切り替わるかは試していません。代わりに、テスト中の Issue を紹介します。「Route switching をオンにしても、簡単な route から難しい route に移らない」という報告が、複数出ていました（[#351175](https://github.com/microsoft/vscode/issues/351175)、[#351328](https://github.com/microsoft/vscode/issues/351328)）。

メンテナーの返信によると、今のルールはこうです（2026年11月30日時点のコメントで、調整中とのことです）。

- 決定用モデルには「新しい種類の作業が始まらない限り、今の route を保つ」ように伝えている
- 別の route に移るには、その route の点数が **0.6 以上**で、今の route を **0.25 以上**上回る必要がある
- 小さな質問でも、強いモデルの route に留まることがあるのは、一部は意図的。移るとプロンプトキャッシュが切れ、次のターンから小さいモデルで走ってしまうため

報告者の1人は、切り替わるまで「前より複雑な依頼」を5回ほど試したそうです。**途中で勝手に変わる動きを期待しすぎない**ほうがよさそうです。簡単な質問をしたいなら、新しいチャットを開くのが確実です。

## フォームの先：Edit with AI と YAML

フォームでは、ルーターの全部は編集できません。公式ドキュメントでは、次のものは YAML か **Edit with AI** で、とされています。

- `model: [opus, sonnet]` のような**モデルの優先リスト**（先に書いたものから順に試す）
- 依頼を見分けるための `examples`
- トップレベルの `guidance`（ルーティングの判断に影響する指示）
- トップレベルの `effort: off`

ルーターの行の **More Actions**（…）には、**Edit…**、**Open File**、**Edit with AI…** が並びます。

![More Actions のメニュー。Edit…、Open File、Edit with AI… が並ぶ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-13a-more-actions-menu.png)

| 操作 | 何をする？ |
| ---- | ---------- |
| **Edit…** | フォームで name・description・route を編集する |
| **Open File** | YAML を直接開く |
| **Edit with AI…** | `/model-router` スキルのチャットを、対象ファイル付きで始める |
| **Fix with AI** | 警告が出ているルーターを直す（公式ドキュメントによると、`when` が抜けている、モデルが使えない、YAML が壊れている場合に、メニューに出る） |

### Edit with AI を試す

**Edit with AI…** を選びます。

![More Actions のメニューで Edit with AI… を赤枠で示した画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-13-edit-with-ai.png)

チャットの入力欄に、`/model-router In daily-driver-demo.model-router.yaml,` が入った状態で始まります。この続きに「何をしてほしいか」を書く形です。

![チャットの入力欄に /model-router In daily-driver-demo.model-router.yaml, が入った画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-13b-model-router-skill-input.png)

今回は、わざと YAML の `deep` route から `when` の行を消して、保存しました。すると、エディタには赤い波線が出て、タブには問題の数（1）が付きました。

![deep の when を消した YAML。赤い波線が出て、タブに問題が1件と表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-15a-when-removed.png)

この状態で、入力欄の `/model-router In daily-driver-demo.model-router.yaml,` を、**続きを書かずに送りました**。

![Edit with AI の結果。deep に when と examples が足され、チャットには44秒で完了したとある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/demo-15b-edit-with-ai-result.png)

スキルは、ファイルを check して、`deep` route に `when` がなくてファイルが無効になっている点だけを直しました。次のとおりです。

- `when` を、「Figuring out why, such as debugging a failing test or crash, tracing a hard bug across files, …」というデバッグ・原因調査向けの文に差し替え
- `examples` に「why is this failing?」と「find the root cause and fix it」の2つを追加
- モデル、effort、route の順番、`switching: auto` は変更なし
- 「check は valid で、警告もない」と報告。そして「ファイルで何を変えたかったですか？」と、続きを聞いてきた

「依頼が途中で終わっている」のを理解したうえで、**確実に直せる誤りだけを直して、残りは聞き返す**動きでした。ちょっと賢いです。

### フォームで保存するときの注意

- フォームの保存と Route switching のトグルは、**そのファイルをエディタで開いたまま未保存の変更がある**、または**開いてからディスク上で変わった**場合は使えません
- テスト Issue（[#351168](https://github.com/microsoft/vscode/issues/351168)）では、フォームの **Save** で YAML のコメントが消える報告がありました。修正済みとのコメントはありますが、手元のビルドに入っているかは確かめていません。コメントを残したいルーターは、YAML 側で編集するのが無難です
- リモートウィンドウでは、ルーターのファイルはリモート側にあります。**Add Router** はフォームではなく `/model-router` スキルのチャットが始まり、フォームでの編集と Route switching のトグルは使えません

## 気をつけたい点

### コストの話

公式ドキュメントには、こう書かれています。

> Switching models resets the prompt cache and can increase AI credit usage. Guidance changes, higher effort, and larger context windows can also add cost.
>
> （出典: [Automatic model selection and routing in VS Code](https://code.visualstudio.com/docs/agent-customization/automatic-model-selection#_control-switching-and-route-guidance)）

節約のための機能というより、**使い分けを自動にする機能**と捉えたほうが近いです。

今回の検証で、目に見えた数字は2つあります。

- **判断そのもの**: `gpt-6-luna-decisions` が約1秒（1.205 秒と 947 ms）で答えていた。判断にかかる AI クレジットは、画面では確認できなかった
- **Edit with AI**: 上の `when` を直しただけなのに、チャットの下に「Claude Sonnet 5.5 · 18.7 credits · 44s」と表示された

後者は、`/model-router` スキルが通常のチャットとして動き、check のツールを呼びながら進むためだと思います。ルーターを直すたびに使うと、地味にクレジットが減りそうです。簡単な修正は、**Open File で直接 YAML を直す**ほうが軽いかもしれません。

### 出ている Issue（2026年12月3日時点）

| Issue | 内容 | 状態 |
| ----- | ---- | ---- |
| [#351185](https://github.com/microsoft/vscode/issues/351185) | カスタムルーターのチャットで、答えが2回出たように見える。メンテナーは、チャットの名前を付けるツールの後で再び答えた可能性を挙げ、ルーター固有ではなさそう、という見立て | Open |
| [#351177](https://github.com/microsoft/vscode/issues/351177) | ルーティング行を選ぶたびに、判断のチャットが新しいエディタ分割で開き、タイトルも全部同じ | Open |
| [#351194](https://github.com/microsoft/vscode/issues/351194) | ルーターのエディタから、一覧に戻る方法が分かりにくい | Open |
| [#351739](https://github.com/microsoft/vscode/issues/351739) | Agent Host の `create_session` に `model-router:...` を渡しても、ルーターが適用されず、黙って別のモデルで始まる（1.149.0 Stable、Windows） | Open |
| [#351253](https://github.com/microsoft/vscode/issues/351253) | Add Router で、AI に作らせる流れも用意すべきでは、という提案 | Open |

作る・選ぶ・見る、の基本の流れは、テスト Issue が閉じられているものが多く、土台は固まってきている印象です。一方で、**ルーターを API やセッション作成から使う**場面は、まだ対応が追いついていません。

## 海外の視点：そもそもルーティングは得なのか

最後に、ちょっと視点を変えます。「ルールを書けば、安いモデルと強いモデルを賢く使い分けられる」という発想は、LLM の世界では前からあって、研究も多いです。

web.stanford.edu の個人ブログ（[Routing LLM calls: predict the model, or verify the answer?](https://web.stanford.edu/~shuhuiq/blog/review-routing-cascades.html)、2026年10月）に、2023〜2026年の論文のまとめがありました。その中の、今回の話に関係する部分を引用元ごとに整理します。

- RouteLLM は、MT Bench で GPT-4 の品質 95% を保ったまま、コストを 3.66 倍下げたと報告している
- 一方で、独立した評価では懐疑的な結果が多い。RouterBench では、「どのルーティング手法も、ベースラインの Zero router を大きくは上回らなかった」とされる
- SWE-Router の研究は、**依頼文だけで決めるルーティングには限界がある**と指摘している。「似た Issue が、1か所の typo にも、複数モジュールのリファクタにもなり得る」から
- コードでは、事前に予測するより、**安いモデルに先に試させて、テストの結果などの客観的な証拠で強いモデルへ上げる**（cascade）ほうが成果が出ている、という研究が紹介されている

このブログの筆者は、cascade 型のゲートウェイ（Rung）を自分で作っている人なので、cascade 寄りの書き方になっている点は割り引いて読む必要があります。それでも、Model routers の特徴とは、はっきり重なります。

VS Code の Model routers は、まさに「**依頼文を読んで、事前に route を決める**」タイプです。上の整理に当てはめると、`when` に書いたとおりに動くかは、**依頼文にどれだけ手がかりがあるか**で決まります。今回の検証でも、「正規表現の意味」と「不具合の調査と修正」は、文面だけで難しさが分かる依頼だったので、点数は 0.88 と 0.99 とはっきりしていました。でも、「バグを直して」だけでは、1行の修正か、数ファイルにまたがる調査かは、文面から分かりません。

だからこそ、1.149 のルーティング行と点数の表示は大事だと感じました。予測が外れたときに、**なぜ外れたかを見て、`when` を直す**ところまで繋げられるからです。私なら、こう使います。

1. 最初は route を2〜3個に絞る（今回の例のように、先頭にフォールバックを置く）
2. 数日使いながら、ルーティング行を見て、意図と違う選ばれ方をした依頼をメモする
3. 外れた依頼を `examples` に足す（Edit with AI に頼む）
4. 難しい依頼を確実に強いモデルで走らせたいときは、ルーターに任せず、ピッカーで個別モデルを選ぶ

## まとめ

- VS Code 1.149 で、Model router を**フォームで作れる**ようになった。`Chat: Manage Language Models` → **Model Routers** → **Add Router**。保存先は、これまでと同じ `~/.agents/model-routers/` の YAML
- フォームは、Name を `display-name` に入れて、ファイル名は**小文字**にし、モデルは**正確な ID**（`claude-sonnet-5.5` など）で保存する。新しいモデルに追従させたいなら、YAML でファミリー名（`sonnet`）に書き換える
- 選ぶのは、モデルピッカーの **Routers** タブ。新しいチャットを常にルーターで始めるなら、`chat.defaultModel` に `model-router:<ファイル名>` を入れる
- 決められなかったときは**先頭の route** が使われるので、先頭は安心して任せられるモデルにしておく
- ルーティング行を選ぶと、**各 route の点数、送られた内容、判断にかかった時間**が見える。今回は、軽い質問が quick（0.88）、重い依頼が deep（0.99）で、判断は約1秒。送られる内容には**ワークスペース名とリポジトリ名**が含まれる
- Route switching は、既定ではオフ。オンにすると YAML に `switching: auto` が入る。ただ、切り替えには「0.6 以上、かつ 0.25 以上リード」という壁があるという報告があり、簡単には動かない。切り替えるとキャッシュが切れて、AI クレジットも増えうる
- フォームで足りない部分（優先リスト、`examples`、トップレベルの設定）は、**Edit with AI** か YAML で。ただし Edit with AI は通常のチャットなので、小さな修正でも 18.7 credits かかった。Experimental で Issue も Open のものが残っている

私は、「YAML を書く」から「フォームで作る」に変わっただけで、**試す回数が増えそう**だと感じました。ルーターは、一度書いて終わりではなくて、ルーティング行を見ながら育てるものなので、入口が軽くなったのは大きいです。

Experimental の機能なので、触ってみて違和感があったら、公式も [microsoft/vscode に Issue を出してほしい](https://github.com/microsoft/vscode/issues) と書いています。みなさんの `when` の書き方や、うまく振り分けられた例があれば、ぜひコメントで教えてください！

## 参考

- [srohoman-bot/Model-Router-Demo（検証用の Todo API とルーターの見本）](https://github.com/srohoman-bot/Model-Router-Demo)
- [Visual Studio Code 1.149（Model router configuration editor）](https://code.visualstudio.com/updates/v1_149#_model-router-configuration-editor-experimental)
- [Automatic model selection and routing in VS Code（Use model routers）](https://code.visualstudio.com/docs/agent-customization/automatic-model-selection#_use-model-routers)
- [AI language models in VS Code](https://code.visualstudio.com/docs/agent-customization/language-models)
- [VS Code 1.147 の Model routers：モデルを自分で選ばなくていい？ Auto・Fusion との違いと when の書き方（前回の記事）](https://qiita.com/shahin0809/items/2edc0e50a787d391caca)
- [microsoft/vscode#349730 Model routers（追跡 Issue）](https://github.com/microsoft/vscode/issues/349730)
- [microsoft/vscode#351044 Test: Model Routers editor](https://github.com/microsoft/vscode/issues/351044)
- [microsoft/vscode#351045 Test: Model router decisions in chat](https://github.com/microsoft/vscode/issues/351045)
- [microsoft/vscode#351175 Model router: a chat on the quick route stays there even for clearly hard requests](https://github.com/microsoft/vscode/issues/351175)
- [microsoft/vscode#351328 easy questions did not get routed to "quick"](https://github.com/microsoft/vscode/issues/351328)
- [microsoft/vscode#351174 Model Routers: a route added with Add Route starts on route 1's model, so Create fails](https://github.com/microsoft/vscode/issues/351174)
- [microsoft/vscode#351168 Model Routers: Save in the Edit form removes the comments from the router file](https://github.com/microsoft/vscode/issues/351168)
- [microsoft/vscode#351185 Model with custom router appears to have answered twice](https://github.com/microsoft/vscode/issues/351185)
- [microsoft/vscode#351177 Model router: each chat's routing decisions open in a new editor split](https://github.com/microsoft/vscode/issues/351177)
- [microsoft/vscode#351194 Model Router View: Unable to tell how to go back to the model router overview](https://github.com/microsoft/vscode/issues/351194)
- [microsoft/vscode#351739 [Agent Host] create_session silently ignores model-router IDs](https://github.com/microsoft/vscode/issues/351739)
- [microsoft/vscode#351253 Should model router editor offer an AI first router creation experience too?](https://github.com/microsoft/vscode/issues/351253)
- [Routing LLM calls: predict the model, or verify the answer?（Shuhui Qu）](https://web.stanford.edu/~shuhuiq/blog/review-routing-cascades.html)
- [RouteLLM（arXiv:2406.18665）](https://arxiv.org/abs/2406.18665)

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
