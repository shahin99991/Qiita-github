# デモ手順書：Decision models（`copilot -p --decision` と SDK `decisions.ask`）

記事 [article-qiita.md](./article-qiita.md) に入れる実機スクリーンショットの撮影手順です。
**上から順にやれば、記事の `demo-XX` 画像が全部撮れて、記事の数値も自分の環境で再確認できる**ように並べてあります。

- 所要時間の目安: **約40分**
- 検証に使うスクリプト・サンプルの Issue: [samples/](./samples/)
- 画像の保存先: `./images/`（記事の画像パスは、先に書いてあります）
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-decision-models/images/<ファイル名>`
- 解説図（`img-00` 〜 `img-04`）は、image_generation ツールで生成して `images/` に入れてあります。**撮影するのは `demo-01` 〜 `demo-11` の11枚**と、任意の `demo-12` です
- **撮影状況（2026-12-14 22:10 時点）**: `demo-01` 〜 `demo-12` はすべて撮影済みで、記事に入れてあります（元のスクショは `images/_original/` に退避。`.gitignore` 済み）。`demo-01` は 1.0.125 のみで、旧版（1.0.47）の比較は撮れていません

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで、raw URL は 404 です。記事を公開する前に、必ず画像を先に push してください
> - 記事の frontmatter は `ignorePublish: true` にしてあります。画像を入れて、記録表（最後）を埋めてから `false` にします
> - 記事の数値は、記事を書いた時点（2026-12-14、Copilot CLI 1.0.125、`@github/copilot-sdk` 1.0.34、Linux）の結果です。**自分の環境の結果とズレたら、本文を直してください**（確率は、モデルの更新で変わりえます）

## 目次

1. [この手順書の読み方](#1-この手順書の読み方)
2. [事前準備](#2-事前準備)
3. [パート1：CLI のバージョンと `--decision` の有無（demo-01）](#パート1cli-のバージョンと---decision-の有無)
4. [パート2：boolean で3つの Issue を判定する（demo-02）](#パート2boolean-で3つの-issue-を判定する)
5. [パート3：`--output-format json` で確率を見る（demo-03）](#パート3--output-format-json-で確率を見る)
6. [パート4：`--model` でモデルを切り替える（demo-04）](#パート4--model-でモデルを切り替える)
7. [パート5：CLI の落とし穴（demo-05）](#パート5cli-の落とし穴)
8. [パート6：SDK で使えるモデルと上限を見る（demo-06）](#パート6sdk-で使えるモデルと上限を見る)
9. [パート7：`decisions.ask` で4問を聞く（demo-07）](#パート7decisionsask-で4問を聞く)
10. [パート8：`levels` に description が無いとき（demo-08）](#パート8levels-に-description-が無いとき)
11. [パート9：33問とタイムアウト（demo-09）](#パート933問とタイムアウト)
12. [パート10：言い回し・質問の組み合わせで確率が動くか（demo-10）](#パート10言い回し質問の組み合わせで確率が動くか)
13. [パート11：`triage.sh` で振り分ける（demo-11）](#パート11triagesh-で振り分ける)
14. [困ったとき](#困ったとき)
15. [後片付け](#後片付け)
16. [撮影した画像の一覧](#撮影した画像の一覧)
17. [記録表](#記録表)
18. [公開前チェックリスト](#公開前チェックリスト)

---

## 1. この手順書の読み方

| 記号 | 意味 |
| ---- | ---- |
| **操作** | やること（コピペで動くコマンド） |
| **期待** | 記事を書いた時点での結果。ズレたら、そのまま記録する |
| 📸 | スクリーンショットを撮るタイミング。ファイル名は記事のパスと同じ |
| 📝 | 記録表（[最後](#記録表)）に、結果を書くタイミング。`#1` などの番号は記録表と同じ |
| ⚠️ | ハマりやすい点 |

### スクリーンショットの撮り方

- **ターミナルだけ**を撮る。ウィンドウは幅 1,200px 前後、文字は読める大きさ（フォント 14〜16pt）。ダークテーマで全画像を揃える
- **1枚で「何が分かるか」を1つに絞る**。コマンドと出力の両方が1画面に収まるようにする（長いときは `clear` してから実行する）
- **トークンを映さない**: `export GH_TOKEN=...` の行と、`gh auth token` の出力は、画面に出さない（次の準備で、`.env` に近い形にして隠す）
- ホームのパスやユーザー名が気になるときは、プロンプトを `PS1='$ '` に短くしてから撮る
- 保存するファイル名は**ASCII のみ**。`images/` に、記事のパスと同じ名前で保存する

---

## 2. 事前準備

### 2-1. ツールを入れる

```bash
# Copilot CLI（--decision が入っている版）
npm i -g @github/copilot@1.0.125
copilot --version        # → GitHub Copilot CLI 1.0.125.

# jq（triage.sh で使う）
sudo apt-get install -y jq      # macOS なら brew install jq

# SDK とサンプル
cd copilot-decision-models/samples
npm install
```

- Windows の場合は WSL を使うのが楽です（`triage.sh` が bash のため）。SDK のスクリプト（`.mjs`）だけなら、PowerShell でも動きます
- **古い CLI（1.0.47 など）でも撮れるように**、可能なら**旧バージョンの環境も1つ残しておく**（パート1の比較用）。残していない場合は、パート1の「旧版」の画像は撮らずに、記事の該当の1行を削除する

### 2-2. SDK のスクリプト用の機能フラグ（重要）

SDK 1.0.34 は、decisions が機能フラグの裏にあります。**これを設定しないと、`list-models.mjs` は `[]` を返し、`triage.mjs` などは `notEnabled` で失敗します**（CLI の `--decision` は、設定なしで動きます）。

```bash
export COPILOT_CLI_ENABLED_FEATURE_FLAGS=DECISIONS_API
```

- 設定したシェルで、パート6〜11を実行する
- 設定しない状態の `[]`（パート6）や `notEnabled`（パート7）は、記事の注意書きの裏づけになるので、撮っておくと便利（任意。撮る場合は `demo-12-sdk-not-enabled.png` として、記事の `:::note warn` の下に1行足す）

### 2-3. 認証

Copilot にログイン済みのアカウントで動かします。記事では、`gh` のトークンを環境変数に渡しました。

```bash
export GH_TOKEN="$(gh auth token)"
```

- **この行は、スクリーンショットに映さない**。撮影前に、別ウィンドウで実行しておくか、`clear` で消してから撮る
- すでに `copilot` にログインしてあれば、不要です

### 2-4. 動作確認

```bash
cd copilot-decision-models/samples
copilot -p "Is this a bug report?" --decision boolean < issue-urgent.txt
```

`yes` か `no` が1行返れば、準備完了です。

### 2-5. 撮影前チェック

- [ ] トークン・メールアドレス・社内のリポジトリ名やホスト名が映り込んでいない
- [ ] ターミナルのウィンドウ幅・フォント・テーマが揃っている
- [ ] 通知・メニューバー・他のタブが映り込んでいない

---

## パート1：CLI のバージョンと `--decision` の有無

**確かめたいこと**: 古い CLI には `--decision` が無く、1.0.125 にはあること（記事の「`--decision` が見つからないときは、まずバージョンを確認」の根拠）。

**操作**

```bash
copilot --version
copilot --help | grep -n -A3 -- "--decision"
```

**期待**

- 1.0.125: `--decision <kind>` の説明（`Use one-shot decision inference instead of the agent loop` など）と、`--choice <value>` の説明が出る
- 1.0.47（旧版）: `grep` に何も出ない

📸 **`demo-01-cli-version-and-flag.png`**: 旧版と新版の2つを、**上下に並べて**（または2枚を結合して）1枚にする。バージョン行と `--decision` の説明の両方が見えるように

📝 記録 #1: 旧版で `--decision` が無かったか（どのバージョンで確認したか）

⚠️ 旧版が無い場合は、新版（`--decision` の説明が出た画面）だけでよい。そのときは、記事の本文「最初に手元に入っていた CLI は 1.0.47 で…」の下の画像の説明文を、「1.0.125 では `--decision` が使える」に直す

---

## パート2：boolean で3つの Issue を判定する

**確かめたいこと**: 同じ質問に対して、Issue ごとに `yes` / `no` が変わること。

**操作**

```bash
for f in issue-urgent issue-doc issue-ambig; do
  echo "== $f"
  copilot -p "Does this issue need urgent escalation?" --decision boolean < $f.txt
done
```

**期待**: `issue-urgent` → `yes`、`issue-doc` → `no`、`issue-ambig` → `no`

📸 **`demo-02-cli-boolean.png`**: 3つの結果が1画面に収まっている状態（`== issue-xxx` の見出しつき）

📝 記録 #2: 3つの出力（`yes` / `no`）

---

## パート3：`--output-format json` で確率を見る

**確かめたいこと**: JSONL で確率が取れること。`issue-ambig` が「`no` だが、迷っている」こと（記事では 0.37）。

**操作**

```bash
copilot -p "Does this issue need urgent escalation?" --decision boolean --output-format json < issue-ambig.txt

copilot -p "Classify this issue" \
  --decision choice --choice bug --choice feature --choice docs \
  --output-format json < issue-doc.txt
```

**期待**

- 1つ目: `{"type":"decision.result","model":"gpt-6-luna-decisions","answer":{"kind":"boolean","value":false,"probability":0.37}}`
- 2つ目: `kind` が `choice`、`value` が `docs`、`probabilities` が3つ、`tied` が `false`、`confidence` が `1`

📸 **`demo-03-cli-json.png`**: 上の2つのコマンドと、その JSON 出力が見える状態。`probability` と `probabilities` の部分が読めること（折り返しで読みにくいときは、ウィンドウを広げるか、`| jq .` を付けて整形してもよい）

📝 記録 #3: `issue-ambig` の `probability`（0.37 と違ったら、その値）

---

## パート4：`--model` でモデルを切り替える

**確かめたいこと**: 2つのモデルで、同じ質問の確率が違うこと。

**操作**

```bash
for m in gpt-6-luna-decisions microsoft-decision-1-1; do
  echo "== $m"
  copilot -p "Does this issue need urgent escalation?" --decision boolean \
    --model $m --output-format json < issue-ambig.txt
done
```

**期待**: `gpt-6-luna-decisions` は 0.37、`microsoft-decision-1-1` は 0.123 前後（`microsoft-decision-1-1` は 0.12325… のように細かい小数）

📸 **`demo-04-cli-model-compare.png`**: 2つのモデルの出力が、見出しつきで並んでいる状態

📝 記録 #4: 2つの `probability`

---

## パート5：CLI の落とし穴

**確かめたいこと**: 記事の「CLI でハマった・気づいた点」の4つ。

**操作**

```bash
# (a) 標準入力が空でも答える
copilot -p "Is this urgent?" --decision boolean < /dev/null

# (b) --model に chat モデルを指定する
copilot -p "x?" --decision boolean --model gpt-6-luna < issue-ambig.txt; echo "exit=$?"

# (c) --decision score
copilot -p "x?" --decision score < issue-ambig.txt; echo "exit=$?"

# (d) --choice が1個だけ
copilot -p "x" --decision choice --choice only < issue-ambig.txt
```

**期待**

- (a): エラーにならず、`no` などが返る
- (b): `No usable decision model.`、`exit=1`
- (c): `invalid value 'score' for '--decision <kind>'`（`[possible values: boolean, choice]`）、`exit=1`
- (d): `--decision choice requires between 2 and 10 --choice values.`

📸 **`demo-05-cli-edge-cases.png`**: (a)〜(d) のコマンドと出力が、1画面に収まっている状態。長いときは (a)(b) と (c)(d) の2枚を縦に結合してもよい

📝 記録 #5: (a) の出力、(b) の終了コード

⚠️ 記事には「拒否（refusal）のときは、終了コードが0以外になる（`--help` の記載）」と書いたが、**実際に拒否を起こせていない**。もし拒否が起こせたら、その出力と終了コードを記録して、記事に足す

---

## パート6：SDK で使えるモデルと上限を見る

**確かめたいこと**: `listModels()` が2つのモデルと `limits` を返すこと。

**操作**

```bash
node list-models.mjs
```

**期待**（フラグを設定していないと `[]`。2-2 を確認）: `gpt-6-luna-decisions`（`isDefault: true`、`supportsRefusals: true`）と、`microsoft-decision-1-1`（`supportsRefusals: false`）。`limits` は `maxQuestions: 32`、`minOptions: 2`、`maxOptions: 10`、`minLevels: 2`、`maxLevels: 10`、`maxRequestBytes: 262144`、`maxJsonDepth: 32`

📸 **`demo-06-sdk-models-list.png`**: 出力の全体（2つのモデルの `limits` まで）が見える状態。長いときは、`clear` してから実行して、スクロールせずに収まるようにする

📝 記録 #6: `maxQuestions` と `supportsRefusals`（モデルごと）

---

## パート7：`decisions.ask` で4問を聞く

**確かめたいこと**: 4問を1リクエストで聞けること。`latencyMs` と `outputTokens`。

**操作**

```bash
node triage.mjs issue-urgent.txt
```

**期待**

```text
model=gpt-6-luna-decisions latency=498ms outputTokens=0
needsEscalation: p(yes)=1
touchesAuth: p(yes)=1
category: bug tied=false [bug:1 feature:0 docs:0]
severity: high tied=false [low:0 medium:0.01 high:0.99]
```

（`latency` は 450〜600ms 前後。1回目だけ、1.8秒前後になることがある）

📸 **`demo-07-sdk-ask-output.png`**: 上の出力（`listModels` の2行を含む）が1画面に収まっている状態

📝 記録 #7: `latency`、`outputTokens`

---

## パート8：`levels` に description が無いとき

**確かめたいこと**: `levels` に `description` が無いと、場所の出ないエラーになること。

**操作**

```bash
node invalid-level.mjs issue-urgent.txt
```

**期待**

```text
Invalid decisions request.
{"kind":"invalidRequest","violations":[{"path":"","rule":"schema"}]}
```

📸 **`demo-08-sdk-invalid-level.png`**: エラーの2行と、実行したコマンド。余裕があれば、エディタで `invalid-level.mjs` の `levels: [{ label: "low" }, ...]` の行を並べて映すと、原因が伝わりやすい

📝 記録 #8: エラーの内容（`path` が空か）

---

## パート9：33問とタイムアウト

**確かめたいこと**: 33問で `maxQuestions` エラー、`timeoutMs: 250` で `timeout` になること。2モデルの比較（`confidence` の数値）。

**操作**

```bash
node limits.mjs issue-ambig.txt
```

**期待**

```text
gpt-6-luna-decisions 1724ms needsEscalation=0.24 category=bug [bug:0.98 feature:0 needs-info:0.02] confidence=0.97
microsoft-decision-1-1 360ms needsEscalation=0.201… category=bug [bug:0.899… feature:0.0015… needs-info:0.099…] confidence=0.849…
33問 -> invalidRequest [{"path":"questions","rule":"maxQuestions","actual":33,"limit":32}]
timeoutMs=250 -> timeout
```

📸 **`demo-09-sdk-limits.png`**: 4行の出力（2モデル、33問、timeout）が1画面に収まっている状態

📝 記録 #9: 33問のエラー内容、`timeoutMs=250` の結果（`timeout` にならず `ok` のこともある。その場合はそのまま記録して、記事の「③」を直す）

⚠️ `microsoft-decision-1-1` の `confidence` 0.849 と、記事の「確率 0.90 → confidence 0.85」の図（`img-03`）が対応している。値が違ったら、`img-03` の数字を作り直す

---

## パート10：言い回し・質問の組み合わせで確率が動くか

**確かめたいこと**（記事でいちばん大事な部分）

1. 同じ質問を5回投げて、毎回同じ確率か
2. 言い回しを変えると、確率が動くか
3. `microsoft-decision-1-1` は、他の質問と一緒だと値が変わるか

**操作**

```bash
node wording-batch.mjs issue-ambig.txt
```

**期待**

```text
--- 同じ入力・同じ質問を5回
gpt-6-luna-decisions     0.24 (1848ms)  0.24 (484ms)  0.24 (463ms)  0.24 (494ms)  0.24 (496ms)
microsoft-decision-1-1   0.048 (355ms)  0.048 (345ms)  0.048 (342ms)  0.048 (354ms)  0.048 (347ms)
--- 言い回しだけ変える（microsoft-decision-1-1、1問だけ）
0.123   Does this issue need urgent escalation?
0.184   Is this issue urgent?
0.022   Should an on-call engineer be paged for this issue right now?
--- 同じ esc を、1問だけ／他の質問と一緒に
gpt-6-luna-decisions     esc だけ                 0.24
gpt-6-luna-decisions     esc + category         0.24
gpt-6-luna-decisions     esc + auth + category  0.24
microsoft-decision-1-1   esc だけ                 0.048
microsoft-decision-1-1   esc + category         0.201
microsoft-decision-1-1   esc + auth + category  0.201
```

📸 **`demo-10-wording-and-batch.png`**: 3つのブロック（5回、言い回し、まとめ方）が見える状態。**出力が長いので、ウィンドウを縦に広げるか、2枚に分けて縦に結合する**

📝 記録 #10: 3つのブロックそれぞれの結果（特に、`microsoft-decision-1-1` の「1問だけ」と「2問以上」の値の違いが再現したか）

⚠️ **ここの結果が再現しなかったら、記事の該当セクション（「`microsoft-decision-1-1` は、他の質問と一緒だと値が変わった」）を書き直すか、削除してください**。モデル側の更新で変わっている可能性があります

---

## パート11：`triage.sh` で振り分ける

**確かめたいこと**: CLI だけで、3つの Issue が期待どおり振り分けられること。

**操作**

```bash
for f in issue-urgent issue-doc issue-ambig; do
  echo "== $f"
  ./triage.sh < $f.txt
done
```

**期待**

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

📸 **`demo-11-triage-sh.png`**: 上の出力が1画面に収まっている状態

📝 記録 #11: 3つの振り分け結果

⚠️ 実行に3つ × 2回の CLI 呼び出し（約6回）かかるので、**全体で15〜30秒**かかる。撮影前に、一度通しで動かしておく

---

## 困ったとき

| 症状 | 原因・対処 |
| ---- | ---------- |
| `--decision` が `unknown option` | CLI が古い。`npm i -g @github/copilot@1.0.125`（または最新）に上げる |
| SDK の `listModels()` が `[]` / `decisions.ask` が `notEnabled` | `COPILOT_CLI_ENABLED_FEATURE_FLAGS=DECISIONS_API` を `export` していない（2-2）。同じシェルで実行しているかも確認する |
| `No usable decision model.` | アカウントの権限か、機能が無効。`listModels()`（パート6）で、空配列になっていないか確認する。または、`--model` に chat モデルを指定していないか確認する |
| `unauthenticated` | ログインしていない。`copilot` を対話で起動してログインするか、`GH_TOKEN` を設定する |
| `rateLimited` / `overloaded` | 続けて叩きすぎ。少し待って再実行する。`rateLimited` には `retryAfterMs` が付くことがある |
| `triage.sh: jq: command not found` | `jq` を入れる（2-1） |
| `node: Cannot find module '@github/copilot-sdk'` | `samples/` で `npm install` を実行していない |
| 確率が、記事と少し違う | モデル更新やプラン・アカウントの違いで変わりうる。**そのまま記録**して、記事の数値を自分の値に直す |

---

## 後片付け

- [ ] `samples/node_modules/` は `.gitignore` で除外されている（コミットしない）
- [ ] `GH_TOKEN` を `export` したシェルは、閉じる（または `unset GH_TOKEN`）
- [ ] グローバルに入れた CLI のバージョンを、元に戻すかは自由（戻さなくてよい）

---

## 撮影した画像の一覧

| ファイル名 | 内容 | 記事内の位置 |
| ---------- | ---- | ------------ |
| `demo-01-cli-version-and-flag.png` | 旧版に `--decision` が無く、1.0.125 にはある | 検証環境と準備 |
| `demo-02-cli-boolean.png` | 3つの Issue への boolean 判定（yes / no / no） | ① CLI |
| `demo-03-cli-json.png` | `--output-format json` の boolean と choice | ① CLI |
| `demo-04-cli-model-compare.png` | `--model` で2つのモデルを比較 | ① CLI |
| `demo-05-cli-edge-cases.png` | 標準入力なし／chat モデル指定／score／choice 1個 | ① CLI |
| `demo-06-sdk-models-list.png` | `listModels()` の出力 | ② SDK |
| `demo-07-sdk-ask-output.png` | `triage.mjs` で4問を1リクエストで聞いた結果 | ② SDK |
| `demo-08-sdk-invalid-level.png` | `levels` に `description` が無いエラー | ② SDK |
| `demo-09-sdk-limits.png` | 2モデル比較、33問エラー、`timeout` | ② SDK |
| `demo-10-wording-and-batch.png` | 5回・言い回し・まとめ方での確率の変化 | ハマりどころ：確率の読み方 |
| `demo-11-triage-sh.png` | `triage.sh` の振り分け結果 | 実践 |
| `demo-12-sdk-not-enabled.png` | フラグ未設定で `listModels()` が `[]` | ② SDK（フラグの注意書き） |

撮れなかった画像は、記事の該当する `![...](...)` の1行を削除してください（文章だけで成立するようにしてあります）。

---

## 記録表

撮影しながら、結果を書き込みます。**記事と違った箇所は、本文を直します**。

| # | 確かめたこと | 結果（自分の環境） | 記事と一致？ |
| - | ------------ | ------------------ | ------------ |
| 1 | 旧版 CLI に `--decision` が無い（バージョン: ____） | | |
| 2 | boolean の3つの出力（urgent / doc / ambig） | | |
| 3 | `issue-ambig` の `probability`（記事: 0.37） | | |
| 4 | 2モデルの `probability`（記事: 0.37 / 0.123） | | |
| 5 | 標準入力が空でも答える／`--model gpt-6-luna` の終了コード（記事: 1） | | |
| 6 | `maxQuestions`、`supportsRefusals`（記事: 32 / true・false） | | |
| 7 | `latency`、`outputTokens`（記事: 約500ms / 0） | | |
| 8 | `levels` の `description` 無しのエラー（`path` が空） | | |
| 9 | 33問のエラー、`timeoutMs=250` の結果 | | |
| 10 | 同じ質問5回、言い回し、`microsoft-decision-1-1` の1問 vs 複数問（記事: 0.048 / 0.201） | | |
| 11 | `triage.sh` の3つの振り分け | | |

---

## 公開前チェックリスト

- [ ] `images/` に `demo-01` 〜 `demo-11` の11枚が入っている（撮れなかった分は、記事から該当行を削除した）
- [ ] 画像を **GitHub に push 済み**（raw URL が 404 でない）
- [ ] 画像に、トークン・メールアドレス・社内情報が映っていない
- [ ] 記録表を埋めて、記事の数値と違った箇所は本文を直した
- [ ] 記事の「検証環境」の表（CLI のバージョン、SDK のバージョン、OS）が、自分の環境と合っている
- [ ] 公開前に、[Changelog](https://github.blog/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/) と [`copilot --help`](./samples/) を再確認した（Public preview のため、名前・引数が変わっていないか）
- [ ] 末尾の「📣 最後に、少し宣伝させてください！」のイベント（ゆるよな Gh-CUG #09、12/15）の日時・URL を、公開日に connpass で確認した。**開催済みなら外して、直近の予定に差し替える**（公開が12/15の21:00以降になるなら、差し替えが必要）
- [ ] frontmatter の `ignorePublish: true` を `false` にした
- [ ] Advent Calendar の14日目に、記事を紐付けた
- [ ] `qiita publish` などで、Qiita に公開した（`public/` と `id` の運用は、他の記事と同じ）
