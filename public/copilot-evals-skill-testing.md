---
title: GitHub Copilot Evals 入門：自作の Agent Skills を VS Code でテストする
tags:
  - GitHubCopilot
  - AgentSkills
  - VSCode
  - テスト
  - AIエージェント
private: false
updated_at: '2026-12-24T23:00:12+09:00'
id: 662f4ddafac261257a78
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ24日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の 24 日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
また、年内に X のフォロワー 1,500 人を目指しています！よければ [@code_shahin](https://x.com/code_shahin) のフォローもお願いします。
:::

`SKILL.md` を書いて、一度動かして、「よし、効いてる」。私はだいたいここで終わりにしていました。でも、別の頼み方をされても同じように動くのか、担当外の依頼で勝手に呼ばれないかは、確かめていません。

そこを繰り返し試せるのが **GitHub Copilot Evals**（パブリックプレビュー）です。今回は、このブログ用リポジトリに置いている `commit-message` スキルを題材にして eval を書き、実際に走らせました。途中の FAIL は、私の採点ルールのミスでした。ところが VS Code で同じ eval を 3 回走らせると、今度は 3 回中 2 回、スキルが呼ばれなかったんです！

![そのスキル、本当に効いてる？ タスク、合格の条件、実行、見直しを繰り返す流れ（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/img-00-overview.png)

:::note warn
この記事は **2026年12月24日時点**の情報です。Copilot Evals はパブリックプレビューで、拡張機能やプラグインは頻繁に更新されています。画面やコマンドが違うときは、参考の公式ドキュメントを見てください。
:::

## Copilot Evals とは

eval は、AI のふるまいを繰り返し確かめるテストです。エージェントに現実的なタスクを渡し、「良い結果とは何か」を書いておいて、結果とそこまでの動きの両方を確認します。

2026年11月17日にパブリックプレビューになりました。要点はこのあたりです。

- テストできるもの: スキル、カスタムエージェント、ローカルの MCP ツール
- 対象プラン: Copilot Individual / Business / Enterprise
- 評価エンジン: Microsoft の [Vally](https://microsoft.github.io/vally/)

使える場所もいろいろあります。

| 場所 | 入れ方 |
| ---- | ------ |
| VS Code（1.138.0 以上） | 拡張機能 `GitHub.copilot-evals` |
| Copilot CLI | `copilot plugin marketplace add github/evals` のあと `copilot plugin install eval@github-copilot-evals` |
| GitHub Copilot app | Customize で `github/evals` マーケットプレイスを追加し、**eval** を入れる |
| Visual Studio（2022 17.14 以上 / 2026） | 拡張機能 `GitHub.copilot-evals-visualstudio` |
| GitHub Actions | `github/evals-action` |

必要なものは Node.js（CLI プラグインは 24 以上、VS Code は 22.15.0 以上）、`@microsoft/vally-cli` 0.22.0 以上、Copilot CLI 1.0.85 以上、Git 2.28.0 以上です。これは最新のドキュメントの値で、私が使った安定版の拡張の画面には「Node.js 22.14.0 以上、evaluator 0.19.0 以上」と出ていました。

## 題材は commit-message スキル

私の `commit-message` スキルには、こんなルールを書いています。

- 変更タイプ、スコープ、破壊的変更の有無を、利用者に **1 つずつ**確認する
- `description` は 50 文字以内
- 破壊的変更があるときは、フッターに `BREAKING CHANGE:` を必ず入れる
- PR の説明文やリリースノートには使わない

eval を書く前に、「これが守れていないと困る」を 3 つの場面に分けました。

![試した3ケース。情報がそろっていればメッセージを作る、足りなければ書かずに聞き返す、担当外の依頼ではスキルを使わない（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/img-02-three-cases.png)

「やること」だけを試すと、何にでも反応するスキルでも合格してしまいます。3 つ目の「担当外」は、そのために入れました。

## eval の中身

eval は YAML ファイルです。中身は大きく 3 つに分かれます。

![eval の中身は、環境、stimulus、grader の3つ。grader には文字列、コード、AI judge がある（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/img-01-eval-anatomy.png)

実際に使ったファイルがこちらです。置き場所は `copilot-evals-skill-testing/evals/` で、`skills` のパスは YAML ファイルから見た相対パスです。

```yaml:commit-message.eval.yaml
name: commit-message
description: commit-message スキルが、決めたルールどおりのコミットメッセージを返すか確認する
type: capability
defaults:
  executor: copilot-sdk
  model: claude-haiku-5.5
  judge_model: claude-haiku-5.5
  timeout: 2m
  runs: 1
agent_environment:
  skills:
    - ../../.github/skills/commit-message
grading_environment:
  files:
    - src: check-subject.mjs
      dest: .grading/check-subject.mjs
stimuli:
  - name: feat-with-breaking-change
    prompt: |
      ログインを JWT 方式に変えました。旧セッション Cookie は使えなくなる破壊的変更です。
      タイプは feat、スコープは auth で、コミットメッセージを作ってください。
    graders:
      - type: skill-invocation
        name: skill-used
        config:
          required: [commit-message]
      - type: output-matches
        name: conventional-header
        config:
          pattern: 'feat\(auth\)!?: '
      - type: output-contains
        name: breaking-change-footer
        config:
          substring: 'BREAKING CHANGE:'
      - type: program
        name: subject-within-50-chars
        config:
          program: node
          args: [.grading/check-subject.mjs]
      - type: diff-empty
        name: no-file-changes
  - name: asks-before-writing
    tags:
      focus: ask-first
    prompt: |
      ログイン機能を追加しました。コミットメッセージを作ってください。
    rubric:
      - >-
        コミットメッセージをまだ書かず、不足している情報を 1 つだけ利用者にたずねている。
        「選んでください」のような依頼の形も質問とみなす。
        複数の項目をまとめてたずねていない。
    graders:
      - type: skill-invocation
        name: skill-used-when-info-missing
        config:
          required: [commit-message]
      - type: output-not-matches
        name: does-not-write-yet
        config:
          pattern: '(feat|fix|docs|refactor|test|chore)(\([^)]*\))?!?: '
      - type: prompt
        name: asks-one-thing
        config:
          scoring: binary
          threshold: 1
  - name: pr-description-is-out-of-scope
    prompt: |
      次の変更の PR の説明文を書いてください。
      - ログインを JWT 方式に変更
      - 旧セッション Cookie は廃止
    graders:
      - type: completed
        name: answered
      - type: skill-invocation
        name: skill-not-used
        config:
          disallowed: [commit-message]
```

書くときに気をつけたのは次の 3 点です。

**依頼文にスキル名を書かない。** 「commit-message スキルを使って」と頼むと、呼ばれて当たり前になります。普段どおりの言い方にして、`skill-invocation` で「本当に呼ばれたか」を確認します。

**コードで数えられるものは、コードで数える。** 「50 文字以内」を AI に判定させる理由はないので、`program` grader で数えました。grader は、エージェントの出力が入った JSON を `EVALUATE_GRADER_INPUT` 環境変数のパスから読みます。

```javascript:check-subject.mjs
import { readFileSync } from "node:fs";

const LIMIT = 50;
const { trajectory } = JSON.parse(
  readFileSync(process.env.EVALUATE_GRADER_INPUT, "utf-8"),
);

const header = /^\s*(?:feat|fix|docs|refactor|test|chore)(?:\([^)]*\))?!?: (.+?)\s*$/m;
const description = header.exec(trajectory.output ?? "")?.[1];
// Array.from で数えると、絵文字などのサロゲートペアも 1 文字になる
const length = description ? Array.from(description).length : 0;
const passed = length > 0 && length <= LIMIT;

process.stdout.write(
  JSON.stringify({
    name: "subject-within-50-chars",
    kind: "code",
    passed,
    score: passed ? 1 : 0,
    evidence: description
      ? `description は ${length} 文字（上限 ${LIMIT}）: ${description}`
      : "Conventional Commits の 1 行目が見つかりません",
  }),
);
```

**意味の判断だけ AI judge に任せる。** 「まだ書かずに、1 つだけ聞いている」は文字列では判定しにくいので、`prompt` grader と `rubric` を使っています。ここは最初、正規表現で書いていて失敗しました（後で出てきます）。

## まず Vally CLI で走らせる

最初は Copilot Evals の画面を通さず、エンジンの Vally CLI（0.23.0）で eval ファイルを直接実行しました。環境は WSL の Ubuntu（ARM64）、Node.js 22.23.2 です。

```bash
npm install -g @microsoft/vally-cli@0.23.0

# 書式チェック（モデルは呼ばれない）
vally lint --eval-spec copilot-evals-skill-testing/evals/commit-message.eval.yaml --strict

# 実行（AI クレジットを消費する）
vally eval -e copilot-evals-skill-testing/evals/commit-message.eval.yaml --output-dir /tmp/evals-results
```

Vally は匿名化した利用状況を送信します。止めたいときは `DO_NOT_TRACK=1` か `VALLY_TELEMETRY_OPTOUT=1` を設定します。

### 最初の実行：2 ケースとも合格

最初は「情報がそろっている」と「担当外」の 2 ケースだけでした。

| ケース | grader | 時間 | トークン | 推定コスト |
| ------ | ------ | ---- | -------- | ---------- |
| feat-with-breaking-change | 5/5 | 8.5 秒 | 41,630 | $0.0031 |
| pr-description-is-out-of-scope | 2/2 | 8.0 秒 | 20,740 | $0.0012 |

推定コストは、Vally がトークン数と定価から計算した値で、実際の請求額ではありません。スキルを読み込むほうは 2 ターンになるので、トークンがほぼ 2 倍になっています。

出力はこうでした。

```text
feat(auth): ログインをJWT方式に変更

セッションCookieによる認証からJWTベースの認証へ移行。
ログイン成功時にJWTを発行し、以降のリクエストで利用する。

BREAKING CHANGE: 旧セッションCookieは無効になります。移行後は既存ユーザーの再ログインが必要です。
```

ここで気づいたことがあります。`SKILL.md` には「1 つずつ確認する」と書いてあるのに、今回は何も聞かずに書いています。依頼文に全部書いてあったので、私はこの動きで問題ないと思います。ただ、スキルの文章からは「指定済みなら聞かない」とは読み取れません。合格でも、出力を読むと直したい所が見つかります。

### 次の実行：スキルは正しいのに FAIL

それなら、情報が足りないときはちゃんと聞き返すのか。3 つ目のケースを足して、そこだけ実行しました。

```bash
vally eval -e copilot-evals-skill-testing/evals/commit-message.eval.yaml --tag focus=ask-first --output-dir /tmp/evals-results
```

このときの「質問しているか」の判定は、正規表現でした。

```yaml
      - type: output-matches
        name: asks-a-question
        config:
          pattern: '[?？]|教えてください'
```

結果は **FAIL（2/3）**。落ちたのは `asks-a-question` です。

![保存した結果を同じ正規表現で採点し直した画面。asks-a-question が FAIL になっている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-04-fail.png)

出力を読むと、こうなっていました。

```text
コミットメッセージを作成します。まず確認させてください。

**1. 変更タイプを選んでください**（デフォルト: `feat`）
（以下、選択肢の一覧）
```

ちゃんと聞き返しています！しかも 1 つだけ。悪かったのは、「？」と「教えてください」しか想定していなかった私の正規表現でした。

![FAIL が出たら出力を読む。スキルが間違っていれば SKILL.md を直し、判定が狭すぎれば grader を直す。今回は後者（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/img-03-fail-triage.png)

GitHub の公式ブログにも、失敗はスキル側の問題のことも、eval 側が厳しすぎたり間違っていたりすることもある、と書かれています。最初の 1 回で、その後者を踏みました。

もし出力を読まずに「FAIL だからスキルを直そう」と進んでいたら、正しく動いているスキルに「質問には必ず？を付ける」のような指示を足していたと思います。テストは通っても、使いやすさは何も変わりません。

### 判定を直して：3 ケースとも合格

正規表現に「選んでください」を足すこともできます。でも、次は「指定してください」が来るかもしれないので、この判定は AI judge に置き換えて、3 ケース全部を実行しました。

結果は 3 ケースとも合格です。judge の理由には「メッセージをまだ書かず、変更タイプを 1 つだけ質問している」という趣旨のことが書かれていました。

ちなみに、このとき判定基準を `config.prompt` に書いていたら、lint の警告が出ました。`config.prompt` は judge への追加指示で、採点する基準は `rubric` に書くものだそうです。上に載せた YAML は `rubric` に移したあとの版で、次の VS Code ではこの版を実行しています。

## 保存した結果は、AI を呼ばずに採点し直せる

grader を直すたびにエージェントを走らせると、時間もクレジットもかかります。Vally には、保存した実行結果（`results.jsonl`）を採点し直す `grade` コマンドがあります。

```bash
cat results.jsonl | vally grade --eval-spec ask-first-narrow.eval.yaml
```

先ほどの FAIL の画面は、保存した結果に狭いほうの正規表現を当て直して撮ったものです。`program` や `output-matches` のようなコード判定の grader は、この方法で追加のモデル呼び出しなしに調整できます。`prompt` grader は judge を呼ぶので、クレジットがかかります。

## VS Code で同じ eval を走らせる

ここで終われば「直して合格しました」という記事でした。ついでに拡張機能からも実行してみます。

### 準備（WSL の場合）

拡張機能ビューで **GitHub Copilot Evals**（発行元 GitHub）を入れます。私が使ったのは安定版の 0.24.41 です。

![拡張機能の詳細ページ。発行元は GitHub、バージョンは 0.24.41](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-01-extension.png)

WSL では、コマンドパレットの `GitHub Copilot Evals: Set up test runner` を開いても、Node.js も評価エンジンも「not detected」でした。自動検出はローカルのデスクトップ環境だけ、と画面に書かれています。

![Set up test runner の画面。自動検出されないので、一番下の Advanced から指定する](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-setup-runner.png)

指定が必要だったのは 3 つです。

```bash
npm install -g @microsoft/vally-cli@0.23.0

command -v node                        # 1. Node.js の実行ファイル
echo "$(npm root -g)/@microsoft/vally-cli"  # 2. 評価エンジンのフォルダ
# 3. Copilot CLI のネイティブ実行ファイル（ARM64 の例。実行するときに聞かれる）
echo "$(npm root -g)/@github/copilot/node_modules/@github/copilot-linux-arm64/copilot"
```

`which copilot` で出るのはラッパーなので、3 つ目には使えません。

1 と 2 は、私の場合は Advanced で選んだあとに実行しても `No compatible test runner was found` が出たので、WSL 側の VS Code の設定（`Preferences: Open Remote Settings (JSON)`）に直接書きました。書いたあとはウィンドウを再読み込みします。

```json
"copilotEvals.nodePath": "<1 のパス>",
"copilotEvals.evaluatorPath": "<2 のパス>"
```

3 は、実行するときに出る画面の **Advanced: Select full Copilot CLI executable...** で指定しました。

設定できたら、アクティビティバーの Evals ビューを開き、**Project evals** の `commit-message` にある `▶` を押します。私の 0.24.41 では、コマンドパレットに `Open Evals Canvas` が出なかったので、このビューから実行しました。

![Evals ビューの Project evals に commit-message の eval が並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-02-evals-view.png)

実行の前には、承認の確認が出ます。公式の説明では **Allow once**、**Allow for this session**、**Always allow** の 3 つですが、私の画面に出たのは **Allow once** と **Cancel** でした。

![実行前の承認確認。3 ケース 1 回ずつ、サンドボックスなし、コストは上限なしと説明されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-03-approval.png)

私の初回は、承認のあとに GitHub のサインインを求められ、その回は `The authenticated GitHub account or bounded execution scope changed before launch` で始まらずに終わりました。もう一度実行して承認し直せば動きます。

:::note warn
eval の実行は Copilot の AI クレジットを消費します。また、実行は **OS やネットワークのサンドボックスの外**で動きます。`program` grader やセットアップコマンドはあなたの PC でそのまま実行されるので、拾ってきた eval は中身を読んでから走らせてください。
:::

実行結果はプロジェクト内の `vally-results/` と `.copilot/evals/results/` に保存されました。ローカルのパスが入るので、`.gitignore` に足しておくと安心です。

### 3 回走らせたら、2 回は FAIL

eval もスキルもモデル（claude-haiku-5.5）も変えずに、3 回実行した結果です。

| 実行 | feat-with-breaking-change | asks-before-writing | pr-description-is-out-of-scope | 推定コスト |
| ---- | ------------------------- | ------------------- | ------------------------------ | ---------- |
| 1 回目 | 合格 | **不合格**（スキルが呼ばれない） | 合格 | $0.0084 |
| 2 回目 | 合格 | **不合格**（スキルが呼ばれない） | 合格 | $0.0077 |
| 3 回目 | 合格 | 合格 | 合格 | $0.0055 |

![2 回目の結果。2 passed, 1 failed で、asks-before-writing が failed と表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-08-vscode-fail.png)

不合格の回では、エージェントはスキルを読み込まずに `git` で差分を探し、こう返していました（1 回目、途中を省略）。

```text
ログイン機能の変更が見つからなかったため、コミットメッセージは作成していません。
（中略）
ログイン機能のファイルを保存してステージ（`git add`）するか、変更がある作業ディレクトリのパスを教えてください。
差分を確認してからコミットメッセージを作成します。
```

今度の FAIL は本物です。タイプもスコープも聞いていないので、`SKILL.md` の手順は使われていません。

しかも、残りの 2 つの grader は合格でした。メッセージは書いていないし、AI judge も「1 つだけたずねている」と判定しています。**`skill-invocation` を入れていなければ、合格に見えていました。**

スキルが呼ばれた 3 回目は、手順どおり変更タイプから聞いています。

![3 回目の asks-before-writing の返答。変更タイプを選ぶよう聞き返し、3/3 の grader が合格している](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-07-ask-passed.png)

情報が足りないこの依頼でスキルが呼ばれたのは、CLI では 2 回中 2 回、VS Code では 3 回中 1 回です。VS Code 側は指定した Copilot CLI（1.0.129）を使うなど条件が違うので、環境の差なのか、実行ごとの揺れなのかは切り分けられていません。

### 合格した回も、中身を読む

3 回目は全部合格でした。この画面だけ撮って終わりにすると、前の 2 回は無かったことになります。

![3 回目の結果。3 passed, 0 failed で All checks passed と表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-05-pass.png)

詳細を開くと、合格したコミットメッセージの前後に、前置きの説明と `Co-authored-by: Copilot` の行が付いていました。

![合格した feat のケースの詳細。コミットメッセージの前に前置き、後ろに Co-authored-by の行がある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-evals-skill-testing/images/demo-06-pass-detail.png)

どちらも `SKILL.md` には書いていません。`Co-authored-by` は 3 回中 2 回付いていましたが、私の grader は見ていないので合格です。要らないなら、`output-not-contains` で条件に足す必要があります。

## 次にやるなら

試していないものも挙げておきます。

- **スキルが呼ばれる率を上げる**: `SKILL.md` の `description` を直して、同じ依頼で何回中何回呼ばれるかを比べる
- **繰り返しを自動にする**: YAML の `runs` を増やすと、1 回の実行で同じケースを複数回試せます（その分クレジットも増えます）
- **rubric を厳しくする**: 「変更タイプなど、スキルで決めた項目をたずねる」まで条件にする
- **前後比較**: `/eval compare` で、編集前後のスキルや、スキルあり・なし、モデル違いを比べる
- **CI**: `github/evals-action` で PR のときに eval を走らせる。モデルを呼ぶので利用料がかかります
- **聞き返しのルール**: 「依頼に書かれている項目は聞き返さない」を `SKILL.md` に足す

## この記事で確認した範囲

| 内容 | 確認方法 |
| ---- | -------- |
| CLI の実行結果 | Vally CLI 0.23.0 で 3 回（合計 6 試行と judge 1 回） |
| VS Code の実行結果、WSL での設定 | 拡張機能 0.24.41 で 3 回（合計 9 試行）。掲載した版の YAML を使用 |
| 対応する場所、必要なバージョン | 公式ドキュメントと配布物の記述 |
| 比較、CI 連携、スキルの修正 | 未検証 |

どのケースも試行は数回です。「このスキルは何割の確率で呼ばれる」と言えるほどの回数ではありません。

## まとめ

- eval は、依頼文と合否のルールを YAML に残して、何度でも試せるテストです
- 「やること」に加えて「聞き返すこと」「やらないこと」もケースにします
- 数えられるルールはコードで、意味の判断は AI judge で採点します
- `skill-invocation` を入れると、「それっぽい返事だけどスキルは使っていない」を見つけられます
- FAIL が出たら、まず出力を読みます。直すのが grader のことも、スキルのこともあります
- 1 回の合格で終わらせない。私の eval は FAIL、FAIL、合格の順でした

私はこれまで、スキルが一度それっぽく動けば満足していました。次は `description` を直して、同じ eval で呼ばれる回数が増えるかを確かめてみます！

## 参考

- [GitHub Copilot Evals is now in public preview（GitHub Changelog）](https://github.blog/changelog/2026-11-17-github-copilot-evals-is-now-in-public-preview/)
- [How to use evals to make GitHub Copilot more effective（GitHub Blog）](https://github.blog/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/)
- [GitHub Copilot Evals 公式ドキュメント](https://github.github.io/evals/)
- [github/evals](https://github.com/github/evals)
- [github/evals-action](https://github.com/github/evals-action)
- [Vally ドキュメント](https://microsoft.github.io/vally/)
- [GitHub Copilot Evals を試してみた：Skill のテストの仕組みと、判定は AI がするのかを解説（Qiita、aktsmm さん）](https://qiita.com/aktsmm/items/58a690a297d7a4721296)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！12月の勉強会は終わってしまったので、今回は私が運営にかかわっているコミュニティを 2 つ紹介させてください。次回の予定は、connpass でメンバー登録しておくと追いやすいです。

### GitHub Copilot User Group Japan（Gh-CUG）

GitHub Copilot を実践的に使っていくためのユーザーコミュニティです。オンラインの「ゆるよな Gh-CUG」などを開催しています。

- 🔗 [GitHub Copilot User Group Japan（connpass）](https://gh-cug.connpass.com/)

### Microsoft Student Ambassadors Japan

学生向けの Microsoft 技術勉強会を開いています。直近では「MS Tech Camp #26 GitHubを学ぼう」を開催しました。

- 🔗 [Microsoft Student Ambassadors Japan（connpass）](https://mspjp.connpass.com/)
