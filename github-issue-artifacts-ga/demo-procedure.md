# デモ手順書：Issue artifacts GA（2026-12-10）

> ✅ **撮影は完了しました（2026-12-11）。** 記事の画像は `images/demo-01〜24` に、わかりやすい名前で入れ直してあります（この手順書の `demo-XX` の名前とは一部違います。使わなかった画像は `images/_unused/`）。以降は、再検証するときの記録として残しています。

記事 [article-qiita.md](./article-qiita.md) の検証と、スクリーンショット撮影のための手順書です。
**上から順にやれば、記事の `demo-XX` 画像が全部撮れて、「確かめたいこと」も全部埋まる**ように並べてあります。

- 所要時間の目安: **約40分**（Copilot app のセッション待ちを含む）
- 検証用リポジトリ: **[srohoman-bot/github-issue-artifacts-ga-demo](https://github.com/srohoman-bot/github-issue-artifacts-ga-demo)**（構築済み。public、中身はすべてダミー）
- ローカルの作業フォルダー: `~/github-issue-artifacts-ga-demo`（**WSL**。以降のコマンドは bash 前提で、Windows の PowerShell ではなく WSL のターミナルで実行する）
- 画像の保存先: `./images/`（記事の画像パスは、先に書いてあります）
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/<ファイル名>`
- 生成済みの図解（撮影不要）: `img-00-tldr-overview.png` / `img-01-plan-handoff-flow.png` / `img-02-where-to-put-outputs.png`

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで raw URL は 404 です。記事を公開する前に、必ず画像を先に push してください
> - 記事の frontmatter は `ignorePublish: true` にしてあります。画像を入れて、記録表（最後）を埋めてから `false` にします
> - 記事は、公式 changelog・Docs・`gh` マニュアル・REST API リファレンス・Community のスレッドから組み立てました。**実機の結果とズレていたら、本文を直してください**
> - **検証用リポジトリは、必ずダミーの内容だけ**にします。public リポジトリの artifact は、REST API で認証なしに読めます（パート6で確かめます）

## 目次

1. [この手順書の読み方](#1-この手順書の読み方)
2. [事前準備](#2-事前準備)
3. [パート1：GitHub.com で artifact を作る](#パート1githubcom-で-artifact-を作る)
4. [パート2：Copilot app に計画を作らせる](#パート2copilot-app-に計画を作らせる)
5. [パート3：gh issue artifact を使う](#パート3gh-issue-artifact-を使う)
6. [パート4：別のセッションが artifact を読めるか](#パート4別のセッションが-artifact-を読めるか)
7. [パート5：Slack スレッドを artifact にする（任意）](#パート5slack-スレッドを-artifact-にする任意)
8. [パート6：public リポジトリで認証なしに読めるか](#パート6public-リポジトリで認証なしに読めるか)
9. [後片付け](#後片付け)
10. [撮影した画像の一覧](#撮影した画像の一覧)
11. [記録表](#記録表)
12. [記事の文言を確認する箇所](#記事の文言を確認する箇所)
13. [公開前チェックリスト](#公開前チェックリスト)

---

## 1. この手順書の読み方

| 記号 | 意味 |
| ---- | ---- |
| **操作** | やること |
| **期待** | ドキュメントや Community の投稿から見て、こうなるはず、という結果 |
| 📸 | スクリーンショットを撮るタイミング。ファイル名は記事のパスと同じ |
| 📝 | 記録表（[最後](#記録表)）に、結果を書くタイミング。`#1` などの番号は記録表と同じ |
| ⚠️ | ハマりやすい点 |

**期待どおりにならなくても、そのまま記録してください**。ズレたこと自体が、記事のネタになります（本文を直します）。

### スクリーンショットの撮り方

- ブラウザーの幅は 1,400px 前後、拡大率は 100〜125%。文字が読めること
- 撮影範囲は、**Issue の Artifacts セクションとサイドパネル**が入るように切り取る
- アカウント名・メールアドレス・トークンが写り込んでいないか、保存前に確認する
- ターミナルは、フォントサイズを大きめ（14pt 以上）にして、コマンドと出力が両方入るように撮る
- 保存名は記事のパスどおり（`demo-01-add-artifact-menu.png` など）。保存先は `./images/`

---

## 2. 事前準備

### 2-0. 構築済みの環境（確認だけ）

| もの | 内容 |
| ---- | ---- |
| リポジトリ | [srohoman-bot/github-issue-artifacts-ga-demo](https://github.com/srohoman-bot/github-issue-artifacts-ga-demo)（public、`main` に push 済み） |
| ローカル clone | WSL: `~/github-issue-artifacts-ga-demo` |
| アプリ本体 | `index.html` / `src/login.js` / `src/login.css`（パスワード欄が1つだけのログイン画面） |
| 添付用の素材 | `demo-assets/plan.md` / `mock.html` / `notes (draft).md` / `flow.png`（括弧つきのファイル名は、わざと） |
| `.gitignore` | `.agent-context/` を除外（パート3の `download` 先） |
| Issue #1 | **【Web】**パート1で使う（artifact は付いていない） |
| Issue #2 | **【Copilot app】**パート2・パート4で使う |
| Issue #3 | **【gh CLI】**パート3・パート6で使う |

3つの Issue は、タイトル以外は同じ本文です（パスワード表示ボタンを追加したい、というダミーの依頼）。**artifact は1つも付けていません**。画面で最初から撮れます。

> ℹ️ 手順書のコマンドを、使い捨ての Issue で一通り実行して、動くことを確認済みです（確認した内容は[記録表](#記録表)の「事前確認」列）。確認に使った Issue は削除してあります。

### 2-1. `gh` を確認する 📝 #1

**WSL には、`~/.local/bin/gh`（2.107.0、arm64）を入れてあります。** `/usr/bin/gh`（2.45.0）より先に PATH に入るので、**WSL のターミナルで** `gh` と打てば新しいほうが動きます。

> ⚠️ **Windows の PowerShell の `gh` は古い**（`unknown command "artifact" for "gh issue"` と出る）。このデモは **WSL のターミナルだけ**で行う。VS Code のターミナルが PowerShell なら、ターミナルの種類を WSL（Ubuntu）に切り替える

```bash
hash -r
which -a gh
gh --version
gh issue artifact --help
```

- **期待**: `/home/shahin/.local/bin/gh` が先頭に出て、`gh version 2.107.0`。`gh issue artifact --help` に `create` / `delete` / `download` / `edit` / `list` / `view` が出る
- 別のマシンで試すときは、**2.103.0 以降**にしてください（それより古いと `artifact` サブコマンドがありません）。tarball なら、次のとおりです（アーキテクチャーは `uname -m` で確認。x86_64 なら `amd64`）

```bash
curl -sL https://github.com/cli/cli/releases/download/v2.107.0/gh_2.107.0_linux_arm64.tar.gz | tar xz -C /tmp
install -m755 /tmp/gh_2.107.0_linux_arm64/bin/gh ~/.local/bin/gh
```

- 📸 **`demo-07-gh-version-help.png`**: `gh --version` と `gh issue artifact --help` の出力が両方入るように撮る。記事の本文は「古い gh（2.45.0）だと `artifact` が出ない」と書いているので、**先に撮ってある PowerShell のエラー画面（`unknown command "artifact" for "gh issue"`）は、更新前の状況として使える**（任意。別の画像名にして、記事に入れるかは後で決める）

### 2-2. gh のアカウントを srohoman-bot にする

検証用リポジトリの持ち主は **srohoman-bot** です。WSL の gh は、いまのアクティブなアカウントが **shahin99991** なので、切り替えてから操作します。

```bash
gh auth switch --user srohoman-bot
gh auth status
cd ~/github-issue-artifacts-ga-demo
```

- ブラウザー側（Issue を開く、Artifacts を作る）も、**srohoman-bot でログイン**した状態で行う
- 撮影のあと、`gh auth switch --user shahin99991` で戻す

### 2-3. 素材の中身

`demo-assets/` に入っています。パート1で貼り付ける素材は、ここから開いてコピーします。

```bash
cat demo-assets/plan.md
cat demo-assets/mock.html
cat 'demo-assets/notes (draft).md'
```

---

## パート1：GitHub.com で artifact を作る

### 1-1. Add artifact のメニューを開く 📝 #2

**操作**

1. **Issue #1（【Web】）**を開く: <https://github.com/srohoman-bot/github-issue-artifacts-ga-demo/issues/1>
2. 右側の **Artifacts** セクションにある `+`（Add artifact）をクリックする

**期待**: メニューに **Add link** / **Create artifact** / **Create HTML artifact** が出る

📸 **`demo-01-add-artifact-menu.png`**: メニューが開いた状態。Artifacts セクション全体が入るように撮る

### 1-2. Markdown の artifact を作る 📝 #3

**操作**

1. **Create artifact** を選ぶ
2. 名前に `research-notes`、内容に `demo-assets/plan.md` の中身を貼って保存する
3. Artifacts セクションに出た名前をクリックして、サイドパネルで開く

**期待**: Issue の横にサイドパネルが開き、Markdown が描画される。共有用の URL を、パネルのリンクアイコンからコピーできる

**確かめたいこと**

- 全画面表示のボタンがあるか（GA の新機能）。あれば押して、全画面で開く

📸 **`demo-02-markdown-artifact-panel.png`**: サイドパネルで開いた状態。全画面ボタンが写るようにする（全画面にした画面も、予備で1枚撮っておく）

### 1-3. HTML の artifact を作る 📝 #4

**操作**

1. `+` → **Create HTML artifact**
2. 名前に `login-mock`、内容に `demo-assets/mock.html` の中身を貼って保存する
3. 作った artifact を開く

**期待**

- 最初は **Source** 表示で開く
- **Preview** を押すと、「ユーザーが書いたコードを実行する」という警告が出る
- Preview で描画されると、ボタンが表示される（制限つきサンドボックス内）

**確かめたいこと**

- Preview 内で「表示」ボタンを押すと、入力欄の文字が見える／隠れるか（スクリプトが動くか）。記事は「制限つきのサンドボックス」としか書いていないので、**動かなかったらそれも記録する**
- **Source** に戻せるか（docs では「Source」、REST API のリファレンスでは「Show source」と、表記が分かれている）

📸 **`demo-03-html-source-preview.png`**: **Source 表示のまま**撮る（警告が出ている画面があれば、そちらを優先）。警告と Preview の2枚を撮って、見やすいほうを採用する

### 1-4. リンクの artifact を作る 📝 #5

**操作**: `+` → **Add link** で、名前 `design-reference`、URL `https://example.com/` を追加する

**期待**: Artifacts セクションに、リンクとして並ぶ

### 1-5. 編集して、履歴を見る 📝 #6

**操作**

1. `research-notes` を開いて、鉛筆アイコン（Edit）で内容を1行足して保存する
2. もう一度編集して、名前を `research-notes-v2` に変える
3. 履歴アイコンをクリックして、バージョンを選ぶ

**期待**: バージョンごとに、名前・内容・作成者・作成日時が見られる

**確かめたいこと**

- **Web UI に、バージョンを戻す（restore）ボタンがないこと**（docs では「戻せない」と書かれている）

📸 **`demo-04-version-history.png`**: 履歴パネルで、複数のバージョンが並んでいる状態

### 1-6. 並べ替えと削除（撮影なし）📝 #7

- ドラッグ、または `…` → **Move** で並べ替えられるか
- `design-reference`（リンク）を削除して、確認ダイアログの文言を記録する（**「元に戻せない」「履歴も消える」旨の警告が出るか**）

---

## パート2：Copilot app に計画を作らせる

### 2-1. セッションを開始する 📝 #8

**操作**

1. GitHub Copilot app を開き、`srohoman-bot/github-issue-artifacts-ga-demo` を接続する（WSL のフォルダーを開けない場合は、リポジトリ名で接続）。**srohoman-bot でサインインしている**こと
2. Issue の一覧から、**Issue #2（【Copilot app】）**を選んで、**そこからセッションを開始**する（**Plan** モードを選ぶ）
3. 次の依頼を送る

```text
この Issue の実装計画を、plan という名前の artifact として作って。
変更するファイル、手順、確認方法を分けて書いて。
```

📸 **`demo-05-copilot-app-request.png`**: 依頼を送った直後の画面（Issue から開始したこと、モード、依頼文が分かる）

### 2-2. Issue に添付されたか確認する 📝 #9

**期待**: セッションの途中または終了後、**Issue の Artifacts セクションに `plan` が増える**（手動で添付しなくても、自動で付く）

**確かめたいこと**

- 添付されるまでの時間（目安）
- 種類が **Plan** として付くか、通常のドキュメントとして付くか
- Issue の履歴（タイムライン）に、添付されたことが出るか

📸 **`demo-06-plan-attached.png`**: ブラウザーで Issue #2 を開いて、Artifacts セクションに `plan` が増えた状態

### 2-3. HTML のモックを依頼する（GA の新機能）📝 #10

**操作**: 同じセッションで、次のように依頼する

```text
ログイン画面のモックを、HTML の artifact として作って。
```

**確かめたいこと**

- Copilot app の中で、HTML artifact を**作成・編集・表示**できるか（GA の changelog に書かれた新機能）
- Issue 側にも添付されるか

📸 （予備）Copilot app 内で HTML artifact を表示した画面。記事には現状入れていません。入れたくなったら `demo-11-copilot-app-html.png` として、記事の「Copilot app に計画を作らせて…」の節に追記します

---

## パート3：gh issue artifact を使う

**Issue #3（【gh CLI】）**を使います。作業フォルダーは `~/github-issue-artifacts-ga-demo` です（`-R` を付けなくてよい）。**WSL のターミナル**で実行します。

```bash
cd ~/github-issue-artifacts-ga-demo
gh auth switch --user srohoman-bot   # まだなら
```

⚠️ `#` を含む引数は、シングルクォートで囲む（下のコマンドはすべてそうしてある）。

### 3-1. create 📝 #11

```bash
# 名前を # で指定して、Plan として作る
gh issue artifact create 3 'demo-assets/plan.md#implementation-plan' --type plan

# HTML ファイルは、HTML の artifact になる
gh issue artifact create 3 demo-assets/mock.html

# 名前に括弧が入ったファイル
gh issue artifact create 3 'demo-assets/notes (draft).md'
```

**事前確認の結果（使い捨ての Issue で実行済み）**

- `created 1 implementation-plan`、`created 2 mock.html`、`created 3 notes draft.md` のように、番号と名前が返る
- 括弧は取り除かれ、`notes (draft).md` は **`notes draft.md`** になった
- `--type plan` のものは、`list --json` の `type` が **`plan`** と出る（`--type` なしの Markdown は `generic`）
- **日本語の名前も使える**（`'demo-assets/plan.md#日本語の名前'` → 名前は `日本語の名前`）
- `#名前` と `--name` は**同時に指定できない**（`specify the name with #<name> or --name, not both`）

**画面で確かめたいこと**: ブラウザーで Issue #3 を開いて、Plan と通常のドキュメントで、**表示が違うか**（マニュアルには「A plan currently behaves the same as a generic document」とある）

### 3-2. list / view 📝 #12

```bash
gh issue artifact list 3
gh issue artifact list 3 --json number,name,type
gh issue artifact list 3 --type plan
gh issue artifact view 3 1
gh issue artifact view 3 1 --json body --jq .body
```

**事前確認の結果**: 番号順に並ぶ。`list` は `番号<TAB>名前<TAB>種類<TAB>作成日時`。`view` は `name / number / version / type / creator / created / updated-by / updated / url` のあとに本文が出る。`--json body --jq .body` で本文だけが出る

### 3-3. download 📝 #13

```bash
gh issue artifact download 3 --dir .agent-context
ls .agent-context
```

**事前確認の結果**: `<番号>-<名前>` で保存される。名前の空白は `-` になった（`3-notes-draft.md`）。HTML は `.html`、日本語の名前は `4-日本語の名前.md`。`.agent-context/` は `.gitignore` 済みなので、`git status` に出ない

📸 **`demo-08-gh-list-view-download.png`**: `list`、`view`、`download`、`ls .agent-context` の出力が入るように撮る（1枚に収まらなければ、縦長に連結する）

### 3-4. edit と --restore-version 📝 #14

```bash
# 内容を1行足したファイルで置き換える
cp demo-assets/plan.md /tmp/plan-v2.md && echo '- 追記: 履歴の確認用' >> /tmp/plan-v2.md
gh issue artifact edit 3 1 --body-file /tmp/plan-v2.md
gh issue artifact view 3 1 --json versions --jq '.versions | length'   # 2
gh issue artifact edit 3 1 --restore-version 1
gh issue artifact view 3 1 --json versions --jq '.versions | length'   # 3
```

**事前確認の結果**: `edit` で `updated`、`--restore-version 1` で `restored` と出て、バージョンが **2 → 3** と増えた（過去のバージョンを上書きするのではなく、新しいバージョンとして保存される）

📸 **`demo-09-restore-version.png`**: ブラウザーの履歴パネルで、復元後に新しいバージョンが増えている状態（ターミナルの出力と、横に並べてもよい）

### 3-5. attach（任意）

```bash
gh issue artifact create 3 demo-assets/plan.md --attach './demo-assets/flow.png#flow-alt' --name attach-test
```

**事前確認の結果**: `created 5 attach-test` と返った（エラーなし）。**ブラウザーで、画像が artifact の本文に入っているか**を確認して、動いていたら、記事の「gh issue artifact で…」の節に一言足す（記事には入れていない）

---

## パート4：別のセッションが artifact を読めるか

**この記事でいちばん確かめたいパートです。** Community の jim-duncan さんは、preview 期間に「Copilot に割り当てたセッションが artifact を読めなかった」と報告しています（GitHub MCP サーバーに artifact を読むツールがなく、`gh api` は DNS 監視プロキシでブロックされた）。GA で変わったかを確かめます。

### 4-1. Copilot app の別セッションで読ませる 📝 #15

**操作**

1. Copilot app で、**新しいセッション**を開始する（パート2のセッションとは別）
2. **Issue #2** を選んで、次のように依頼する（パート2で、plan が付いている Issue）

```text
この Issue に添付されている plan という artifact を読んで、そこに書かれた手順を要約して。
```

**確かめたいこと**

- 別セッションが、artifact の内容を読めたか
- 読めなかった場合、エージェントがどう答えたか（エラー文をそのまま記録する）
- 使っていたツール（GitHub MCP サーバーのツール名、`gh` など）

### 4-2. Issue を Copilot に割り当てる（できれば）📝 #16

**操作**

1. 検証用リポジトリで Copilot のコーディングエージェントが使えるなら、**Issue #2** を Copilot に割り当てる（使えなければ、この項目は飛ばして記録表に「未確認」と書く）
2. 実行されたセッションのログで、artifact を読もうとしたか、読めたかを確認する

**期待は決めない。**

**参考（事前調べ）**: OSS の [github/github-mcp-server](https://github.com/github/github-mcp-server) には、`issue_artifact_read`（`list` / `get`）と `issue_artifact_write` がありますが、`docs/feature-flags.md` によると **`--features=issue_artifacts` を付けないと出てきません（既定は off）**。Copilot のセッションに入っている MCP サーバーで、この2つのツールが見えるかも、あわせて記録してください（セッションに「使えるツールの一覧を出して」と頼めば分かります）。

結果は、そのまま記事に反映します（読めたら「preview の報告は GA で解消していた」、読めなければ「今も引き継ぎに注意」と書く）

📸 結果が分かる画面を撮っておく。記事には入っていないので、**使う場合は `demo-12-agent-read-result.png`** として、記事の「実装を渡すときの落とし穴」の節に入れる

---

## パート5：Slack スレッドを artifact にする（任意）

Slack app の紹介ページでは、「Slack スレッドを GitHub の Issue にリンクする」機能に **Limited rollout** と書かれています。使えない場合は、記録表に「利用不可」と書いて飛ばしてください。

### 5-1. スレッドから Issue を作る 📝 #17

**操作**

1. Slack に GitHub app を追加する（ワークスペースの管理者の承認が必要な場合がある）
2. テスト用のチャンネルでダミーのスレッドを作り、`@GitHub` に Issue の作成を依頼する
3. 作られた Issue の Artifacts セクションを確認する

**期待**: Slack スレッドが、link の artifact として添付される

📸 **`demo-10-slack-thread-artifact.png`**: Issue の Artifacts セクションに、Slack スレッドのリンクが付いている状態（Slack のワークスペース名やメンバーが写り込まないように）。撮れなかったら、**記事から該当画像の行を消す**

---

## パート6：public リポジトリで認証なしに読めるか

記事の「public リポジトリの artifact は、誰でも読める」の根拠を、実機で確かめます。

### 6-1. 認証なしで GET する 📝 #18

**事前確認の結果**: Issue に artifact が付いている public リポジトリで、`Authorization` なしの GET が **200** で返り、`body` に本文が入っていた（使い捨ての Issue で確認済み。そのあと Issue を削除したら、同じ URL は 404 になった）。ここでは、**パート3のあとの Issue #3 で、もう一度確認して記録します**

```bash
curl -s -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2026-03-10" https://api.github.com/repos/srohoman-bot/github-issue-artifacts-ga-demo/issues/3/artifacts
```

- **`Authorization` ヘッダーは付けない**（`gh api` ではなく `curl` を使うのは、そのため）

**期待**: 200 で、artifact の一覧（`name`、`type`、`body` など）が JSON で返る

**確かめたいこと**

- `body` に、パート1〜3で入れたダミーの本文が入って返るか
- private リポジトリで同じ URL を呼ぶと、404 になるか（任意）

⚠️ 撮影が終わったら、検証用リポジトリを **private に変える、または削除する**（ダミーでも、public のまま残しておく必要はありません）

---

## 後片付け

- `gh auth switch --user shahin99991` で、gh のアカウントを元に戻す
- 検証用リポジトリ（`srohoman-bot/github-issue-artifacts-ga-demo`）の削除、または private 化
- Copilot app のセッションのアーカイブ
- ローカルの `~/github-issue-artifacts-ga-demo/.agent-context/` と `/tmp/plan-v2.md` の削除
- Slack のテスト用チャンネルのスレッドの削除（作った場合）

---

## 撮影した画像の一覧

| ファイル名 | 撮影するタイミング | 記事の節 |
| ---------- | ------------------ | -------- |
| `demo-01-add-artifact-menu.png` | 1-1 メニューが開いた状態 | GitHub.com で作ってみる |
| `demo-02-markdown-artifact-panel.png` | 1-2 サイドパネルで開いた状態 | GitHub.com で作ってみる |
| `demo-03-html-source-preview.png` | 1-3 HTML を Source で開いた状態（警告） | HTML artifact は、まず Source で開く |
| `demo-04-version-history.png` | 1-5 履歴パネル | 編集履歴と削除 |
| `demo-05-copilot-app-request.png` | 2-1 依頼を送った直後 | Copilot app に計画を作らせて、Issue に残す |
| `demo-06-plan-attached.png` | 2-2 Issue に plan が増えた状態 | Copilot app に計画を作らせて、Issue に残す |
| `demo-07-gh-version-help.png` | 事前準備 2-1 の `gh --version` と `--help` | gh issue artifact で、取り出す・更新する・戻す |
| `demo-08-gh-list-view-download.png` | 3-3 `list` / `view` / `download` | gh issue artifact で、取り出す・更新する・戻す |
| `demo-09-restore-version.png` | 3-4 復元後に新しいバージョンが増えた状態 | gh issue artifact で、取り出す・更新する・戻す |
| `demo-10-slack-thread-artifact.png`（任意） | 5-1 Slack スレッドが link で付いた状態 | Slack のスレッドを、そのまま Issue に付ける |

---

## 記録表

結果を、そのまま書いてください（ズレたことは、記事の修正ポイントになります）。

| # | 確かめたこと | 期待 | 事前確認 | 結果（✅ / ⚠️ / ❌ と、気づいたこと） |
| - | ------------ | ---- | -------- | -------------------------------------- |
| 1 | `gh` のバージョン | 2.103.0 以降で `artifact` が出る | ✅ WSL に 2.107.0 を導入済み | |
| 2 | Add artifact のメニュー | Add link / Create artifact / Create HTML artifact | ―（画面で確認） | |
| 3 | Markdown の作成、全画面表示 | サイドパネルで開く。全画面ボタンがある | ―（画面で確認） | |
| 4 | HTML の Source / Preview | Source で開く。Preview で警告。スクリプトが動くか | ―（画面で確認） | |
| 5 | リンクの作成 | Artifacts に並ぶ | ―（画面で確認） | |
| 6 | 編集履歴、Web での復元 | 履歴は見られる。Web に復元ボタンはない | ―（画面で確認） | |
| 7 | 並べ替え、削除の警告文 | ドラッグ・Move。削除は元に戻せない旨の警告 | ―（画面で確認） | |
| 8 | Copilot app で Issue から開始 | Plan モードで依頼できる | ―（画面で確認） | |
| 9 | plan が自動で添付される | Issue に添付される。種類と所要時間も記録 | ―（画面で確認） | |
| 10 | Copilot app で HTML artifact | 作成・編集・表示できる | ―（画面で確認） | |
| 11 | `gh issue artifact create` | `#名前`、`--type plan`、括弧が取り除かれる、日本語名 | ✅ 括弧は除去、日本語名 OK、`--type plan` は `plan` で作成 | |
| 12 | `list` / `view` | `--json`、`--type`、`--json body --jq .body` | ✅ 出力形式を確認 | |
| 13 | `download` | `<番号>-<名前>` で保存される | ✅ `3-notes-draft.md` の形式 | |
| 14 | `edit --restore-version` | 新しいバージョンとして増える | ✅ バージョン 2 → 3 | |
| 15 | 別の Copilot app セッションが artifact を読めるか | 未確定 | ―（画面で確認） | |
| 16 | Copilot に割り当てたセッションが artifact を読めるか | 未確定（preview では読めない報告あり） | ―（画面で確認） | |
| 17 | Slack スレッドが artifact になるか | link で付く（Limited rollout） | ―（画面で確認） | |
| 18 | 認証なしの GET（public） | 200 で JSON が返る | ✅ 認証なしで 200 | |

---

## 記事の文言を確認する箇所

結果によって、記事の次の箇所を直します。

| 記録表 | 記事の該当箇所 | 直し方 |
| ------ | -------------- | ------ |
| #1 | 「gh は 2.103.0 以降」、`gh` の注意書き | 手元の gh のバージョンが違っていたら、数字を直す |
| #3 | 「GA で、全画面表示も使えるようになりました」 | 全画面ボタンが見つからなければ、文を弱める |
| #4 | 「HTML artifact は、まず Source で開く」 | Preview 内でスクリプトが動くか動かないかを、一文足す |
| #6、#7 | 「編集履歴と削除」 | 警告文の実際の文言と、復元ボタンの有無を反映する |
| #9 | 「Copilot app に計画を作らせて、Issue に残す」 | 添付までの時間・種類（Plan か generic か）を反映する |
| #10 | 「preview から GA で増えたもの」の表 | HTML artifact が使えなかったら、その旨を書く |
| #11 | `create` の注意（括弧・日本語の名前・`#名前` と `--name` の併用不可） | 事前確認で記事に反映済み。画面で Plan の表示が通常と違うかだけ追記 |
| #15、#16 | 「実装を渡すときの落とし穴」、まとめの4つ目 | **読めた／読めなかった**を、断定で書き直す |
| #17 | Slack の節 | 使えなかったら、画像の行を消して「手元では確認できていません」と書く |
| #18 | 「REST API でも読み書きできる」の「誰でも読めます」 | 事前確認で記事に反映済み。Issue #3 で再確認して、結果が違えば直す |

あわせて、記事の先頭にある「:::note warn」の次の2文を、実際の確認範囲に合わせて直します。

- 「**スクリーンショットがある部分は手元の画面**で、画像がない部分は公式ドキュメントや Community の投稿が根拠です」
- TL;DR の表「調べて・試して分かったこと」の各行（✅ / ⚠️ を、記録表の結果に合わせる）

---

## 公開前チェックリスト

- [ ] 記録表を、18項目すべて埋めた
- [ ] 「記事の文言を確認する箇所」の表を見て、記事を直した
- [ ] `demo-01`〜`demo-09` を `./images/` に保存した（`demo-10` は任意）
- [ ] 撮れなかった画像の行を、記事から消した
- [ ] スクリーンショットに、アカウント名・メールアドレス・トークンが写っていない
- [ ] 検証用リポジトリの内容は、すべてダミーだった（撮影後に private 化、または削除した）
- [ ] gh のアカウントを shahin99991 に戻した
- [ ] 図解3枚（`img-00`〜`img-02`）の日本語に、誤字がない
- [ ] 画像を GitHub に push して、raw URL が開ける
- [ ] [Gh-CUG #09](https://gh-cug.connpass.com/event/412534/) の日時・内容が最新か、connpass で確認した
- [ ] 記事の最後の「宣伝」に、2つ目のイベントを入れるか決めた（現状は、直近の開催予定が確認できた1件のみ）
- [ ] frontmatter の `ignorePublish: true` を `false` にした
- [ ] Advent Calendar の11日目に登録した
