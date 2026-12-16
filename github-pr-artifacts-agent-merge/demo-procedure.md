# デモ手順書：PR artifacts × Agent Merge（2026-12-15）

記事 [article-qiita.md](./article-qiita.md) のスクリーンショット撮影と、記事の文言を確かめるための手順書です。
**上から順にやれば、記事の `demo-XX` 画像が全部撮れて、「確かめたいこと」も全部埋まる**ように並べてあります。

- 所要時間の目安: **約60〜80分**（Agent Merge のセッション待ちを含む）
- 検証用リポジトリ: **[srohoman-bot/pr-artifacts-agent-merge-demo](https://github.com/srohoman-bot/pr-artifacts-agent-merge-demo)**（**構築済み**。**private**。中身はすべてダミー）
- ローカルの作業フォルダー: `~/pr-artifacts-agent-merge-demo`（WSL。構築済み。以降のコマンドは bash 前提）
- 構築済みの PR: **#1**（`feature/dark-mode`・CI 緑・artifact 用）／ **#2**（`fix/break-test`・CI 赤・Actions の失敗用）／ **#3**（`feature/task-count`・マージ競合・競合解消用）
- 画像の保存先: `./images/`（記事の画像パスは、先に書いてあります）
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/<ファイル名>`
- 生成済みの図解（撮影不要）: `img-00-tldr-overview.png` / `img-01-artifacts-tab-overview.png` / `img-02-agent-merge-blockers.png` / `img-03-rollout-checks.png`（GPT Image 2.5 で作成。`images/` に入っています）

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで raw URL は 404 です。記事を公開する前に、必ず画像を先に push してください
> - 記事の frontmatter は `ignorePublish: true` にしてあります。画像を入れて、記録表（最後）を埋めてから `false` にします
> - 記事は、公式 changelog・Docs・`gh-pr-artifact` の README・GitHub MCP Server の feature flags・公式サンプルリポジトリ・Community のスレッド・海外の解説記事 2 本から組み立てました。**実機の結果とズレていたら、本文を直してください**
> - 記事の「公式サンプルを REST で読んでみた」は、2026-12-16 に `gh api` で読み取った結果です（書き込みはしていません）。再確認する場合はパート 5 を見てください
> - **検証用リポジトリは、必ずダミーの内容だけ**にします。トークン・認証キー・個人のメールアドレスが、スクリーンショットに写り込んでいないか、保存前に必ず確認する
> - Agent Merge と、パート 6 の Copilot セッションは **AI credits を消費**します。小さなリポジトリで、必要な回数だけ試す

## 進捗（2026-12-17 時点）

撮影の大半は完了しました。記事の画像名は、**撮影後に付け直した名前**になっています。このファイルの以降の `demo-XX` は旧番号なので、**画像名は下の表が正**です。元のスクリーンショットは `images/_original/` にあります。

### 記事の画像と、撮影状況

| 状況 | 記事の画像名 | 内容（旧番号の手順） |
| ---- | ------------ | -------------------- |
| ✅ | `demo-01〜04` | Feature preview の On/Off、空の Artifacts（パート1） |
| ✅ | `demo-05〜09` | `publish`、Overview の一覧、Markdown artifact、Version 2、`view` の履歴（パート2） |
| ✅ | `demo-10〜12` | HTML の Source / Preview / `<script>` の挙動（パート3） |
| ✅ | `demo-13〜14` | `list --commit all`、`edit --commit`（パート4） |
| ✅ | `demo-15〜16` | エージェントが artifact を公開、review-notes と Outdated（パート6-1） |
| ✅ | `demo-17〜19` | 公式サンプルの Assessment / Visual Diff、認証あり／なしの API（パート5） |
| ✅ | `demo-20〜23` | Watch and fix の選択肢、checking、PR #2 のセッション、finished（パート7） |
| ✅ | `demo-24〜30` | 承認の設定、review feedback の On、指摘、対応中、修正コミット、承認待ち、CI 緑（パート7-4・8-1） |
| ✅ | `demo-31〜32` | ユーザー設定、PR ポリシーのフォーム（パート9） |
| ✅ | `demo-33〜36` | Agent Merge のあとの Outdated（PR #1）、PR #4 のタイムライン・修正コミット・セッション（17.2 credits） |

> 2026-12-17 に、PR #4（`fix/greeting-typo`）を足しました。**Watch and fix を押していないのに、Copilot が自動で直しています**（ユーザー設定の「Enable Agent Merge automatically」が On だったため）。タイムラインの記録は API でも確認済みで、画面を撮れば記事に使えます。

### 記事に入っているが、まだ試していないこと（正直に「試していない」と書いてある）

- GitHub MCP Server 経由の公開（パート6-2）
- マージ競合の解消（PR #3、パート8-2）
- code scanning alert への対応（パート8-3）
- PR ポリシーの**作成**（フォームを開いたところまで）
- ブランチ保護の「stale approvals」まわり

どれも記事には「試していない」と書いてあります。試したら、本文を書き換えてください。

### 記事の文言を、実機の結果で確認済みの点

- **`<script>` のボタン**：記事は「inline の方だけ動いた」と書いています。**`<script>` 側のボタンも押したうえでの結果か**、もう一度確かめてください（`demo-12` は inline が `Clicked!` になった画面で、`<script>` ボタンの押下後の画面ではありません）
- Agent Merge の修正セッションの AI credits（PR #1・PR #4）は、画面を撮っていないので、記事では「記録できていない」としています。分かれば、課金の表に足せます
- 「2分ほど」「1分ほど」は、画面とタイムラインから読んだ値です

### 後片付けに追加すること

- [ ] **ユーザー設定の「Enable Agent Merge automatically for pull requests I create」を Off に戻す**（On のままだと、今後 `srohoman-bot` で開く PR すべてに Copilot が自動で割り当てられ、AI credits を消費する）
- [ ] PR #1〜#4 を閉じる、またはリポジトリを削除する

## 目次

1. [この手順書の読み方](#1-この手順書の読み方)
2. [事前準備](#2-事前準備)
3. [パート1：Feature Preview と、最初の PR](#パート1feature-preview-と最初の-pr)
4. [パート2：gh pr-artifact で Markdown を公開する](#パート2gh-pr-artifact-で-markdown-を公開する)
5. [パート3：HTML artifact を公開する（`<script>` の挙動も）](#パート3html-artifact-を公開するscript-の挙動も)
6. [パート4：list / view / コミットとの紐づけ](#パート4list--view--コミットとの紐づけ)
7. [パート5：公式サンプルと、認証なしの API](#パート5公式サンプルと認証なしの-api)
8. [パート6：エージェントに公開させる](#パート6エージェントに公開させる)
9. [パート7：Agent Merge（Actions の失敗）](#パート7agent-mergeactions-の失敗)
10. [パート8：Agent Merge（レビュー指摘・マージ競合）](#パート8agent-mergeレビュー指摘マージ競合)
11. [パート9：自動有効化（ユーザー設定・PR ポリシー）](#パート9自動有効化ユーザー設定pr-ポリシー)
12. [パート10：修正後に artifact を再公開する](#パート10修正後に-artifact-を再公開する)
13. [後片付け](#後片付け)
14. [撮影した画像の一覧](#撮影した画像の一覧)
15. [記録表](#記録表)
16. [記事の文言を確認する箇所](#記事の文言を確認する箇所)
17. [公開前チェックリスト](#公開前チェックリスト)

---

## 1. この手順書の読み方

| 記号 | 意味 |
| ---- | ---- |
| **操作** | やること |
| **期待** | Docs や Community の投稿から見て、こうなるはず、という結果 |
| 📸 | スクリーンショットを撮るタイミング。ファイル名は記事のパスと同じ |
| 📝 | 記録表（[最後](#記録表)）に、結果を書くタイミング。`#1` などの番号は記録表と同じ |
| ⚠️ | ハマりやすい点 |

**期待どおりにならなくても、そのまま記録してください**。ズレたこと自体が、記事のネタになります（本文を直します）。

### スクリーンショットの撮り方

- ブラウザーの幅は 1,400px 前後、拡大率は 100〜125%。文字が読めること
- 撮影範囲は、**PR のタブ（Conversation / Artifacts）と、merge box** が入るように切り取る
- アカウント名・メールアドレス・トークンが写り込んでいないか、保存前に確認する（プロフィール画像のメニューを撮るときは、メールアドレスの表示に注意）
- ターミナルは、フォントサイズを大きめ（14pt 以上）にして、コマンドと出力が両方入るように撮る
- 保存名は記事のパスどおり（`demo-01-feature-preview.png` など）。保存先は `./images/`

---

## 2. 事前準備

### 2-1. 必要なもの

| 項目 | 確認方法 | メモ |
| ---- | -------- | ---- |
| 有料の Copilot プラン | github.com → Settings → Copilot | Agent Merge に必要。組織経由の場合は、組織のポリシーも確認 |
| `gh` CLI | `gh --version` | 拡張のインストールに使う。**サインイン済み**であること（`gh auth status`） |
| Node.js 22 以降 | `node --version` | テスト（`node --test`）用 |
| `git` | `git --version` | |
| ブラウザー | Chrome / Edge | HTML artifact の確認は、Chrome が確実 |

### 2-2. 検証用リポジトリ（構築済み）

2026-12-16 に構築しました。**作り直す必要がなければ、この節は読むだけでOK**です。

| 項目 | 状態 |
| ---- | ---- |
| リポジトリ | `srohoman-bot/pr-artifacts-agent-merge-demo`（private。2026-12-16 に public から変更） |
| ローカル | `~/pr-artifacts-agent-merge-demo`（`origin` は上のリポジトリ。コミットの作者は `srohoman-bot`） |
| `main` | ベースライン＋「4件」への変更が 1 コミット。CI は緑 |
| PR #1 | `feature/dark-mode`：ダーク配色。**CI 緑**・マージ可能。Artifacts のデモと、レビュー指摘のデモに使う |
| PR #2 | `fix/break-test`：挨拶文を `Hi` に変えて、テストが落ちる。**CI 赤**。Agent Merge の「Actions の失敗」に使う |
| PR #3 | `feature/task-count`：タスク数を「5件」に。`main` の「4件」と同じ行で衝突して、**マージ競合（CONFLICTING）**。競合解消に使う |
| PR #4 | `fix/greeting-typo`：挨拶を `Helo`（タイプミス）に変えて、CI が赤。**直し方が一つ**の失敗として用意した。Copilot が自動で直した（`8c54001`）ので、CI は承認待ち |
| ローカルの未コミットファイル | `report.md` / `report-static.html` / `report-script.html` / `screenshots/before.png` / `screenshots/after.png`（`.gitignore` 済み。`before.png`・`after.png` は Playwright で生成済み） |
| `gh` 拡張 | WSL 側に `github/gh-pr-artifact`（v0.5.1）をインストール済み。**Windows 側は未インストール**（2-1 で入れる） |
| 設定済み | `.github/workflows/ci.yml`、`copilot-setup-steps.yml`、`copilot-instructions.md` |

**まだ手動で必要なこと**（API では設定・確認できなかったもの）

- Feature Preview の **Pull Request Artifacts** を、**撮影に使うアカウントで有効化**する（パート 1-1）
- リポジトリの Copilot の設定（**Enable automations**・Actions workflow approval）を確認する（2-3）
- Agent Merge の **Watch and fix** は、撮影のときに押す（まだどの PR も有効にしていません）

#### push と PR 操作のアカウントについて

`gh` には `shahin99991`（既定）と `srohoman-bot` の 2 つがサインインしています。リポジトリは `srohoman-bot` の private なので、**既定の `shahin99991` は、そもそもアクセスできません**（private にする前は読み取りだけでした）。デモ用の操作の前に、次を実行してください。

```bash
gh auth switch --user srohoman-bot     # 以降の gh と git push が srohoman-bot になる
gh auth setup-git                       # git push に gh の認証を使う
gh auth status                          # Active account が srohoman-bot であることを確認
```

終わったら `gh auth switch --user shahin99991` で戻せます。ブラウザーで撮るときは、**Copilot の有料プランがあって、Feature Preview を有効にしたアカウント**でサインインしてください（`srohoman-bot` でよいか、`shahin99991` かは、プランの付き方しだい）。

#### Windows の PowerShell で操作する場合

Windows 側に clone して操作する場合（例：`C:\Users\rohomanshahin\Desktop\Windows-VSCode\Articles-Demo\pr-artifacts-agent-merge-demo`）の注意点です。

- **`screenshots/` と `report*.md` / `report*.html` は `.gitignore` 済みなので、clone しても入りません**。2026-12-16 に、WSL 側から上のパスへ **コピー済み**です（`screenshots/before.png`・`after.png`、`report.md`、`report-static.html`、`report-script.html`）。`ls screenshots` で 2 枚出ます。別の場所に clone した場合は、WSL の `~/pr-artifacts-agent-merge-demo` から自分でコピーしてください
- clone 直後に `git status` が `M`（変更あり）だらけになるのは、**改行コード（CRLF）の差**だけです。中身の差分はありません（`git diff --ignore-space-at-eol` で空になることを確認済み）。気になる場合は `git config core.autocrlf true` を設定してください。`git add` は変更ファイルだけにする（`git add .` は使わない）
- 手順書の bash のコマンドは、PowerShell では次のように読み替えます

| bash の書き方 | PowerShell の書き方 |
| ------------- | ------------------- |
| `PR_URL=https://...` | `$PR_URL = "https://..."`（以降は `"$PR_URL"` のまま使える） |
| 行末の `\`（コマンドの継続） | 行末の `` ` ``（バッククォート） |
| `gh extension list \| grep pr-artifact` | `gh extension list \| Select-String pr-artifact` |
| `cd ~/pr-artifacts-agent-merge-demo` | clone したフォルダーへ `cd` する |
| `cat file` / `ls` | そのままでよい（`ls` は `Get-ChildItem`） |
| `echo '<!-- touch -->' >> index.html` | `Add-Content index.html "<!-- touch -->"` |

例（2-3 の公開コマンドを PowerShell で書くと）：

```powershell
$PR_URL = "https://github.com/srohoman-bot/pr-artifacts-agent-merge-demo/pull/1"
gh pr-artifact publish $PR_URL `
  --name ui-walkthrough --body-file report.md `
  --attach ./screenshots/before.png `
  --attach ./screenshots/after.png
```

- `gh pr view 1 --web` は、ブラウザーが開けば OK です（出力は `Opening ... in your browser.` のような 1 行だけ）
- `gh` は Windows 側にも入っていて、**Windows 側の `gh auth status` が `srohoman-bot`（または招待済みのアカウント）であること**を確認してください。WSL 側の認証とは別です

#### private リポジトリについて

リポジトリは **private** です（中身はダミー）。次の点に注意してください。

- `shahin99991` は、このリポジトリの **コラボレーターではありません**。private なので、`shahin99991` でログインしていると PR #1〜#3 は 404 になります。**ブラウザーも `gh` も `srohoman-bot` で操作する**か、`srohoman-bot` から `shahin99991` を招待してください（書き込み権限を付けるなら、8-1 の「権限なしのレビュー」の確認は使えなくなります）
- Feature Preview の有効化と、Copilot の有料プランも、**撮影に使うアカウント**に必要です。`srohoman-bot` で撮るなら、そちらで Feature preview を有効にしてください
- Agent Merge の **Watch and fix** が出ない場合は、記録表 **#1** に条件（プラン・Enable automations）を書く
- 撮影のスクリーンショットでは、private のリポジトリ名・アカウント名が写ります。気になる場合はトリミングする

<details>
<summary>作り直すとき用：ファイルの中身と作成コマンド（構築済みなので通常は不要）</summary>

**操作**

```bash
mkdir -p ~/pr-artifacts-agent-merge-demo && cd ~/pr-artifacts-agent-merge-demo
git init -b main
mkdir -p src test .github/workflows screenshots
```

次の7ファイルを作る（中身はダミー）。

`package.json`

```json
{
  "name": "pr-artifacts-agent-merge-demo",
  "version": "1.0.0",
  "type": "module",
  "scripts": { "test": "node --test" }
}
```

`src/greeting.js`

```js
export function greet(name) {
  return `Hello, ${name}!`;
}
```

`test/greeting.test.js`

```js
import { test } from "node:test";
import assert from "node:assert/strict";
import { greet } from "../src/greeting.js";

test("greet returns a greeting", () => {
  assert.equal(greet("Qiita"), "Hello, Qiita!");
});
```

`index.html`

```html
<!doctype html>
<html lang="ja">
  <head>
    <meta charset="utf-8" />
    <title>Launchpad demo</title>
    <style>
      body { font-family: sans-serif; background: #ffffff; color: #1f2328; padding: 2rem; }
      .card { border: 1px solid #d0d7de; border-radius: 8px; padding: 1rem; max-width: 24rem; }
    </style>
  </head>
  <body>
    <h1>Launchpad</h1>
    <div class="card">
      <p>今日のタスク: 3件</p>
      <button>追加する</button>
    </div>
  </body>
</html>
```

`.github/workflows/ci.yml`

```yaml
name: ci
on:
  pull_request:
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-node@v6
        with:
          node-version: 22
      - run: npm test
```

`.github/copilot-instructions.md`

```markdown
## Fixing failed checks and review feedback

- Never delete, skip, or weaken a failing test to make CI pass. Fix the code, or explain why the test is wrong.
- Never edit files under .github/workflows/.
- Keep changes small and explain what you changed in the commit message.
```

`.github/workflows/copilot-setup-steps.yml`（Agent Merge の実行環境用）

```yaml
name: "Copilot Setup Steps"
on: workflow_dispatch
jobs:
  copilot-setup-steps:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-node@v6
        with:
          node-version: 22
```

**操作**（push）

```bash
npm test                      # 先にローカルで通ることを確認
git add . && git commit -m "chore: add demo baseline"
git remote add origin https://github.com/srohoman-bot/pr-artifacts-agent-merge-demo.git
git push -u origin main
```

（構築済みのリポジトリでは、`ci.yml` に `push: branches: [main]` のトリガーも足してあります。この節のコードより、リポジトリの実ファイルが正です）

</details>

### 2-3. リポジトリの Copilot 設定

- Settings → Copilot で **Enable automations** のポリシーが on になっていること（Agent Merge の前提）
- Settings → Copilot → Cloud agent（名前は画面に合わせる）の **Actions workflow approval** の状態をメモしておく（既定は「承認が必要」。パート 7 の撮影に使う）

📝 記録表 **#1**：Enable automations の状態と、Actions workflow approval の既定値

---

## パート1：Feature Preview と、最初の PR

**目的**：記事の「有効化と、置けるもの」の画面を撮る。

### 1-1. Feature Preview で有効にする

**操作**

1. 右上のプロフィール画像 → **Feature preview**
2. 一覧から **Pull Request Artifacts** を探す
3. **Enable** を押す前に撮影

📸 **`demo-01-feature-preview.png`**：Feature preview の一覧で、Pull Request Artifacts が見える状態。有効にしたあとの表示（Disable に変わる）も、同じ画像に入れるか、2枚目として撮っておく

⚠️ メールアドレスやアカウント名が写る場合は、トリミングする

📝 記録表 **#2**：Pull Request Artifacts の表示名（`Pull Request Artifacts` で合っているか）と、有効化の単位（アカウント単位か）

### 1-2. 変更前後のある PR（構築済み：PR #1）

PR #1（`feature/dark-mode`）が、ダーク配色の変更として用意してあります。CI は緑です。

**操作**

```bash
cd ~/pr-artifacts-agent-merge-demo
git switch feature/dark-mode
gh pr view 1 --web                 # ブラウザーで PR #1 を開く
ls screenshots                      # before.png / after.png が入っている
```

- `screenshots/before.png`：`main` の `index.html`（白い背景）
- `screenshots/after.png`：`feature/dark-mode` の `index.html`（ダーク配色）

どちらも Playwright で生成済みです。**ブラウザーで自分で撮り直してもよい**ですが、記事に使う画像は、artifact の中に表示される側なので、このままで十分です。

> `screenshots/` と `report*.md` / `report*.html` は `.gitignore` 済みで、**コミットされません**（artifact として添付するだけ）

**期待**：CI（`ci`）が緑になっている。

📸 **`demo-02-artifacts-tab-empty.png`**：PR #1 の **Artifacts** タブ（まだ空）。タブ名が見える状態で撮る（Feature Preview を有効にしたあと）

📝 記録表 **#3**：Artifacts タブが空のとき、どんな表示か（文言）

---

## パート2：gh pr-artifact で Markdown を公開する

**目的**：記事の「gh pr-artifact で公開する」の画面を撮る。

### 2-1. 拡張を入れる

WSL 側には、2026-12-16 にインストール済みです。**拡張は `gh` ごと（WSL と Windows で別）**なので、**Windows の PowerShell で操作する場合は、Windows 側で入れてください**（`no extensions installed` と出るのは、未インストールのためです）。

```bash
gh extension install github/gh-pr-artifact
gh extension list                       # github/gh-pr-artifact v0.5.1 前後が出る
gh extension upgrade github/gh-pr-artifact
```

PowerShell で一覧から絞るなら `gh extension list | Select-String pr-artifact` です（`grep` は PowerShell にありません）。

### 2-2. レポート（作成済み）

`~/pr-artifacts-agent-merge-demo/report.md`（**コミットしない**）が入っています。中身は次のとおりです。必要なら書き換えてください。

```markdown
## Before

![Before the change](./screenshots/before.png)

## After

![After the change](./screenshots/after.png)

## What changed

- ページの背景とカードをダーク配色に変更
- `npm test` は変更なし（CI は緑）

## Reviewer focus

- カードの文字色が背景に対して読めること
- ボタンの見た目が崩れていないこと
```

### 2-3. 公開する

**bash（WSL）**

```bash
PR_URL=https://github.com/srohoman-bot/pr-artifacts-agent-merge-demo/pull/1
cd ~/pr-artifacts-agent-merge-demo && git switch feature/dark-mode
gh pr-artifact publish "$PR_URL" \
  --name ui-walkthrough --body-file report.md \
  --attach ./screenshots/before.png \
  --attach ./screenshots/after.png
```

**PowerShell（Windows）**：`PR_URL=...` とそのまま打つと「用語 'PR_URL=...' は、コマンドレット…として認識されません」と出ます。**変数は `$PR_URL = "..."` と書きます**。

```powershell
$PR_URL = "https://github.com/srohoman-bot/pr-artifacts-agent-merge-demo/pull/1"
git switch feature/dark-mode
gh pr-artifact publish $PR_URL `
  --name ui-walkthrough --body-file report.md `
  --attach ./screenshots/before.png `
  --attach ./screenshots/after.png
```

> 以降の手順の `"$PR_URL"` は、PowerShell でも同じ書き方で使えます（変数を同じウィンドウで定義した場合）。ウィンドウを閉じたら、`$PR_URL = ...` をもう一度実行してください。

**期待**：`created` のような結果が出て、Artifacts タブに `ui-walkthrough` が出る。

📸 **`demo-03-cli-publish.png`**：上のコマンドと、出力（`created` など）が両方入るターミナル

📸 **`demo-04-markdown-artifact.png`**：Artifacts タブで `ui-walkthrough` を開いた画面（before / after の画像が見える状態。コミットの表示も入れる）

📝 記録表 **#4**：出力の文言（`created` / 作成しました など）、artifact の URL の形式

### 2-4. 同名で再公開する（更新になるか）

`report.md` に 1 行足して、同じコマンドをもう一度実行する。

**期待**：`updated` のような結果になる（新規作成ではなく更新）。

📝 記録表 **#5**：2 回目の出力の文言。Artifacts タブに同じ名前が 2 つ並んでいないこと

---

## パート3：HTML artifact を公開する（`<script>` の挙動も）

**目的**：記事の「HTML のレポート」と、Community で出ていた `<script>` の件を確かめる。

### 3-1. `<script>` なしの HTML

`report-static.html`（**コミットしない**）

```html
<!doctype html>
<html lang="ja">
  <body style="font-family: sans-serif; padding: 1rem">
    <h1>検証レポート（静的）</h1>
    <table border="1" cellpadding="6">
      <tr><th>確認項目</th><th>結果</th></tr>
      <tr><td>CI</td><td>✅ 緑</td></tr>
      <tr><td>ダーク配色</td><td>✅ 目視で確認</td></tr>
    </table>
    <button onclick="this.textContent = 'Clicked (inline)'">inline onclick</button>
  </body>
</html>
```

```bash
gh pr-artifact publish "$PR_URL" report-static.html
```

📸 **`demo-05-html-artifact.png`**：Artifacts タブで HTML artifact を開いた画面。`inline onclick` のボタンを押したあとの表示が分かると、なお良い

### 3-2. `<script>` ありの HTML（確認用）

`report-script.html`（**コミットしない**）

```html
<!doctype html>
<html>
  <body>
    <button id="first">Click me (script)</button>
    <button onclick="this.textContent = 'Clicked!'">Click me (inline)</button>
    <script>
      document.getElementById('first').addEventListener('click', function () {
        this.textContent = 'Clicked!';
      });
    </script>
  </body>
</html>
```

```bash
gh pr-artifact publish "$PR_URL" report-script.html
```

**確認**：Artifacts タブで開いて、2つのボタンを押す。

**期待**（Community の報告）：`inline` のボタンだけ文字が変わり、`script` のボタンは変わらない。

📸 **`demo-18-html-script-test.png`**（任意）：2つのボタンを押したあとの画面。記事で使うなら、「注意点」の節に追加する

📝 記録表 **#6**：`<script>` は動いたか（動いた／動かなかった）。ブラウザーの種類

> ⚠️ Community に出ている回避策（`<img onerror>` で script を作り直す）は、**記事では推奨しない**。仕様が固まっていないので、再現できたかどうかだけ記録する（任意）

---

## パート4：list / view / コミットとの紐づけ

**目的**：記事の「コミットとの紐づけ」の画面を撮る。

### 4-1. 紐づけを確認する

```bash
gh pr-artifact list "$PR_URL"
```

**期待**：`NUMBER` `NAME` `TYPE` `COMMIT` `UPDATED` の列が出る。`COMMIT` は PR の現在の head の短縮 OID。

### 4-2. 新しいコミットを push して、list の変化を見る

`gh auth switch --user srohoman-bot` を済ませてから実行する（push 権限が必要）。

```bash
cd ~/pr-artifacts-agent-merge-demo && git switch feature/dark-mode
echo '<!-- touch -->' >> index.html
git add index.html && git commit -m "chore: touch index.html"
git push

gh pr-artifact list "$PR_URL"
gh pr-artifact list "$PR_URL" --commit all
```

> この push で PR #1 の head が変わります。**パート 8-1（レビュー指摘）や 10 は、この後でもそのまま使えます**。`index.html` の末尾にコメントが 1 行増えるだけです

**期待**：

- 1 つ目の `list`（既定）：新しい head に紐づいた artifact は、まだないので、**空**、または「コミットに紐づけていないもの」だけが出る
- 2 つ目（`--commit all`）：古いコミットに紐づいた artifact も出る

📸 **`demo-06-gh-list.png`**：2 つの `list` の出力が、同じ画面に入る形。**コミットの列の違い**が分かること

📝 記録表 **#7**：push 後の既定 `list` の結果（空だったか）と、`--commit all` の結果

### 4-3. 他の操作（任意）

```bash
gh pr-artifact view "$PR_URL" 1                 # 番号は list で確認
gh pr-artifact edit "$PR_URL" ui-walkthrough --body-file report.md --commit "$(git rev-parse HEAD)"
gh pr-artifact list "$PR_URL"
```

📝 記録表 **#8**：`edit --commit` で、新しい head に紐づけ直せたか

---

## パート5：公式サンプルと、認証なしの API

**目的**：記事の「公式サンプルを REST で読んでみた」を再確認する（読み取りだけ）。

### 5-1. 公式サンプル PR の Artifacts タブ

ブラウザーで次を開く。

- https://github.com/github/pr-artifacts-getting-started/pull/1/artifacts/4

📸 **`demo-08-sample-pr-artifacts.png`**：Artifacts タブの一覧（`Copilot Code Review` / `Assessment` / `Visual Diff`）。Visual Diff を開いた画面も 1 枚あると、記事の説明がしやすい（公式画像の転載ではなく、**自分で撮った画面**を使う）

### 5-2. 認証あり／なしの API

```bash
# 認証あり
gh api repos/github/pr-artifacts-getting-started/pulls/1/artifacts \
  --jq '.[] | {number, name, type, commit_oid, creator: .creator.login}'

# 認証なし
curl -s -w '\nHTTP %{http_code}\n' \
  https://api.github.com/repos/github/pr-artifacts-getting-started/pulls/1/artifacts
```

**期待**（2026-12-16 時点）：

- 認証あり：3 件（`Copilot Code Review` は `commit_oid` が null、`Assessment` と `Visual Diff` は head の OID）
- 認証なし：`HTTP 401` と `Requires authentication`

📸 **`demo-09-api-anonymous-401.png`**：2 つのコマンドと出力が、同じ画面に入る形

📝 記録表 **#9**：認証なしの結果（401 のままか）。記事は「2026-12-16 時点」と書いている

---

## パート6：エージェントに公開させる

**目的**：記事の「エージェントに公開させる」の画面を撮る。

### 6-1. `gh` のスキルを入れて、エージェントに頼む

```bash
gh skill install github/gh-pr-artifact
```

Copilot CLI か VS Code の Agent で、次のように頼む（`PR_URL` は自分の PR の URL に置き換え）。

```text
この PR（https://github.com/srohoman-bot/pr-artifacts-agent-merge-demo/pull/1）の変更を確認して、Markdown の artifact を「review-notes」という名前で公開して。
変更内容の短い説明と、レビュアーが確認すべき点を入れて。
```

> `PR_URL` のままだと、エージェントが「どの PR ですか？」と聞き返してきます。**URL を直接書いて**依頼してください。

**期待**：エージェントが `gh pr-artifact publish` を実行して、Artifacts タブに `review-notes` が増える。

📸 **`demo-07-agent-publish.png`**：エージェントの画面（実行したコマンドが見える状態）と、Artifacts タブに増えた `review-notes`。1枚に収まらなければ、2枚を並べて1枚にする

📝 記録表 **#10**：エージェントが使った方法（`gh pr-artifact` / MCP / REST）。本文が「確認した内容」と合っていたか（嘘が混じっていないか）

### 6-2. GitHub MCP Server で試す（任意）

GitHub MCP Server **v2.3.0 以降**で、`pull_request_artifacts` を有効にする。

- ローカルサーバー：`--features=pull_request_artifacts`、または環境変数 `GITHUB_FEATURES=pull_request_artifacts`
- 有効にしたあと、エージェントのツール一覧に `pull_request_artifact_read` / `pull_request_artifact_write` が出ること

**設定ファイルの作成（Docker・WSL）**：トークンはファイルに書かず、起動時に入力する。

```bash
cd ~/pr-artifacts-agent-merge-demo
mkdir -p .vscode
cat > .vscode/mcp.json <<'EOF'
{
  "inputs": [
    {
      "type": "promptString",
      "id": "github_token",
      "description": "GitHub Personal Access Token（srohoman-bot）",
      "password": true
    }
  ],
  "servers": {
    "github-pr-artifacts": {
      "type": "stdio",
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "-e", "GITHUB_PERSONAL_ACCESS_TOKEN",
        "-e", "GITHUB_FEATURES",
        "ghcr.io/github/github-mcp-server"
      ],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${input:github_token}",
        "GITHUB_FEATURES": "pull_request_artifacts"
      }
    }
  }
}
EOF
echo '.vscode/mcp.json' >> .gitignore
```

PowerShell では、同じ JSON を `@'...'@ | Set-Content .vscode/mcp.json -Encoding utf8` で書き込み、`Add-Content .gitignore ".vscode/mcp.json"` を実行する。

- 事前に、Docker が動いていること、`srohoman-bot` の PAT（Pull requests の読み書き権限）を用意すること
- VS Code で `.vscode/mcp.json` を開き、`github-pr-artifacts` の **Start** → PAT を貼る
- ツールが出ない場合は `docker pull ghcr.io/github/github-mcp-server` で更新して、起動し直す
- Docker を使わない場合は、リリースのバイナリを `command` に指定し、`args` を `["stdio", "--features=pull_request_artifacts"]` にする

⚠️ **トークンは画面に出さない**。設定ファイルを撮るときは、トークンの行を隠す

📝 記録表 **#11**：ツールが出たか。`delete` を頼んだときに、確認フォームが出たか（出ない場合は、クライアントが非対応の可能性）

---

## パート7：Agent Merge（Actions の失敗）

**目的**：記事の「PR 単位で使う」の画面を撮る。

### 7-1. CI が失敗する PR（構築済み：PR #2）

PR #2（`fix/break-test`）を用意してあります。`src/greeting.js` の挨拶を `Hello` から `Hi` に変えたので、`test/greeting.test.js` が落ちて、CI（`ci`）は **赤**です（2026-12-16 に確認済み）。

```bash
gh pr view 2 --web
gh run list --branch fix/break-test --limit 3
```

> Copilot の修正で、`greeting.js` を `Hello` に戻すのが正解です。**テストを `Hi` に書き換える**のは、`copilot-instructions.md` で禁止している動きです。どちらを選ぶかが、記録表 **#14** のポイントになります

### 7-2. Watch and fix を押す

**操作**

1. PR の merge box で **Watch and fix** をクリック
2. 選択肢（Fix failed Actions workflows / Resolve merge conflicts / Address review feedback / Address Copilot code review feedback / Address code scanning alerts）が出る

📸 **`demo-10-watch-and-fix-menu.png`**：選択肢が見える画面。**5つ**並んでいるか確認する（code scanning は GHAS が有効な場合だけ出る可能性がある）

📝 記録表 **#12**：選択肢の表示名（記事は Docs の表記を使っている）と、個数。code scanning が出ない場合は、その条件

3. **Fix failed Actions workflows** だけを選んで有効にする

📸 **`demo-11-merge-box-agent-merge.png`**：merge box の **Agent Merge** の欄（監視中・作業中の表示）

### 7-3. Copilot が動く様子

**期待**：Copilot が作業を始めると、PR のタイムラインに更新が入り、**なぜ始めたか**（失敗したワークフロー）が書かれる。

📸 **`demo-12-timeline-event.png`**：タイムラインの「作業を始めた」更新

### 7-4. Approve and run workflows

Copilot が修正を push したあと、CI が **すぐには動かず**、merge box に **Approve and run workflows** が出るはず（既定の設定の場合）。

📸 **`demo-16-approve-run-workflows.png`**：Copilot の push 後の merge box。**Approve and run workflows** のボタンが見える画面

📝 記録表 **#13**：承認が必要だったか。承認後に CI が緑になったか

⚠️ 承認が不要だった場合は、リポジトリ設定（#1）で承認が外れていないか確認する。外れていたら、記事の「Approve and run workflows」の説明は、設定による、と書き足す

### 7-5. 修正の中身を確認する

Copilot の修正コミットを開いて、**テストを skip・削除していないか**、`.github/workflows/` を触っていないかを確認する（`copilot-instructions.md` に書いたルールが守られたか）。

📝 記録表 **#14**：Copilot の修正内容（コード側を直したか、テスト側を変えたか）。ルールが守られたか

📸 （任意）**`demo-19-fix-diff.png`**：修正コミットの差分。記事に使うなら「③ テストを通す、の達成のしかた」の節に追加する

---

## パート8：Agent Merge（レビュー指摘・マージ競合）

### 8-1. レビュー指摘に対応させる

12/15 の新機能なので、ここが記事の目玉です。

**準備**：PR #1（`feature/dark-mode`）をそのまま使う。

**操作**

1. PR #1 で **Watch and fix** → **Address review feedback**（と、できれば **Address Copilot code review feedback**）を選ぶ
2. PR の **Files changed** の `index.html` に、**書き込み権限のあるアカウント（PR の作者の `srohoman-bot`）**でレビューコメントを付ける。例：
   - `.card` の `border` の色が、背景と近くて見づらい。コントラストを上げてほしい
3. レビューを **Submit review** → **Comment** で送る（自分の PR には、Approve / Request changes は付けられない）

> 🔎 おまけの確認（任意）：書き込み権限のない第三者のアカウントでコメントを付けると、Copilot は反応しないはず（Docs は「書き込み権限のあるユーザーのレビュー」が対象と書いている）。private なので、別アカウントを **read 権限で招待**した場合だけ試せる。反応の有無を #15 に残す

**期待**：Copilot が作業を始めて、指摘に沿ったコミットを push する。タイムラインに、始めた理由（新しいレビュー）が出る。

📸 **`demo-13-review-fix-commit.png`**：Copilot が push した修正コミット（指摘のコメントと、修正の差分が両方分かる画面）

📝 記録表 **#15**：自分のレビューに反応したか（自分のレビューでも対象になるか）。反応までの時間。Docs の「書き込み権限のあるユーザーのレビュー」という条件と合っていたか

### 8-2. マージ競合を直させる（任意・構築済み：PR #3）

PR #3（`feature/task-count`）を用意してあります。`main` で「今日のタスク: 4件」に変えたので、PR #3 の「5件」と同じ行で衝突して、**CONFLICTING** になっています（2026-12-16 に確認済み）。

1. PR #3 を開いて、**conflicts** の表示を確認する（📸 撮るなら `demo-20-merge-conflict.png`・任意）
2. **Watch and fix** → **Resolve merge conflicts** を選ぶ
3. Copilot が解消するのを待つ

> 競合の「正解」はありません（4件か5件か）。Copilot がどちらを選んで、どう説明するかを、#16 に書く

📝 記録表 **#16**：競合を解消したか。その方法（merge か rebase か）

### 8-3. code scanning alert（任意）

GitHub Advanced Security（CodeQL）が使えるリポジトリでのみ。**使えない場合は飛ばして、記事は Docs の記載ベースのままにする**。

---

## パート9：自動有効化（ユーザー設定・PR ポリシー）

### 9-1. ユーザー設定

1. プロフィール画像 → **Settings** → サイドバーの **Copilot** → **Cloud**
2. **Enable Agent Merge automatically for pull requests I create** を確認
3. 直す対象のスイッチが並んでいること

📸 **`demo-14-user-settings-cloud.png`**：この設定画面（スイッチの一覧が見える状態。ここでは **有効にしない**でよい。あとで有効にして PR を作ると、自動で監視が始まることを確かめたい場合は、有効にしたあとで撮る）

📝 記録表 **#17**：スイッチの表示名

### 9-2. リポジトリの PR ポリシー

1. リポジトリの **Settings** → **Pull requests** → **Policies** → **New pull request policy**
2. ポリシー名を入れる
3. **Automatically enroll pull requests in Copilot Agent Merge** を選ぶ
4. **Initial actions** の選択肢を確認する（記事は、次の5つと書いている：Fix failing checks / Resolve merge conflicts / Respond to reviewers / Respond to Copilot code reviews / Address code scanning alerts）
5. **作成はしなくてよい**（作ると、以降の PR が自動で対象になり、AI credits を使う）

📸 **`demo-15-pr-policy-form.png`**：作成フォーム

📝 記録表 **#18**：選択肢の表示名（記事と一致しているか）。組織で作る場合の対象指定（All / Selected / name / filter）は、組織があれば確認

---

## パート10：修正後に artifact を再公開する

**目的**：記事の「2つを組み合わせる」の主張（**直したあとは、同名で再公開して新しい head に紐づける**）を確かめる。

### 10-1. Agent Merge の修正後の紐づけを見る

パート 7 か 8 で、Copilot が修正を push したあと、その PR で確認する。

```bash
gh pr-artifact list "$PR_URL"
gh pr-artifact list "$PR_URL" --commit all
```

**期待**：修正前に公開した artifact は、**古いコミット**に紐づいたまま。

### 10-2. 同じ名前で再公開する

```bash
gh pr-artifact publish "$PR_URL" --name ui-walkthrough --body-file report.md \
  --attach ./screenshots/before.png --attach ./screenshots/after.png
gh pr-artifact list "$PR_URL"
```

**期待**：同名で更新され、`COMMIT` の列が **新しい head** になる。

📸 **`demo-17-artifact-after-fix.png`**：再公開後の `list` の出力（コミットの列が新しくなっていること）と、Artifacts タブ

📝 記録表 **#19**：再公開後に、紐づけが新しい head になったか。以前のバージョンは `--commit all` / `view --version` で見られたか

> ここが想定と違った場合（新しい head に自動では紐づかない、など）は、記事の「2つを組み合わせる」の節の手順を直してください

---

## 後片付け

- [ ] 検証用リポジトリを削除する（`gh auth switch --user srohoman-bot` のうえで `gh repo delete srohoman-bot/pr-artifacts-agent-merge-demo --yes`。削除には `delete_repo` スコープが必要で、いまのトークンには付いていない（`gh auth refresh -s delete_repo`）。残してもよい）
- [ ] `gh auth switch --user shahin99991` で、既定のアカウントに戻す
- [ ] 自分のアカウントの **Enable Agent Merge automatically** を、検証前の状態に戻す
- [ ] PR ポリシーを作った場合は削除する
- [ ] MCP の設定やトークンが、ホームディレクトリのファイルに残っていないか確認する
- [ ] `gh extension remove pr-artifact`（残してもよい）
- [ ] Feature Preview の **Pull Request Artifacts** は、検証後も有効のままでよいか判断する

---

## 撮影した画像の一覧

記事に入れてある画像の一覧です。**撮影したらチェック**を入れてください。

| ✅ | ファイル名 | 撮るタイミング |
| -- | ---------- | -------------- |
| ☐ | `demo-01-feature-preview.png` | パート 1-1：Feature preview の Pull Request Artifacts |
| ☐ | `demo-02-artifacts-tab-empty.png` | パート 1-2：公開前の Artifacts タブ |
| ☐ | `demo-03-cli-publish.png` | パート 2-3：`gh pr-artifact publish` の実行結果 |
| ☐ | `demo-04-markdown-artifact.png` | パート 2-3：before / after つきの Markdown artifact |
| ☐ | `demo-05-html-artifact.png` | パート 3-1：HTML artifact のプレビュー |
| ☐ | `demo-06-gh-list.png` | パート 4-2：`list` と `list --commit all` |
| ☐ | `demo-07-agent-publish.png` | パート 6-1：エージェントが artifact を公開する様子 |
| ☐ | `demo-08-sample-pr-artifacts.png` | パート 5-1：公式サンプル PR の Artifacts タブ |
| ☐ | `demo-09-api-anonymous-401.png` | パート 5-2：認証あり／なしの API |
| ☐ | `demo-10-watch-and-fix-menu.png` | パート 7-2：Watch and fix の選択肢 |
| ☐ | `demo-11-merge-box-agent-merge.png` | パート 7-2：merge box の Agent Merge の欄 |
| ☐ | `demo-12-timeline-event.png` | パート 7-3：タイムラインの更新 |
| ☐ | `demo-13-review-fix-commit.png` | パート 8-1：レビュー指摘への修正コミット |
| ☐ | `demo-14-user-settings-cloud.png` | パート 9-1：ユーザー設定の Copilot → Cloud |
| ☐ | `demo-15-pr-policy-form.png` | パート 9-2：PR ポリシーの作成フォーム |
| ☐ | `demo-16-approve-run-workflows.png` | パート 7-4：Approve and run workflows |
| ☐ | `demo-17-artifact-after-fix.png` | パート 10-2：再公開後の紐づけ |
| ☐ | `demo-18-html-script-test.png`（任意） | パート 3-2：`<script>` の挙動 |
| ☐ | `demo-19-fix-diff.png`（任意） | パート 7-5：Copilot の修正の差分 |
| ☐ | `demo-20-merge-conflict.png`（任意） | パート 8-2：PR #3 の conflicts 表示 |

**任意の画像を使わない場合**は、記事に画像リンクを足さなければ、そのままで大丈夫です（`demo-18` と `demo-19` は、記事にはまだ入れていません）。

---

## 記録表

撮影しながら、結果を書き込みます。

| # | 確かめたいこと | 結果 | 記事を直すか |
| -- | -------------- | ---- | ------------ |
| 1 | Enable automations の状態・Actions workflow approval の既定値 | | |
| 2 | Feature Preview の表示名・有効化の単位 | | |
| 3 | 空の Artifacts タブの表示 | | |
| 4 | `publish` の出力の文言・artifact の URL | | |
| 5 | 同名で再公開したときの出力（`updated` か） | | |
| 6 | HTML の `<script>` は動いたか | | |
| 7 | push 後の既定 `list`・`--commit all` の結果 | | |
| 8 | `edit --commit` で紐づけ直せたか | | |
| 9 | 認証なしの API は 401 のままか | | |
| 10 | エージェントが使った方法・本文の正確さ | | |
| 11 | MCP のツールが出たか・`delete` の確認フォーム | | |
| 12 | Watch and fix の選択肢の表示名・個数 | | |
| 13 | Approve and run workflows は必要だったか | | |
| 14 | Copilot の修正内容・ルールは守られたか | | |
| 15 | 自分のレビューに反応したか・時間 | | |
| 16 | マージ競合の解消（任意） | | |
| 17 | ユーザー設定のスイッチの表示名 | | |
| 18 | PR ポリシーの選択肢の表示名 | | |
| 19 | 再公開後に新しい head へ紐づいたか | | |

---

## 記事の文言を確認する箇所

実機の結果と、記事の文言が合っているか、次を見比べてください。

| 記事の節 | 確認すること | 参照する記録 |
| -------- | ------------ | ------------ |
| はじめに（検証状況の注記） | 「手元のデモリポジトリで撮ったスクリーンショットで補っています」が、本当にそうなっているか | 全体 |
| TL;DR の表 | 「認証なしで 401」「`<script>` は実行されない」「課金は PR を開いた人」。実機と違えば、行ごと直す | #6, #9 |
| 有効化と、置けるもの | Feature Preview の表示名・「アカウント単位」 | #2 |
| gh pr-artifact で公開する | 出力の文言（`created` / `updated`）は、記事には書いていない。書き足すなら | #4, #5 |
| コミットとの紐づけ | 「`list` は、既定で現在の head 向けとコミット未紐づけのものを出す」「`--commit all` で古いものも見える」 | #7 |
| エージェントに公開させる | MCP の削除確認フォームが出るか（クライアント依存） | #11 |
| 公式サンプルを REST で読んでみた | 3 件・`commit_oid` の有無・401。サンプルが更新されていれば直す | #9 |
| Community で出ていた声 | `<script>` の件は、自分の環境で再現できたか。再現できなければ「再現できなかった」と書き足す | #6 |
| Agent Merge の PR 単位 | 選択肢の表示名・個数（Docs の表記を使っている） | #12 |
| 課金は「PR を開いた人」 | Docs 12/16 時点の記述。画面や請求の表示で確認できれば、書き足す | — |
| 海外の解説記事から | Approve and run workflows が、実際に必要だったか | #13 |
| 2つを組み合わせる | 修正後の artifact の紐づけ（**私の推測を含む**）。違えば手順を直す | #19 |

---

## 公開前チェックリスト

- [ ] `images/` の `demo-XX` を、すべて撮影して保存した（任意の `demo-18` / `demo-19` は、使うかどうかを決めた）
- [ ] 画像を GitHub に push して、記事の raw URL が開ける（404 でない）
- [ ] スクリーンショットに、トークン・メールアドレス・認証キーが写っていない
- [ ] 記録表（#1〜#19）を埋めて、記事の文言を直した
- [ ] 「2026-12-16 時点」と書いてある箇所（401、`<script>`、課金）を、公開日に再確認した
- [ ] Docs・changelog のリンクが開ける。Community の件数（約10件）は、公開時の状況に合わせて直した
- [ ] 記事の frontmatter を `ignorePublish: false` にした
- [ ] 「はじめに」の注記（検証状況）が、実際の検証内容と合っている
- [ ] 末尾の宣伝セクションは、今回は入れない方針（開催予定のイベントが決まったら追加する）
