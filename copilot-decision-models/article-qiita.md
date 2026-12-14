---
title: >-
  チャット1ターンを使わない判定処理：Copilot の Decision models を `copilot -p --decision` と SDK
  で試した
tags:
  - GitHubCopilot
  - CopilotCLI
  - CopilotSDK
  - AIエージェント
  - LLM
private: false
updated_at: '2026-12-14T22:17:31+09:00'
id: 2f1bf910d091792cb255
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ１４日目のロホマン シャヒンです！
とうとう折り返しですね！完全に日常の一部になってきました笑
楽しいからやっていますが習慣化すごく良いですね！
この記事は、次の Advent Calendar 2026 の14日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

Issue が立つたびに「これ、緊急？ バグ？ 機能要望？」をエージェントに聞く仕組み、作ったことありませんか？ 私はあります。そして、毎回こうなります。プロンプトを書く、文章で返ってくる、パースする、たまに形式が崩れる、リトライする。**「はい」か「いいえ」が欲しいだけなのに、チャット1ターン分の手間がかかる**んですよね。

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

2026年12月12日、GitHub Changelog にこの悩みに答える機能が出ました。

> Agents and automation workflows often need fast classification or routing calls (e.g., checking whether an issue needs escalation, picking a tool or workflow, scoring an output) without spending a full chat turn. Decision models answer structured yes-no, multiple-choice, and scoring questions with probabilities for each answer in a single pass.
>
> （出典: [Decision models in GitHub Copilot（GitHub Changelog）](https://github.blog/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/)）

**Decision models** は、チャットの返事を書かずに、「yes/no」「多肢選択」「スコア」の質問へ**確率つきで**答えてくれるモデルです。この記事では、次の4つを整理します。

- CLI の `copilot -p --decision` を、Issue の標準入力で動かす
- SDK の `decisions.ask` で、1回の呼び出しに複数の質問を投げる
- 手元で踏んだ落とし穴（`confidence` の意味、言い回しや質問の数で確率が変わること、SDK のエラー）
- 海外の記事や、他社の Decisions API はどう見ているか

公式の Changelog、Copilot SDK の型定義、海外の解説記事を読んだうえで、手元（Linux）でも CLI と SDK の両方を動かして確かめました。

:::note warn
Decision models は **Public preview** です。SDK の型は `@experimental` と書かれていて、名前や挙動は今後変わる可能性があります。

この記事の数値（確率・レイテンシ）は、**私の環境で、サンプルの Issue 数件に対して測った結果**です。ベンチマークではありません。精度や速度の話は、必ず自分のデータで確かめてください。
:::

## TL;DR

![Decision models の流れを、入力・Decision model・出力の3ボックスと、CLI と SDK の2つの入り口で示した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/img-00-tldr-overview.png)

**何が出た？**
Copilot の **Decision models**（`gpt-6-luna-decisions` と `microsoft-decision-1-1`）が、全 Copilot プランで Public preview になりました。モデルピッカーには出ず、**SDK の `decisions.ask`** と **CLI の `copilot -p --decision`** からだけ使えます。

**手元で試して分かったこと**

| 試したこと | 結果 |
| ---------- | ---- |
| `copilot -p --decision boolean` に Issue を標準入力で渡す | ✅ `yes` / `no` が返る。`--output-format json` で確率も取れる |
| `--decision choice --choice ...` で分類 | ✅ 選択肢ごとの確率と `tied`、`confidence` が返る |
| SDK `decisions.ask` で 4問を1リクエスト | ✅ 約0.3〜0.6秒（最初の1回だけ約1.7〜3.1秒）、出力トークン 0。ただし SDK 1.0.34 は**フラグを立てないと `[]` / `notEnabled`** |
| 33問を1リクエストで投げる | ❌ `invalidRequest`（`maxQuestions` は 32） |
| `score` の `levels` に `label` だけ渡す | ❌ `Invalid decisions request`（`description` が必須） |
| 同じ質問の言い回しを変える | ⚠️ 確率が 0.02〜0.18 まで動いた（同じ言い回しなら毎回同じ値） |
| `microsoft-decision-1-1` に、1問だけ／他の質問と一緒に | ⚠️ 同じ質問なのに 0.048 と 0.201 になった |
| `confidence` を「正解する確率」として使う | ⚠️ 違う。確率 0.90 で `confidence` は 0.85 |

**対象**: GitHub Copilot 全プラン（Public preview）。検証は Copilot CLI **1.0.125**、`@github/copilot-sdk` **1.0.34**、2026年12月14日時点です。

## 何が出たのか

公式の Changelog に書かれている内容を、表にまとめます。

| 項目 | 内容 |
| ---- | ---- |
| 状態 | Public preview（全 Copilot プラン） |
| 使える場所 | **プログラムとヘッドレス専用**。モデルピッカーには**出ない** |
| 質問の種類 | yes/no（boolean）、多肢選択（choice）、スコア（score）。各回答に確率がつく |
| SDK | `decisions.ask` RPC で、共有コンテキストに対して**最大32問**を1リクエストで。`models.list` で使えるモデルを取得 |
| CLI | `copilot -p` の `--decision` オプション（boolean か multiple-choice）。標準入力がコンテキスト。出力は簡潔なテキストか JSONL |
| 名前が出ているモデル | `gpt-6-luna-decisions`、`microsoft-decision-1-1` |

![ふつうのチャット判定（文章で返る→パース→リトライ）と、Decision models（質問をまとめて渡す→確率が返る→しきい値で分岐）の比較図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/img-01-chat-vs-decision.png)

ちなみに、**このモデルは「理由」を書いてくれません**。Microsoft の Learn も、Decision モデルは「free-form の返答や理由の文章を生成しない」と書いています。「なぜ緊急と判断したのか」を読みたい場面は、これまでどおりチャットのモデルの出番です。

### Model router の裏側にいたモデルを、自分で呼べるようになった

[VS Code 1.147 の Model routers の記事](https://qiita.com/shahin0809/items/2edc0e50a787d391caca)で、route を選ぶ**決定用モデル**として `gpt-6-luna-decisions` が出てきました。今回の Changelog で、同じ系統のモデルを**自分のスクリプトから直接呼べる**ようになった、という接続です。

## 検証環境と準備

| 項目 | 内容 |
| ---- | ---- |
| OS | Ubuntu 24.04（Linux） |
| Copilot CLI | **1.0.125**（`npm i @github/copilot@1.0.125`） |
| Copilot SDK | `@github/copilot-sdk` **1.0.34**（Node.js 22） |
| 認証 | Copilot が使える GitHub アカウントでログイン済みの状態（私の検証では、`gh auth token` の値を `GH_TOKEN` に渡して動かした場合もある） |
| SDK を使うときの環境変数 | `COPILOT_CLI_ENABLED_FEATURE_FLAGS=DECISIONS_API`（後述。CLI は不要だった） |
| 追加ツール | `jq`（CLI の JSON を読むのに使う） |

:::note warn
最初に手元に入っていた CLI は **1.0.47** で、`copilot --help` に `--decision` が**ありませんでした**。1.0.125 に上げたら出てきました。「`--decision` が見つからない」ときは、まず CLI のバージョンを確認してください。どのバージョンから入ったかは、確認できていません。
:::

![Copilot CLI 1.0.125 の --help に、--decision（boolean / choice）と --choice の説明が出ているターミナルのスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-01-cli-version-and-flag.png)

使う Issue のサンプルは、次の3つです（[samples/ フォルダー](https://github.com/shahin99991/Qiita-github/tree/main/copilot-decision-models/samples)に、動かしたスクリプトごと置いてあります）。

```text:issue-urgent.txt
Title: Production login fails for all users after v2.4.1 deploy
Body: Since the 14:00 deploy, every login attempt returns HTTP 500. Checkout is also blocked for customers. We are losing orders right now. Rollback has not been attempted yet.
```

```text:issue-doc.txt
Title: Typo in README installation section
Body: "instal" should be "install" in the second paragraph. No functional impact.
```

```text:issue-ambig.txt
Title: Export to CSV sometimes drops the last row
Body: A few customers reported that the last line is missing from exported CSV files. I could only reproduce it once with a file over 10k rows. Not sure if it's the exporter or their spreadsheet app.
```

## ① CLI：`copilot -p --decision` を試す

### boolean：緊急対応は必要？

Issue を標準入力で渡して、質問を `-p` に書きます。

```bash
copilot -p "Does this issue need urgent escalation?" --decision boolean < issue-urgent.txt
```

```text
yes
```

3つの Issue で、同じ質問を投げてみました。

| Issue | 出力 |
| ----- | ---- |
| `issue-urgent.txt`（本番で全員ログイン不可） | `yes` |
| `issue-doc.txt`（README の typo） | `no` |
| `issue-ambig.txt`（CSV の最終行が欠ける） | `no` |

![3つの Issue に対して copilot -p --decision boolean を実行した結果（yes, no, no）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-02-cli-boolean.png)

画面には `yes` / `no` の一言しか出ません。スクリプトに組み込みやすい反面、「どれくらい確かなのか」は見えないですね。

### `--output-format json` で確率を見る

`--output-format json` を付けると、JSONL で確率まで出ます。

```bash
copilot -p "Does this issue need urgent escalation?" --decision boolean --output-format json < issue-ambig.txt
```

```json
{"type":"decision.result","model":"gpt-6-luna-decisions","answer":{"kind":"boolean","value":false,"probability":0.37}}
```

`probability` は「yes である確率」です。`issue-ambig.txt` は、`no` と出ていましたが、実際は **0.37**。思ったより「迷っている」ことが、JSON を見て初めて分かりました。

### choice：Issue の種類を分類する

多肢選択は、`--choice` を2個以上、10個まで並べます。

```bash
copilot -p "Classify this issue" \
  --decision choice --choice bug --choice feature --choice docs \
  --output-format json < issue-doc.txt
```

出力には、選択肢ごとの確率に加えて、`tied`（同率かどうか）と `confidence` も入っています。

```json
{"type":"decision.result","model":"gpt-6-luna-decisions","answer":{"kind":"choice","value":"docs","confidence":1,"tied":false,"probabilities":[{"value":"bug","probability":0},{"value":"feature","probability":0},{"value":"docs","probability":1}],"vendorConfidence":1}}
```

![choice の JSON 出力のスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-03-cli-json.png)

### `--model` で、もう1つのモデルを使う

`--model` に `microsoft-decision-1-1` を渡すと、もう1つの decision model で動きます。同じ質問、同じ Issue（`issue-ambig.txt`）で比べました。

| モデル | `probability`（yes である確率） |
| ------ | ------------------------------- |
| `gpt-6-luna-decisions`（既定） | 0.37 |
| `microsoft-decision-1-1` | 0.123 |

どちらも `no` 側ですが、数字はかなり違いますね。この差は、後半の「ハマりどころ」でもう一度出てきます。

![--model で microsoft-decision-1-1 を指定した JSON 出力](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-04-cli-model-compare.png)

### CLI でハマった・気づいた点

| 気づいたこと | 内容 |
| ------------ | ---- |
| `--decision score` は無い | `invalid value 'score'`。CLI は `boolean` と `choice` だけ。score は SDK |
| `--choice` は2〜10個 | 足りないと `--decision choice requires between 2 and 10 --choice values.` |
| `--model` に chat モデルは使えない | `--model gpt-6-luna` では `No usable decision model.` で終了コード 1 |
| **標準入力が空でも答える** | `</dev/null` で `-p "Is this urgent?"` を実行したら、エラーにならず `no` が返った |
| 1回の実行時間 | 2〜5秒（プロセスの起動を含む。3回測って 4.66 / 2.15 / 4.97 秒） |

特に **標準入力が空でもエラーにならない**のは、パイプのつなぎ間違いに気づけないので要注意です。スクリプトに入れるときは、コンテキストが空でないことを先に確認しておくのが安全だと思います。

また、`--help` には「Refusals exit with a nonzero status」とあります。モデルが質問に答えるのを拒否したときは、**終了コードが 0 以外**になる、という意味です。ただ、拒否を実際に起こすことはできなかったので、この挙動は確認できていません。

![標準入力なしの実行、--model に chat モデルを指定したとき、--decision score のエラーをまとめたスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-05-cli-edge-cases.png)

## ② SDK：`decisions.ask` で4問を1回で聞く

CLI は1回に1問ですが、SDK なら**1つのコンテキストに対して最大32問**を、1リクエストで聞けます。

### 準備と、使えるモデルの確認

```bash
npm i @github/copilot-sdk@1.0.34
export COPILOT_CLI_ENABLED_FEATURE_FLAGS=DECISIONS_API
```

:::note warn
**この `export` を忘れると、SDK では何も動きません。** 私の手元では、素の環境で `listModels()` を呼ぶと**空配列 `[]`** が返り、`decisions.ask` は `notEnabled`（"The decisions feature is disabled for this runtime."）で失敗しました。

原因は、SDK 1.0.34 に同梱されているランタイムで、decisions が**機能フラグの裏**にあるためだと見ています。環境変数 `COPILOT_CLI_ENABLED_FEATURE_FLAGS` に `DECISIONS_API` を入れたら動きました。一方、**CLI 1.0.125 の `--decision` は、このフラグなしで動きました**。

![フラグを設定せずに node list-models.mjs を実行すると、空配列 [] が返るターミナルのスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-12-sdk-not-enabled.png)

このフラグの名前は、公式のドキュメントでは確認できていません（手元の環境で見つけたものです）。SDK の新しい版が出れば、不要になる可能性があります。`[]` が返ったときは、アカウントの権限を疑う前に、まずこれを試してみてください。
:::

まず `decisions.listModels()` で、アカウントが使える decision model と、その上限を取ります。

```javascript:triage.mjs
import { CopilotClient } from "@github/copilot-sdk";

const client = new CopilotClient();
await client.start();

const models = await client.decisions.listModels();
console.log(models.map((m) => `${m.id} maxQuestions=${m.limits.maxQuestions}`));
```

```text
[
  'gpt-6-luna-decisions maxQuestions=32',
  'microsoft-decision-1-1 maxQuestions=32'
]
```

返ってくる `limits` には、`maxQuestions` のほかに、選択肢の数（2〜10）、スコアのレベル数（2〜10）、リクエストの大きさ（`maxRequestBytes`＝262144）、JSON の深さ（`maxJsonDepth`＝32）などが入っていました。`supportsRefusals` は、`gpt-6-luna-decisions` が `true`、`microsoft-decision-1-1` が `false` でした。

モデル ID は決め打ちせず、**実行時に `listModels()` で取る**のがよさそうです。

![listModels() の出力。2つのモデルと limits のスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-06-sdk-models-list.png)

### 4問を1リクエストで聞く

boolean を2つ、choice を1つ、score を1つ。同じ Issue に対する4問を、1回の `decisions.ask` で聞きます。

```javascript:triage.mjs
const res = await client.decisions.ask({
  context: { kind: "text", text: issue },
  questions: [
    {
      kind: "boolean",
      name: "needsEscalation",
      instructions: "Does this issue need urgent escalation to the on-call engineer?",
    },
    {
      kind: "boolean",
      name: "touchesAuth",
      instructions: "Is this issue related to authentication or login?",
    },
    {
      kind: "choice",
      name: "category",
      instructions: "Which category fits this issue best?",
      options: [
        { value: "bug", description: "Something is broken" },
        { value: "feature", description: "A request for new functionality" },
        { value: "docs", description: "Documentation fix" },
      ],
    },
    {
      kind: "score",
      name: "severity",
      instructions: "How severe is the impact on users?",
      levels: [
        { label: "low", description: "Minor or cosmetic, no user impact" },
        { label: "medium", description: "Some users affected, workaround exists" },
        { label: "high", description: "Many users blocked, no workaround" },
      ],
    },
  ],
});

console.log(`model=${res.model} latency=${res.latencyMs}ms outputTokens=${res.usage?.outputTokens}`);
```

`issue-urgent.txt` で動かした結果が、これです。

```text
model=gpt-6-luna-decisions latency=557ms outputTokens=0
needsEscalation: p(yes)=1
touchesAuth: p(yes)=1
category: bug tied=false [bug:1 feature:0 docs:0]
severity: high tied=false [low:0 medium:0.01 high:0.99]
```

![triage.mjs を issue-urgent.txt で実行した結果のスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-07-sdk-ask-output.png)

`latencyMs` は約550ミリ秒、`usage.outputTokens` は **0** でした。「文章を生成しない」というのは、こういうことなんですね。

![質問の種類は3つ。boolean は yes の確率、choice は選択肢ごとの確率、score はレベルごとの確率が返ることを示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/img-02-question-kinds.png)

| 種類 | 渡すもの | 返ってくるもの |
| ---- | -------- | -------------- |
| `boolean` | `instructions`（任意で `whenTrue` / `whenFalse`） | yes の確率（0〜1） |
| `choice` | `instructions` と `options`（`value` と `description`） | 最有力の `value`、`tied`、`confidence`、選択肢ごとの確率 |
| `score` | `instructions` と `levels`（低い順に `label` と `description`） | `score`（期待値）、`level`（最有力）、`confidence`、レベルごとの確率 |

コンテキストは、テキスト（`kind: "text"`）のほかに、**JSON のオブジェクト**（`kind: "json"`）も渡せます。JSON で試したところ、`{ title, labels, comments, reactions }` を渡して「人気がある Issue か？」を聞くと、`0.57` が返りました。ただし、配列でもオブジェクトでもない値（文字列や数値）は `invalidRequest` で弾かれる、と型定義に書かれています。

### SDK でハマった点

**① `score` の `levels` は `description` が必須**

最初、`levels: [{ label: "low" }, { label: "medium" }, { label: "high" }]` と書いたら、こうなりました。

```text
ResponseError: Invalid decisions request.
  code: -32602,
  data: { kind: 'invalidRequest', violations: [ { path: '', rule: 'schema' } ] }
```

`violations` の `path` が空で、どこが悪いのか分かりません。型定義を見て、`DecisionLevel` に `description` が必須だと気づきました（`choice` の `options` も、型定義では `description` が必須です）。**スキーマ違反は、場所が出ないエラーになる**ので、型定義を見るのが近道です。

![levels に label だけ渡したときの Invalid decisions request エラーのスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-08-sdk-invalid-level.png)

**② 33問は `invalidRequest`**

32問を超えると、今度は場所つきで怒られます。

```text
33問 -> invalidRequest [{"path":"questions","rule":"maxQuestions","actual":33,"limit":32}]
```

こちらは `rule` と `actual`、`limit` が出るので分かりやすいです。

**③ `timeoutMs` の下限（250ms）では、タイムアウトした**

`timeoutMs` の既定は 5000、許される範囲は 250〜30000 です。手元の呼び出しは 350〜600ms ほど（最初の1回を除く）だったので、下限の 250 を指定したら `timeout` になりました。まずは既定のままで十分だと思います。

![33問で maxQuestions エラー、timeoutMs=250 で timeout になったスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-09-sdk-limits.png)

**④ `score` の回答に `tied` が付いてこなかった**

型定義では、score の回答にも `tied: boolean` があります。ただ、手元の 1.0.34 では、score の回答に `tied` フィールドが付いていませんでした（choice には付いていました）。サンプルでは `a.tied === true` と書いて、`undefined` でも落ちないようにしています。

## ハマりどころ：確率の読み方

ここからが、今回いちばん大事だと思った話です。

### `confidence` は「正解する確率」ではない

SDK の型定義には、`confidence` はこう定義されています。

```text
How peaked the distribution is: (p_max - 1/n) / (1 - 1/n). Not a probability of being correct.
```

分布がどれくらい尖っているかの指標で、**正解する確率ではありません**。手元の実測だと、`microsoft-decision-1-1` が 3択で `bug` に 0.899 をつけたとき、`confidence` は 0.849 でした。

![confidence の定義式と、3択で bug の確率が 0.90 のとき confidence が 0.85 になる例、しきい値は確率で決める、tied を先に確認する、refused を no 扱いしない、の3点をまとめた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/img-03-confidence.png)

選択肢の数 n によって、同じ `confidence` が表す確率が変わります。たとえば、`confidence` が 0.5 になる最有力の確率は、2択なら 0.75、4択なら 0.625、10択なら 0.55 です。**質問ごとに選択肢の数が違うと、`confidence` に1つのしきい値を決めても、基準が揃いません**。

しきい値は、`probabilities` の最大値（p_max）で決めるのが素直だと思います。

### 同じ入力・同じ質問なら、毎回同じ値

`issue-ambig.txt` に同じ質問を5回投げました。

| モデル | 5回の結果（秒は `latencyMs`） |
| ------ | ----------------------------- |
| `gpt-6-luna-decisions` | 0.24 を5回（1822 / 464 / 443 / 512 / 515ms） |
| `microsoft-decision-1-1` | 0.048 を5回（359 / 357 / 435 / 353 / 376ms） |

**同じ質問なら、毎回同じ確率**でした。ブレないのは、しきい値を決めるときに助かります。`gpt-6-luna-decisions` の最初の1回だけ、1.8〜3.1秒かかっていました（`limits.mjs` では 3146ms、`wording-batch.mjs` では 1822ms）。接続の準備と思われますが、原因までは確認していません。

ちなみに、`gpt-6-luna-decisions` の確率は小数第2位までに丸められていて（0.24, 0.98 など）、`microsoft-decision-1-1` は 0.8993676… のように細かく返ってきました。

### でも、言い回しを変えると確率は動く

同じ Issue（`issue-ambig.txt`）に、言い回しだけ変えた boolean を投げました（`microsoft-decision-1-1`、1問だけ）。

| 質問 | 確率 |
| ---- | ---- |
| Does this issue need urgent escalation? | 0.123 |
| Is this issue urgent? | 0.184 |
| Should an on-call engineer be paged for this issue right now? | 0.022 |

意味はほぼ同じなのに、**0.022〜0.184** まで動きました。「緊急か？」と「今すぐ呼び出すか？」では、後者のほうが基準が高いので、納得はできます。つまり、**質問の文言は、しきい値と一緒に調整する対象**です。文言を直したら、しきい値も見直す必要があります。

### `microsoft-decision-1-1` は、他の質問と一緒だと値が変わった

これは、驚いた点です。同じ質問（`needsEscalation`）を、1問だけで投げた場合と、他の質問と一緒に投げた場合で比べました。

| モデル | `needsEscalation` だけ | + `category` | + `touchesAuth` + `category` |
| ------ | ---------------------- | ------------ | ---------------------------- |
| `gpt-6-luna-decisions` | 0.24 | 0.24 | 0.24 |
| `microsoft-decision-1-1` | **0.048** | **0.201** | **0.201** |

`gpt-6-luna-decisions` は変わりませんでしたが、`microsoft-decision-1-1` は**1問だけのときと、2問以上のときで値が変わりました**。質問を入れる順番を変えても、2問以上なら 0.201 でした。

原因は分かりません。1つの Issue だけでの観察なので、一般化はできません。ただ、「あとから質問を1つ足したら、既存の質問の確率が動いた」ということが起こりうる、という心づもりはしておいたほうがよさそうです。**質問の組み合わせを変えたら、しきい値を取り直す**のが安全です。

![言い回しを変えたとき、他の質問と一緒に聞いたときの確率の違いを表示したスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-10-wording-and-batch.png)

## 実践：Issue 振り分けに組み込む

最後に、CLI だけで動く振り分けスクリプトを作ってみました。考え方は、次の図のとおりです。

![Issue が作られたら decisions.ask で4問を1リクエストで聞き、error・refused・tied・確率がしきい値未満なら人のキューへ、それ以外は自動で処理する流れの図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/img-04-triage-flow.png)

ポイントは、**迷ったら自動化しない**ことです。エラー、`tied`、拒否（終了コードが0以外）のどれかなら、今までの運用（人のキュー）に落とします。

```bash:triage.sh
#!/usr/bin/env bash
# 使い方: ./triage.sh < issue.txt
set -uo pipefail

THRESHOLD=0.8
ISSUE="$(cat)"

# 失敗したら「人のキュー」に落とす（preview なので、壊れる前提で書く）
fallback() { echo "→ 人のキューへ（理由: $1）"; exit 0; }

urgent_json=$(copilot -p "Does this issue need urgent escalation to the on-call engineer?" \
  --decision boolean --output-format json <<<"$ISSUE") || fallback "boolean の判定に失敗"

category_json=$(copilot -p "Which category fits this issue best?" \
  --decision choice --choice bug --choice feature --choice docs --choice needs-info \
  --output-format json <<<"$ISSUE") || fallback "choice の判定に失敗"

p_urgent=$(jq -r 'select(.type=="decision.result") | .answer.probability' <<<"$urgent_json")
category=$(jq -r 'select(.type=="decision.result") | .answer.value' <<<"$category_json")
tied=$(jq -r 'select(.type=="decision.result") | .answer.tied' <<<"$category_json")

echo "urgent=$p_urgent category=$category tied=$tied"

[ "$tied" = "true" ] && fallback "choice が同率（tied）"

if awk "BEGIN { exit !($p_urgent >= $THRESHOLD) }"; then
  echo "→ on-call に通知（category=$category）"
else
  echo "→ 通常キューにラベル付け（category=$category）"
fi
```

3つの Issue で動かした結果です。

```text
== issue-urgent
urgent=1 category=bug tied=false
→ on-call に通知（category=bug）
== issue-doc
urgent=0 category=docs tied=false
→ 通常キューにラベル付け（category=docs）
== issue-ambig
urgent=0.24 category=bug tied=false
→ 通常キューにラベル付け（category=bug）
```

![triage.sh を3つの Issue に対して実行した結果のスクリーンショット](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/demo-11-triage-sh.png)

ここでは、`gh issue edit --add-label` などの「実際にラベルを付ける処理」は入れていません。まずは判定だけを標準出力に出して、**自分の Issue で、しきい値が合っているかを確認してから**つなぐのがおすすめです。

:::note info
実運用で使うなら、私は次の順で進めると思います。

1. 過去の Issue を20〜30件、自分で「緊急／通常」に分けた**正解データ**を用意する
2. そのデータに `decisions.ask` を流して、質問ごとのしきい値を決める
3. 質問の文言や数を変えたら、2をやり直す（前のセクションのとおり、確率が動くため）
4. 最初はラベル付けだけにして、**エスカレーションの通知は人が確認してから**にする
:::

## 海外・他社はどう見ているか

Decision models は、GitHub だけの話ではありません。調べると、**「判定専用モデル」が他社にも出揃っている**ことが分かりました。

| 提供元 | 名前 | 1リクエストの質問数 | 公式の主張・価格 |
| ------ | ---- | ------------------- | ---------------- |
| GitHub Copilot | `gpt-6-luna-decisions` / `microsoft-decision-1-1`（Public preview） | 32（`maxQuestions`） | 価格は未公開（下で触れます） |
| OpenAI | Decisions API（GA、`POST /v1/decisions`、`gpt-6-luna`） | 最大400 | Responses API より「約10倍速い」と記載 |
| Google | Gemini Decisions API（`gemini-decision-1`、2026年11月11日） | 最大1,000 | 150〜250ms（エンドツーエンド）、$0.10 / 100万入力トークン、出力トークンは課金なし |
| Microsoft | Microsoft-Decision-1.1（Foundry で GA） | — | 返答や理由の文章は生成せず、型のある数値を返す |

数値は、各社の公式ドキュメントとブログに書かれた主張で、**私が測ったものではありません**。

### 海外の記事・Issue から

- **dev.to の解説記事**（Paul Lovelace、12/13）は、Changelog が公開していないものを整理しています。レイテンシ、価格、レート制限、コンテキストの上限が書かれていないので、「パイプラインに入れる前に、自分の負荷で測れ」という結論です。また、確率は「しきい値の目安」であって、校正済みの確信度ではない、と注意しています。**確率を鵜呑みにせず、自分のデータでしきい値を決める**という点は、手元の結果とも合っていました
- **Metarix の記事**（12/13）は、型定義を読んで `confidence` の違いを指摘しています。Gemini の `confidence` は最有力の確率そのものですが、Copilot の `confidence` は前述の式で計算されるので、**他社の API のコードを持ってきて、しきい値をそのまま使うと、振り分けが逆になりうる**、という話です。また、32問の上限を超える40問のルールチェックだと、同じ diff を2回送ることになる、という指摘もありました。Metarix は 12/13 時点で、Copilot の料金ページに decision models の行が見当たらない、とも書いています（私は、使用量の見え方までは確認していません）
- **GitHub の gh-aw**（Agentic Workflows）では、12/3 にマージされた [PR #84006](https://github.com/github/gh-aw/pull/84006) で、ルーティングの判定役が `gpt-6-luna-decisions` から `microsoft-decision-1-1` に切り替わっています。PR には、リプレイでの成績が書かれています（明確な失敗 14件中11件 → 14件中14件、成功 17件中16件 → 17件中17件）。**1つのプロジェクトの、1つのタスクでの結果**なので、ベンチマークではありません
- **microsoft/conductor の [Issue #682](https://github.com/microsoft/conductor/issues/682)** では、ワークフローエンジンに `type: decision` のステップを足す提案が出ています。提案者の小さな検証（合成の18ケース、メッセージ分類と失敗の分類）では、全部正解で、中央値のレイテンシが 0.16〜0.3秒、出力トークンはなし、とのことです

## 向いていない場面

- **理由の説明がほしい判定**: このモデルは、答えは返しますが理由は書きません。レビューする人に読ませる説明が要るなら、チャットのモデルを使います
- **取り返しのつかない操作の自動実行**: 確率は「ランキングの目安」と考えるのが安全です。校正されている保証はないので、削除や公開のような操作は、人の確認を挟みます
- **32問を超えるルールチェックを、大きなコンテキストに対してやる場面**: 同じコンテキストを何度も送ることになります。質問をまとめるか、減らします
- **preview のまま、止まると困る本番に直接つなぐ場面**: 型は `@experimental` です。`decisions.ask` を自分の薄い関数でラップして、いつでも差し替えられるようにしておくと安心です

## まとめ

- Decision models は、**チャットの返事を書かずに、yes/no・多肢選択・スコアの質問へ、確率つきで答える**モデル。全 Copilot プランで Public preview。**モデルピッカーには出ない**
- 入り口は2つ。CLI の `copilot -p --decision`（boolean と choice、標準入力がコンテキスト）と、SDK の `decisions.ask`（最大32問を1リクエストで、score も使える）
- 手元では、CLI 1.0.125 / SDK 1.0.34 で動いた。**CLI 1.0.47 には `--decision` がなかった**。SDK は約0.3〜0.6秒、出力トークンは 0
- **SDK 1.0.34 は、`COPILOT_CLI_ENABLED_FEATURE_FLAGS=DECISIONS_API` を設定しないと、`listModels()` が `[]`、`decisions.ask` が `notEnabled`** になった（CLI の `--decision` は不要）
- `confidence` は「正解する確率」ではなく、**しきい値は `probabilities` の最大値で決める**。`tied` と `refused` は先に確認する
- 同じ入力・同じ質問なら確率は毎回同じ。ただし、**言い回しを変える**と 0.02〜0.18 まで動き、`microsoft-decision-1-1` は**質問の組み合わせでも動いた**。文言や質問を変えたら、しきい値も取り直す
- OpenAI（Decisions API）、Google（Gemini Decisions API）、Microsoft（Microsoft-Decision-1.1）にも同種の API があり、**「判定専用モデル」は1つのカテゴリ**になりつつある

私は今回の機能を、「新しいモデルが増えた」というより、**「エージェントの中の『分岐』を、チャットから切り離せるようになった」**更新だと感じました。Issue の振り分けのような「答えが数個しかない判断」に、毎回チャット1ターンを使うのは、考えてみるともったいないんですよね。

まずは、`copilot -p "..." --decision boolean < issue.txt` を、手元の Issue 1件で試してみるのがおすすめです。`--output-format json` を付けて、確率が思ったより迷っているか（私は 0.37 でちょっと驚きました）を見るだけでも、おもしろいですよ！

## 参考

**公式**

- [Decision models in GitHub Copilot（GitHub Changelog、2026-12-12）](https://github.blog/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/)
- [microsoft/copilot-sdk（GitHub）](https://github.com/microsoft/copilot-sdk)
- [Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry（Microsoft Learn）](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)

**GitHub**

- [github/gh-aw #84006 Prefer Microsoft System One for the adaptive routing judge on Copilot with fallback](https://github.com/github/gh-aw/pull/84006)
- [microsoft/conductor #682 Feature: type: decision step backed by Copilot decision models](https://github.com/microsoft/conductor/issues/682)

**他社の Decisions API**

- [Decisions（OpenAI API Docs）](https://developers.openai.com/api/docs/guides/decisions)
- [Gemini Decisions API: Fast, calibrated multimodal decisions（Google、2026-11-11）](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/)

**海外の記事・解説**

- [GitHub Copilot Decision Models: 32 Structured Answers in One Pass, No Chat Turn（DEV Community / Paul Lovelace）](https://dev.to/paullovelace/github-copilot-decision-models-32-structured-answers-in-one-pass-no-chat-turn-46fb)
- [GitHub Copilot Decision Models: Limits and Gotchas（Metarix）](https://metarix.io/copilot-decision-models)
- [GitHub Copilot Decision Models: Power-User Guide to decisions.ask and Limits（freeanswers.io）](https://www.freeanswers.io/copilot-decision-models/)

**関連記事（自分）**

- [VS Code 1.147 の Model routers：モデルを自分で選ばなくていい？ Auto・Fusion との違いと when の書き方](https://qiita.com/shahin0809/items/2edc0e50a787d391caca)
- [モデル選びを自動化！VS Code 1.149 の Model router を GUI で作って、判断の点数を見てみた](https://qiita.com/shahin0809/items/4dfccad3a722dd03914c)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、明日開催のオンラインイベントを1つ紹介させてください。

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot User Group Japan（Gh-CUG）の、ゆるめのオンライン回です。30分セッション2本と10分 LT をお届けします。聞くだけ参加、途中参加、顔出しなしも歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)
