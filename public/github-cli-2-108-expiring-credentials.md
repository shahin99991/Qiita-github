---
title: 短命トークンの流れ：GitHub CLI 2.108 の gh auth login を expiring credentials に切り替える
tags:
  - GithubCLI
  - GitHub
  - OAuth
  - Security
  - 認証
private: false
updated_at: '2026-12-22T03:53:05+09:00'
id: 1ad4f0eab64de277d988
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ２１日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の 21 日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

2026年12月16日（UTC）にリリースされた GitHub CLI 2.108.0 で、**`gh auth login` が、期限つきのトークンを標準で要求する**ようになりました。ブラウザーかデバイスコードでログインすると、数時間で切れるアクセストークンと、それを更新するためのリフレッシュトークンのペアが保存されます。切れる前の入れ替えは `gh` が自動でやってくれます。

![ログインで受け取ったアクセストークンとリフレッシュトークンのペアを、gh が期限前に自動で新しいペアへ入れ替える流れ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/img-01-expiring-token-flow.png)

手元の WSL に入っていた `gh` は 2.107.0 でした。2.107 以前に、期限つきを選ばずにログインしたトークンは、そのまま使えますが、期限がありません。公式は「更新して、ログアウトして、ログインし直す」ことを勧めています。

この記事では、その切り替えを手順どおりに追います。あわせて、切り替えたあとにハマりやすいところと、期限つきにしたくないときの逃げ道もまとめます。

対象は、`gh` を普段の端末で使っている人、`gh auth token` の出力を別のツールに渡している人、devcontainer やエージェントから `gh` を呼んでいる人です。

この記事を読むと、次のことができるようになります：

- ✅ 2.108 の `gh auth login` で何が変わったかを説明できる
- ✅ 既存のログインを期限つきトークンに切り替えて、`gh auth status` で確かめられる
- ✅ トークンを使い回すツールや、共有した設定で起きる問題を先に避けられる

:::note warn
この記事は 2026年12月21日時点の情報です。公式の案内（cli/cli の Issue #15361）は、12/21 にも known issue が追記されていて、更新が続いています。表示や挙動は、今後変わる可能性があります。
:::

## 環境・前提条件

| 項目 | 内容 |
| ---- | ---- |
| OS | Windows 上の WSL2（Ubuntu 24.04.4 LTS、aarch64） |
| GitHub CLI | 2.107.0 → 2.108.0 |
| Git | 2.43.0 |
| Git のプロトコル | HTTPS（credential helper は `gh`） |
| 認証情報の保存先 | `~/.config/gh/hosts.yml`（keyring がなく、平文ファイル） |
| ホスト | github.com |

Git が 2.46 より古いのは、あとで触れます。

## 2.108 で変わったこと

まず、変わったところを表にします。出典は、2.108.0 のリリースノートと、cli/cli の Issue #15361 です。

| | 2.107 以前 | 2.108 以降 |
| ---- | ---- | ---- |
| ブラウザー / デバイスフローのログイン | 非期限が標準（`--expiring` で期限つき） | **期限つきが標準** |
| 非期限にしたいとき | 何もしない | `--no-expiring`、または設定 `expiring_credentials` を `disabled` |
| `--expiring` フラグ | 期限つきにする | 非推奨で、何も起きない（`--expiring=false` も同じ） |
| すでに保存されているトークン | — | **変わらない**（自動では切り替わらない） |

2.108.0 の `gh auth login --help` には、次の段落が増えています（実機のヘルプからの抜粋）。`FLAGS` にも、`--no-expiring[=true|false]  Do not request expiring credentials` が増えました。

```text
By default, `gh` requests expiring credentials and refreshes them automatically.
Use `--no-expiring` to prefer a non-expiring token, or set the `expiring_credentials`
configuration to `disabled`. Pass `--no-expiring=false` to override that configuration.
```

設定の初期値は `enabled` です。

```bash
gh config list | grep expiring
```

```text
expiring_credentials=enabled
```

![gh auth login --help に追加された expiring の段落と --no-expiring のフラグ、gh config list で expiring_credentials が enabled になっている画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-03-login-help-and-config.png)

影響を受けないものもあります。`gh auth login --with-token` で渡したトークンと、環境変数 `GH_TOKEN`・`GITHUB_TOKEN`・`GH_ENTERPRISE_TOKEN`・`GITHUB_ENTERPRISE_TOKEN` のトークンです。GitHub Actions で `GH_TOKEN: ${{ github.token }}` を渡している分も、対象外です。

期限つきのトークンが出るホストは、github.com と ghe.com、それに GitHub Enterprise Server 3.23 以降です。3.23 より古い GHES では、警告が出て、これまでどおりのトークンになります。

:::note info
2.108.0 には、セキュリティ修正が 2 件入っています。`gh codespace cp` が `-` で始まる手元のファイル名を `scp` のオプションとして扱う件と、スクリプト拡張のマニフェストで `gh extension upgrade` が別の拡張に向いてしまう件です。リリースノートでも、早めの更新を勧めています。
:::

## 短命トークンの流れ

期限つきのトークンは、ペアで届きます。

- アクセストークン：`gh` がリクエストに使う短命のトークン
- リフレッシュトークン：期限が近づいたときに、新しいペアと交換するためのトークン

GitHub の OAuth の仕様では、アクセストークンは 8 時間、リフレッシュトークンは使わないまま 6 か月で切れます。`gh` 側の説明は「数時間で失効」です。実際の期限は、あとで `gh auth status` に出ます。

入れ替えが起きるのは、`gh` が期限切れ間近のトークンを見つけたときです。`gh auth status` と `gh auth token` は、必要なら更新してから結果を返します。更新したくないときは、どちらにも `--no-refresh` があります。

ここで押さえておきたいのが、**更新のたびにリフレッシュトークンも新しくなり、古いほうはすぐ使えなくなる**ことです（PR #15360 の説明）。`gh` が「交換は済んだけど、保存はまだ」というタイミングで終了すると、手元に残るのは使えないリフレッシュトークンです。そうなると、ログインし直すしかありません。

複数の `gh` が同時に更新しないよう、ロックファイルで順番待ちする仕組みは、期限つきトークンが入った 2.103 からあります。2.108.0 では、そのうえで、この穴を狭める変更が入りました。

- 交換している間は、SIGINT・SIGTERM・SIGHUP を無視する
- 交換のリクエストは、2 分でタイムアウトする
- 別の `gh` が 60 秒以上ロックを持っているとき、いまのアクセストークンがあと 2 分以上使えるなら、更新せずに使い続ける

最初のシグナルを受けると、次の 1 行が stderr に出ます。

```text
! Ignoring interrupts until a token refresh finishes, so the stored credential is not lost.
```

ちなみに、2027年1月5日以降に新しく登録する GitHub App と OAuth app は、期限つきのユーザーアクセストークンだけに対応する、と OAuth の Docs に書かれています。`gh` の標準が変わったのも、この流れの中だと思います。

## 切り替える手順

切り替えは 4 ステップです。その前に、いまの状態を見ておきます。

![gh を更新して、ログアウトして、ログインし直して、gh auth status で確認する 4 ステップ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/img-02-switch-four-steps.png)

### Step 0: いまの状態を見る

```bash
gh --version
gh auth status
```

2.107.0 の `gh auth status` は、こう表示されました。

```text
github.com
  ✓ Logged in to github.com account srohoman-bot (/home/shahin/.config/gh/hosts.yml)
  - Active account: true
  - Git operations protocol: https
  - Token: gho_************************************
  - Token scopes: 'gist', 'project', 'read:org', 'repo', 'workflow'
```

期限に関する行がありません。ここが、切り替えたあとに変わるところです。トークンの保存先が `hosts.yml` なのは、この WSL に keyring がないからです。

![2.107.0 の gh auth status。Expiring token の行がない](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-01-before-status.png)

### Step 1: gh を 2.108.0 にする

入れたときの方法に合わせて更新します。パッケージマネージャーなら、`brew upgrade gh` や `winget upgrade GitHub.cli` です。手元は `~/.local/bin` に置いたバイナリだったので、リリースから落として入れ替えました。

```bash
uname -m   # aarch64 なら linux_arm64、x86_64 なら linux_amd64
gh release download v2.108.0 --repo cli/cli --pattern '*linux_arm64.tar.gz'
tar xzf gh_2.108.0_linux_arm64.tar.gz
install -m 755 gh_2.108.0_linux_arm64/bin/gh ~/.local/bin/gh
gh --version
```

```text
gh version 2.108.0 (2026-12-16)
https://github.com/cli/cli/releases/tag/v2.108.0
```

![gh を 2.108.0 に入れ替えた画面。which -a gh には /usr/bin/gh も出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-02-upgrade-to-2108.png)

:::note info
手元には、apt で入れた古い `gh`（2.45.0）が `/usr/bin/gh` にも残っていました。`which -a gh` で見えます。PATH では `~/.local/bin` が先なので、普段のシェルでは 2.108.0 が動きますが、`sudo` や絶対パス、PATH が違う環境では、古いほうが動きます。期限つきのトークンに対応したのは 2.103 からなので、それより古い `gh` に、更新の仕組みはありません。Git の credential helper は、`!/home/<ユーザー名>/.local/bin/gh …` と絶対パスで書かれていて、2.108.0 を指していました。
:::

### Step 2: ログアウトして、古いトークンを失効させる

```bash
gh auth logout --hostname github.com --user <アカウント名>
```

手元は 2 アカウントでログインしていたので、`--user` で 1 つずつ指定しています。1 つだけなら、`gh auth logout` の対話だけで足ります。実行すると、こう表示されました。

```text
✓ Revoked GitHub CLI OAuth token for srohoman-bot (github.com)
✓ Logged out of github.com account srohoman-bot
✓ Switched active account for github.com to shahin99991
```

3 行目のとおり、active のアカウントをログアウトすると、残っていた別のアカウントが active になります。ログインし直すまで、`gh` はそちらのアカウントで動きます。

![gh auth logout の実行結果。OAuth トークンの revoke と、active アカウントの切り替わり](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-04-logout.png)

2.108.0 のヘルプによると、`gh auth logout` はこう動きます。

- 選んだアカウントの GitHub CLI の OAuth トークンを **revoke（失効）** して、手元の認証情報を消す
- 同じトークンのコピーは、どこにあっても使えなくなる
- 手元の消去のあと、Git の credential helper に保存された github.com の HTTPS 認証情報も消す
- revoke に失敗したときは、手元の認証情報を残して、エラーで終わる
- `--no-revoke` を付けると、通信せずに手元だけ消す

:::note warn
トークンをスクリプトやシークレット、クラウドのコーディングエージェントなどにコピーしていた場合、**ここで止まります**。あとで繋ぎ直す必要があるので、先に心当たりを探しておきましょう。
:::

### Step 3: ログインし直す

```bash
gh auth login --scopes project
```

`--scopes project` は、既定以外のスコープを入れ直すために付けています（下の注記）。プロンプトは、この順で出ました。

1. `Where do you use GitHub?` → `GitHub.com`
2. `How would you like to authenticate GitHub CLI?` → `Login with a web browser`
3. `What is your preferred protocol for Git operations on this host?` → `HTTPS`

そのあと、ワンタイムコードがクリップボードにコピーされて、Enter でブラウザーが開きます。

![gh auth login のプロンプトとワンタイムコード（コードは伏せています）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-05-login-prompts.png)

ブラウザーの承認ページでは、**`wants to access your <アカウント名> account` の名前を確認**します。ブラウザーで別のアカウントにログインしていると、そのアカウントで認証してしまいます。手元の「Existing access」には、`--scopes project` に対応する `Full control of projects` も並んでいました。

![Authorize GitHub CLI の承認ページ。srohoman-bot のアカウントへのアクセスを承認する（IP アドレスと組織名は伏せています）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-06-authorize-page-v2.png)

承認すると、ターミナルに戻ります。

```text
✓ Authentication complete.
- gh config set -h github.com git_protocol https
✓ Configured git protocol
! Authentication credentials saved in plain text
✓ Received expiring refreshable token
✓ Logged in as srohoman-bot
```

`Received expiring refreshable token` が、期限つきのトークンを受け取った印です。`Authentication credentials saved in plain text` は、この WSL に keyring がなくて、`hosts.yml` に保存したという表示です。

![ログインの完了画面。Received expiring refreshable token と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-07-login-received-expiring.png)

:::note info
**`gh` がすでに credential helper になっている**と、期限つきログイン用の警告は出ません。手元は `gh auth setup-git` 済みだったので、HTTPS を選んだあとに、そのままワンタイムコードに進みました。

`gh` がまだ helper でない環境では、HTTPS を選んだあとに、「`gh` が helper でないと、数時間後に Git の操作が失敗し始める」という警告と、3 つの選択肢（`Set up gh as your Git credential helper (recommended)` / `Continue without it` / `Cancel`）が出ます。これは `gh` のソースの文言で、手元では出なかったので、画面は撮れていません。
:::

:::note info
ログインし直すと、新しいトークンに替わります。既定（`repo`・`read:org`・`gist`）以外のスコープは付いていないので、手元は `--scopes project` で入れ直しました。ログイン後のスコープにも `project` が入っています（次の Step）。`workflow` は、`gh` が credential helper のときに、自動で足されます。
:::

### Step 4: 期限つきになったか確認する

```bash
gh auth status
```

期限つきなら、Step 0 になかった行が増えます。手元は、こう表示されました。

```text
  - Expiring token that gh refreshes automatically
  - Token expires: 2026-12-22T02:21:56Z (in about 8 hours)
  - Refresh token expires: 2027-06-21T18:21:56Z (in about 6 months)
```

ログインしたのは日本時間の 12/22 03:21 ごろです。`Token expires` は、そのちょうど 8 時間後の 02:21:56Z（日本時間 11:21）で、`Refresh token expires` は 6 か月後でした。

![切り替え後の gh auth status。Expiring token と、2 つの期限が表示される](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-08-status-expiring.png)

スクリプトで確かめたいときは、JSON でも取れます。

```bash
gh auth status --json hosts \
  --jq '.hosts["github.com"][] | {active, refreshable, tokenExpiresAt, refreshTokenExpiresAt}'
```

切り替えたアカウントは `"refreshable": true` と 2 つの期限が入り、切り替えていないアカウント（`shahin99991`）は、すべて `null` でした。

![gh auth status --json の出力。切り替えたアカウントは refreshable が true で、切り替えていないアカウントは null](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-09-status-json.png)

### Step 5: Git の認証も gh に任せる

HTTPS で Git を使っているなら、ここまでやって切り替えが完了です。`gh` が credential helper になっているかを見ます。

```bash
gh auth setup-git
git config --get-all credential.https://github.com.helper
git --version
```

手元は、こう表示されました。`helper =` で一覧をリセットしてから、`gh` を指定する形なので、`!` が付いた行の前に、空の行が 1 つ出ます。

```text
!/home/<ユーザー名>/.local/bin/gh auth git-credential
git version 2.43.0
```

![gh auth setup-git のあと、github.com の credential helper が gh だけになっている画面。Git は 2.43.0](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-10-git-credential-helper.png)

Git が 2.46 より古いと、`gh` は「トークンをキャッシュしないよう Git に伝える」機能を使えません。キャッシュ系の helper が効いていると、切れたトークンを使い続けることがあります。

手元の Git は 2.43.0 で、2.46 には届いていません。しかも `~/.gitconfig` には、全ホスト向けの `cache --timeout=43200`（12 時間）と `store` があります。アクセストークンの 8 時間より長いので、これが github.com に効いていたら、切れたトークンが返りかねません。

![全ホスト向けの cache と store、github.com 向けの空の helper と gh](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-00-credential-helpers.png)

ただ、github.com 向けの設定は、空の `helper =` で一覧をリセットしてから `gh` だけを指定しています。実際に、どの helper が呼ばれるかを、`GIT_TRACE` で見てみます。

```bash
printf 'protocol=https\nhost=github.com\n\n' \
  | GIT_TRACE=1 GIT_TERMINAL_PROMPT=0 git credential fill 2>&1 >/dev/null \
  | grep run_command
```

トークンは `/dev/null` に捨てているので、画面には出ません。手元は、これだけでした。

```text
trace: run_command: '~/.local/bin/gh auth git-credential get'
```

![GIT_TRACE の結果。呼ばれる helper は gh auth git-credential get だけ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-11-git-trace-helper.png)

`cache` と `store` は呼ばれず、github.com では `gh` だけが動いています。ほかのホスト向けの helper を、いじる必要はありません。

それでも、Git 2.43.0 では、Git の操作のたびに `gh` が警告を出します。

```bash
git ls-remote https://github.com/<オーナー>/<リポジトリ>.git HEAD
```

```text
WARNING: gh: this git version cannot mark the expiring token as non-cacheable; upgrade to git 2.46 or newer, or avoid a credential caching helper, to prevent a stale token being reused
<コミットのハッシュ>    HEAD
```

続けて 2 回実行しても、2 回とも出ました。操作そのものは通ります。消すなら、Git を 2.46 以降に上げます。

![git ls-remote の実行結果。WARNING が出るが、HEAD のハッシュは返る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-12-git-ls-remote-warning.png)

:::note info
`gh auth logout` が消すのは、github.com 向けに設定された helper の認証情報です。上のように `gh` だけに絞っていると、`store` のファイルに昔の github.com 向けの認証情報が残っていても、消えません。切り替えのついでに、中身を見ておくと安心です（`~/.config/git/credentials`。トークンは平文です）。
:::

## 本当に入れ替わるのか

更新が起きるのは、アクセストークンが切れる前後です。手元のトークンは、2026-12-22T02:21:56Z（日本時間 11:21）に切れる予定で、この記事を書いている時点（日本時間 03:30 ごろ）では、まだ更新を見ていません。結果は、確認できたら追記します。

確認の手順だけ、先に書いておきます。更新の記録を残す設定は、**更新が起きる前に**入れておく必要があります。`refresh_log_path` に、ログを置くディレクトリを渡します。

```bash
gh config set refresh_log_path ~/.config/gh
```

ログは JSON Lines で、更新の各段階（`start`・`exchange`・`persist`・`end` など）が 1 行ずつ残ります。`gh` のソースのコメントによると、トークンもアカウント名も入りません。

アクセストークンが切れたあとに、`gh auth status` を実行します。

```bash
gh auth status
cat ~/.config/gh/refresh.log
```

`gh` のソースを読むと、更新が走ったときは、状態の表示に `Token refreshed just now` の行が付き、`refresh.log` に交換の記録が残るはずです。

## 気をつけたいこと

### トークンを 1 回コピーして使い回さない

いちばん踏みやすいのが、ここです。`gh auth token` の出力を、環境変数やシークレットに保存して使い回すと、アクセストークンが切れた時点で使えなくなります。

```bash
# NG：シェルの起動時に 1 回だけ取り出して、使い回す
export GH_TOKEN="$(gh auth token)"

# OK：必要になったときに取り出す
curl -s -H "Authorization: Bearer $(gh auth token)" https://api.github.com/user
```

`GH_TOKEN` に入れたトークンは、`gh` が更新してくれません（2.103.0 のリリースノート）。使うたびに `gh auth token` を呼ぶのが公式の勧めで、それが難しいツールなら、期限なしのトークンを使うのが逃げ道です。

![1 回コピーして使い回す例と、必要なたびに取り出す例の比較（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/img-03-copy-once-vs-ask-each-time.png)

### gh を途中で kill しない

タイムアウトつきで `gh` を呼ぶスクリプトやエージェントは、要注意です。更新は数秒かかることがあって、そこで kill されると、先ほどの「交換だけ済んで保存されていない」状態になります。2.108.0 は一部のシグナルを無視してくれますが、公式は「短いタイムアウトで kill しない。待つのをやめても、`gh` は終わらせる」ことを勧めています。

:::note warn
SIGKILL は OS の仕様で無視できません。エージェントに `gh` を任せているなら、タイムアウトの長さも見直したいところです。
:::

### 設定ディレクトリを共有しない

リフレッシュトークンは更新のたびに入れ替わるので、`~/.config/gh` を複数のマシンやコンテナーに**コピーして**使うと、最初に更新した 1 台だけが生き残ります。ほかは、使えないリフレッシュトークンが残ります。devcontainer に設定をマウントしている人は、ここが引っかかりやすいです。マシンごとに別々にログインするか、その環境だけ非期限にします。

### 書き込めない環境で使わない

更新したトークンを保存するには、`gh` の設定ディレクトリと state ディレクトリ、それに keyring（`--insecure-storage` で入っていなければ）に書き込める必要があります。書き込みを止めるサンドボックスだと、「更新できない / 保存できない」という警告が出ます。サンドボックスの外で実行するか、書き込みを許可します。

## 期限つきにしたくないとき

標準のまま使って、困ったところだけ外すのが、いちばん楽だと思います。外し方は次のとおりです。

| こういうとき | 使うもの |
| ------------ | -------- |
| 普通の個人端末 | 何もしない（標準のまま） |
| 今回だけ非期限で入りたい | `gh auth login --no-expiring` |
| ずっと非期限にしたい | `gh config set expiring_credentials disabled` |
| 設定は `disabled` で、今回だけ期限つき | `gh auth login --no-expiring=false` |
| ログイン済みのトークンの種類だけ変えたい | `gh auth refresh --expiring` / `--expiring=false` |
| CI / GitHub Actions | `GH_TOKEN: ${{ github.token }}`（影響なし） |
| 個人用アクセストークンを渡したい | `gh auth login --with-token` / `GH_TOKEN`（影響なし） |

`gh auth refresh` は、フラグがなければ「いまのトークンの種類」のままです。期限つきのトークンは期限つきのまま、非期限は非期限のままで、`expiring_credentials` の設定は `gh auth login` にしか効きません。

設定を `disabled` にしても、すぐに確かめられます。手元では、`GH_CONFIG_DIR` に一時ディレクトリを指定して、本番の設定を書き換えないようにして試しました。

```bash
gh config set expiring_credentials disabled
gh config list | grep expiring
```

```text
expiring_credentials=disabled
```

![expiring_credentials を disabled にして、gh config list で確認した画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/demo-13-no-expiring-opt-out.png)

:::note info
非期限のトークンは、漏れたら失効させるまで使われ続けます。期限つきは、漏れても数時間で使えなくなる。その差が、この変更の目的です（公式 Docs）。
:::

## トラブルシューティング

### Q: ログインの数時間後に、`git push` や `git pull` が失敗する

**A**: Git が、期限切れのトークンのコピーを使い続けています。`gh` を credential helper にします。

```bash
gh auth setup-git
```

Git Credential Manager や macOS の keychain helper など、別の helper に古いコピーが残っているなら、github.com 分を消します。

```bash
printf 'protocol=https\nhost=github.com\n\n' | git credential reject
```

### Q: Git の操作のたびに `WARNING: gh: this git version cannot mark the expiring token as non-cacheable` と出る

**A**: Git が 2.46 より古いと、`gh` は、期限つきのトークンを「キャッシュしないで」と Git に伝えられません。そのための警告です。Git を 2.46 以降に上げると、消えます。上げられないなら、github.com 向けの credential helper から、`cache` などのキャッシュ系を外しておきます。手元は、github.com 向けを `gh` だけにしていて、`cache` と `store` は呼ばれていませんでした（Step 5）。

### Q: `gh` に「もう一度ログインして」と言われる

**A**: `gh auth login` で新しいトークンを受け取ります。起きる原因は、公式 Issue に 3 つ挙がっています。

- 更新の最中に `gh` が kill された（エージェントなどの短いタイムアウト）
- 長く使わず、リフレッシュトークン自体が切れた
- 同じ認証情報が別の場所で先に更新された（設定の共有）

### Q: ログイン時に「Git の操作が失敗し始める」と警告される（`gh` は helper のはず）

**A**: Issue #15361 に、known issue として追記されています（#15390 で追跡中）。Git の設定で、`gh` を絶対パスの `!` なしで書いていると、`gh` が自分の helper だと認識できません。Git の動作自体には影響しません。警告を避けるには、`!` を付けます。

```gitconfig
[credential "https://github.com"]
    helper =
    helper = !/usr/bin/gh auth git-credential
```

### Q: GitHub Enterprise Server なのに、期限つきにならない

**A**: 期限つきのトークンは、GHES 3.23 以降の対応です。それより古いサーバーでは、`gh` が警告を出して、これまでどおりのトークンでログインします。

## まとめ

この記事で確認したことをまとめます。

- 2.108.0 から、`gh auth login`（ブラウザー / デバイスフロー）は期限つきトークンが標準になった
- ログイン済みのトークンは自動では変わらない。切り替えは「更新 → `gh auth logout` → `gh auth login` → `gh auth status`」の 4 ステップ
- 手元では、ログインの 8 時間後に `Token expires`、6 か月後に `Refresh token expires` が出た。Git 2.43.0 では、Git の操作のたびに WARNING が出た
- 気をつけるのは、トークンの使い回し、更新中の kill、設定ディレクトリの共有、書き込めない環境の 4 つ
- 外したいときは、`--no-expiring` か `expiring_credentials=disabled`

実際の更新（8 時間後）は、まだ見ていません。確認できたら、この記事に追記します。

まず試すなら、`gh auth status` で、いまのトークンに `Expiring token` の行があるかを見るところからです。ないなら、`gh` を更新して、ログインし直してみてください。

皆さんも、体調に気を付けて、年末を乗り切りましょう！

## 参考

- [GitHub CLI v2.108.0 リリースノート](https://github.com/cli/cli/releases/tag/v2.108.0)
- [Expiring tokens are becoming the default for gh auth login（cli/cli Issue #15361）](https://github.com/cli/cli/issues/15361)
- [Authenticating with GitHub CLI（GitHub Docs）](https://docs.github.com/en/github-cli/github-cli/authenticating-with-github-cli)
- [Authorizing OAuth apps：Expiring access tokens（GitHub Docs）](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps#expiring-access-tokens)
- [Default to expiring login tokens（cli/cli PR #15108）](https://github.com/cli/cli/pull/15108)
- [Protect token refresh against hung and interrupted exchanges（cli/cli PR #15360）](https://github.com/cli/cli/pull/15360)
- [GitHub CLI v2.103.0 リリースノート](https://github.com/cli/cli/releases/tag/v2.103.0)
- [gh auth login（GitHub CLI マニュアル）](https://cli.github.com/manual/gh_auth_login)
