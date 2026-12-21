# デモ手順書：GitHub CLI 2.108 の期限つきトークン（2026-12-21 記事）

記事 [article-qiita.md](./article-qiita.md) の検証と、スクリーンショット撮影のための手順書です。
**上から順にやれば、記事の `demo-XX` 画像が全部撮れて、「確かめたいこと」も全部埋まる**ように並べてあります。

> ✅ **撮影は、8 時間後のパート 8 を除いて完了しました（2026-12-22 03:30）。** 画像は `images/demo-00〜13` に、わかりやすい名前で入れてあります（この手順書の撮影順の `demo-XX` とは、番号が違う箇所があります。下の「[撮影した画像の一覧](#撮影した画像の一覧)」が正です）。未マスクの元画像は `images/_original/` にあり、`.gitignore` 済みです（**push しない**）。以降は、再検証と、パート 8 の記録のために残しています。

- 所要時間の目安: **約 30 分** ＋ **8 時間以上の待ち時間**（パート 8 の更新ログ）
- 作業場所: **WSL（Ubuntu 24.04、aarch64）のターミナル**。以降のコマンドは bash 前提
- 画像の保存先: `./images/`
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-cli-2-108-expiring-credentials/images/<ファイル名>`
- 生成済みの図解（撮影不要、GPT Image 2.5 で作成）: `img-01-expiring-token-flow.png` / `img-02-switch-four-steps.png` / `img-03-copy-once-vs-ask-each-time.png`

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで、raw URL は 404 です。記事を公開する前に、必ず画像を先に push してください
> - 記事の frontmatter は `ignorePublish: true` にしてあります。パート 8 の結果を追記するか、その節を外してから `false` にします
> - ログインを伴う出力は、**実機で確認して、記事に反映済み**です（記録表を参照）。パート 8（8 時間後の更新）だけ、記事に「追記します」と書いてあります
> - **この手順書は `gh auth logout` を実行します。** トークンを revoke するので、**そのトークンを使っているものは全部止まります**（パート 0 で洗い出します）

## 目次

1. [この手順書の読み方](#1-この手順書の読み方)
2. [事前準備（パート 0）](#2-事前準備パート-0)
3. [パート 1：2.107.0 の状態を撮る](#パート-12107-の状態を撮る)
4. [パート 2：2.108.0 に更新する](#パート-22108-に更新する)
5. [パート 3：ログアウトする](#パート-3ログアウトする)
6. [パート 4：ログインし直す](#パート-4ログインし直す)
7. [パート 5：期限つきになったか確認する](#パート-5期限つきになったか確認する)
8. [パート 6：Git の認証を確認する](#パート-6git-の認証を確認する)
9. [パート 7：期限つきを外す設定を撮る](#パート-7期限つきを外す設定を撮る)
10. [パート 8：8 時間後に更新ログを撮る](#パート-88-時間後に更新ログを撮る)
11. [後片付け](#後片付け)
12. [撮影した画像の一覧](#撮影した画像の一覧)
13. [記録表](#記録表)
14. [記事の文言を確認する箇所](#記事の文言を確認する箇所)
15. [公開前チェックリスト](#公開前チェックリスト)

---

## 1. この手順書の読み方

| 記号 | 意味 |
| ---- | ---- |
| **操作** | やること |
| **期待** | ドキュメントやソースから見て、こうなるはず、という結果 |
| 📸 | スクリーンショットを撮るタイミング。ファイル名は記事のパスと同じ |
| 📝 | 記録表（[最後](#記録表)）に、結果を書くタイミング。`#1` などの番号は記録表と同じ |
| ⚠️ | ハマりやすい点 |

**期待どおりにならなくても、そのまま記録してください**。ズレたこと自体が、記事のネタになります（本文を直します）。

### スクリーンショットの撮り方

- ターミナルのフォントは大きめ（14pt 以上）。コマンドと出力が、両方入るようにする
- `gh auth status` は、トークンを `gho_****` のように伏せて表示します。**`--show-token` は付けない**（付けると、トークンがそのまま写る）
- ログイン時のデバイスコード（`XXXX-XXXX`）は、使い捨てですが、念のため塗りつぶす
- アカウント名とパスの `/home/<ユーザー名>/` は、写っても構いません。メールアドレスと、`~/.config/gh/hosts.yml` の中身は、**写さない**
- 保存名は、記事のパスどおり（`demo-01-before-status.png` など）。保存先は `./images/`

---

## 2. 事前準備（パート 0）

### 2-0. 止まるものを洗い出す 📝 #1

`gh auth logout` は、トークンを revoke します。次のものが、そのトークンを使っていないか見ます。

```bash
# 環境変数に、トークンが入っていないか（名前だけ表示。値は出さない）
env | grep -oE '^(GH|GITHUB)_[A-Z_]*TOKEN' || echo "なし"

# シェルの設定に、gh auth token を書いていないか
grep -n "gh auth token" ~/.bashrc ~/.profile ~/.bash_profile ~/.zshrc 2>/dev/null || echo "なし"

# credential helper の一覧（gh 以外が混ざっていないか）
git config --show-origin --get-all credential.helper
git config --show-origin --get-all credential.https://github.com.helper
```

- 見つかったら、**今回の撮影が終わるまで、そのツールを使わない**か、ログイン後に繋ぎ直す準備をする
- **エージェントやエディターの拡張機能が `gh` を呼ぶ操作も、撮影中は控える**（切り替えの最中に更新が走ると、保存が壊れるおそれがあります）

#### 実行した結果（2026-12-22）

| 確認 | 結果 | 判断 |
| ---- | ---- | ---- |
| 環境変数の `*TOKEN` | なし | OK |
| シェル設定の `gh auth token` | なし | OK |
| `credential.helper`（全ホスト向け） | `cache --timeout=43200` / `store --file ~/.config/git/credentials` | github.com には効かないはず（次の行） |
| `credential.https://github.com.helper` | 空の `helper =` のあと `!…/gh auth git-credential` | `gh` だけに絞られている |
| `GIT_TRACE` で呼ばれる helper | `gh auth git-credential get` のみ | **cache / store は呼ばれない** |
| `~/.config/git/credentials` の github.com 行 | 1 行（`shahin99991` のもの。トークンは平文） | ⚠️ 下の注意 |

- **全ホスト向けの `cache` / `store` があっても、進めて大丈夫です。** github.com 向けの設定が、一覧をリセットして `gh` だけを指定しています。`cache` が 12 時間（8 時間のアクセストークンより長い）なので、効いていたら危ないところでした。記事の Step 5 に、この確認を入れてあります
- ⚠️ **`store` のファイルに、昔の github.com の認証情報が 1 行残っています。** 上のとおり github.com では使われませんが、`gh auth logout` の掃除の対象にもなりません。切り替えとは別に、中身（どんなトークンか）を見て、要らなければ消してください。**撮影の画面には、写さない**

次のコマンドで、トークンを伏せて、ユーザー名だけ見られます。

```bash
sed -E 's#(://[^:@/]+:)[^@]*@#\1****@#' ~/.config/git/credentials | grep github.com
```

### 2-1. どのアカウントで切り替えるか決める 📝 #1

手元の WSL は、2 アカウントでログイン済みです（`gh auth status` で確認）。

| アカウント | 状態 | スコープ |
| ---------- | ---- | -------- |
| `srohoman-bot` | active | `gist` / `project` / `read:org` / `repo` / `workflow` |
| `shahin99991` | inactive | `gist` / `read:org` / `repo` / `workflow` |

- 記事の Step 2 は `gh auth logout --hostname github.com --user <アカウント名>` です。**撮影するアカウントを 1 つ決めて**、そのアカウントだけ切り替えます
- ⚠️ **`project` スコープは、ログインし直すと外れます**（ログインの既定のスコープは `repo` / `read:org` / `gist` と、credential helper を選んだときの `workflow`）。`srohoman-bot` を切り替えるなら、`gh auth login --scopes project` で入れ直すか、あとで `gh auth refresh --scopes project` を実行します

### 2-2. 分離して撮る案（本番の gh を止めたくないとき）

本番のログインに触れずに撮るなら、設定ディレクトリを分けます。WSL は keyring がないので、`hosts.yml` が別になるだけで、完全に分かれます。

```bash
export GH_CONFIG_DIR="$HOME/gh-demo-config"
mkdir -p "$GH_CONFIG_DIR"
```

- 以降のコマンドは、そのまま同じです。`gh auth status` に出るパスだけ、`~/gh-demo-config/hosts.yml` になります
- パート 1（2.107 の状態）は、本番の設定で撮る必要があります。**分離案を使うなら、パート 1 を先に撮ってから `export` します**
- ⚠️ 分離した設定で `gh auth logout` すると、**分離側のトークンだけ**が revoke されるはずです（ログインごとに別のトークンが発行される、という前提。**未検証**）。パート 3 のあとに、本番側の `gh auth status` が生きているか、`GH_CONFIG_DIR` を外して確かめてください
- 終わったら `unset GH_CONFIG_DIR` と、`rm -rf ~/gh-demo-config`（[後片付け](#後片付け)）

> 本番を切り替える場合は、この節を飛ばして、パート 1 に進みます。

---

## パート 1：2.107.0 の状態を撮る

**操作**

```bash
gh --version
gh auth status
```

**期待**: `gh version 2.107.0 (2026-12-10)`。`gh auth status` に `Expiring token that gh refreshes automatically` の行が**ない**（Token と Token scopes だけ）。

📸 **demo-01-before-status.png**

- `gh --version` と `gh auth status` の両方が入るように、1 枚で撮る
- 2 アカウント分が出るので、記事の本文（`srohoman-bot` の 1 アカウント分の抜粋）と食い違うなら、撮影するアカウントに合わせて**本文の抜粋を直す**
- トークンが `gho_****` と伏せられていることを確認してから保存

📝 #2

---

## パート 2：2.108.0 に更新する

**操作**

```bash
uname -m                 # aarch64 なら linux_arm64、x86_64 なら linux_amd64
which -a gh              # ~/.local/bin/gh 以外が先に見えていないか
cd "$(mktemp -d)"
gh release download v2.108.0 --repo cli/cli --pattern '*linux_arm64.tar.gz'
tar xzf gh_2.108.0_linux_arm64.tar.gz
install -m 755 gh_2.108.0_linux_arm64/bin/gh ~/.local/bin/gh
hash -r
gh --version
```

**期待**: `gh version 2.108.0 (2026-12-16)`。

⚠️ `which -a gh` に別の `gh`（`/usr/bin/gh` など）が出ます。**手元は、`~/.local/bin/gh`（今回入れ替える 2.108.0）、`/usr/bin/gh`（apt の 2.45.0、`/bin/gh` は同じファイルへのリンク）の順でした**（2026-12-22）。PATH の先頭は `~/.local/bin` なので、ふだんは 2.108.0 が動きます。

- 古い 2.45.0 を **ログイン後に実行しない**（`gh auth login` / `gh auth refresh` / `gh auth logout` は、特に危ない。期限つきの認証情報を、古い `gh` が壊す可能性があります。**未検証**）
- `sudo gh` や、絶対パス（`/usr/bin/gh`）で呼ぶものがないかだけ、頭に入れておく
- 気になるなら、あとで `sudo apt remove gh` で消す（今回の撮影には、必須ではない）

次に、ヘルプと設定の初期値を見ます。

```bash
gh --version
gh auth login --help | grep -A2 "requests expiring"
gh auth login --help | grep -e "--no-expiring\["
```

**期待**（2.108.0 の実機で確認済み）: バージョンのあと、`By default, \`gh\` requests expiring credentials…` の 3 行と、`--no-expiring[=true|false]  Do not request expiring credentials` の 1 行。

📸 **demo-02-upgrade-to-2108.png**（インストール）と **demo-03-login-help-and-config.png**（ヘルプと設定）

- 上の 3 コマンドの出力が、1 枚に入るように撮る（記事の引用は、この 3 行です）
- 撮影済みの `grep -n -B1 -A3 -i "expiring"` の画面でも、文言は確認できています（記録表 #3）。ただ、使用例まで写って賑やかなので、撮り直しを勧めます

```bash
gh config list | grep expiring
```

**期待**: `expiring_credentials=enabled`（本番の設定で、何も変えていなければ）

📸 **demo-03-login-help-and-config.png**（上と同じ画像に、設定の行も入れた）

📝 #3 #4

---

## パート 3：ログアウトする

⚠️ **ここから、止まるものが出ます。** パート 0 を確認済みか、もう一度見てください。

**今回は `srohoman-bot`（active のアカウント）を切り替えます。**

**操作**

```bash
gh auth logout --hostname github.com --user srohoman-bot
```

⚠️ `srohoman-bot` は active なので、ログアウトすると、active が `shahin99991` に移る可能性があります（`shahin99991` が残っているため）。ログアウトのあとに `gh auth status` で確認します。

**期待**

- 確認のプロンプトが出る場合は、`Yes`
- `Logged out of github.com account <アカウント名>` のような完了メッセージ
- revoke の結果の表示（2.108.0 のヘルプでは、「OAuth トークンを revoke する」とあります）
- 続けて `gh auth status` を実行すると、このアカウントが一覧から消えている

📸 **demo-04-logout.png**

- `gh auth logout` の実行結果が、全部入るように撮る
- 出力の文言が、記事の説明（revoke する、Git の credential helper の認証情報も消す）と合うか、確認する

📝 #5

---

## パート 4：ログインし直す

⚠️ **先に、ブラウザーを `srohoman-bot` でログインした状態にしてください。** デバイスフローは、**ブラウザーで今ログインしているアカウント**に紐づきます。`shahin99991` でログインしたままコードを入力すると、`shahin99991` のトークンが入れ替わってしまいます。シークレットウィンドウか、GitHub のアカウント切り替えで、`srohoman-bot` にします。

**操作**（`project` スコープを入れ直す。`srohoman-bot` は `project` を持っていたため）

```bash
gh auth login --scopes project
```

**期待**: 次の順でプロンプトが出る（ソースの順。**実機でズレていたら、記事を直す**）。

1. `Where do you use GitHub?` → `GitHub.com`
2. `How would you like to authenticate GitHub CLI?` → `Login with a web browser`
3. `What is your preferred protocol for Git operations on this host?` → `HTTPS`
4. 期限つきログイン専用の警告 → `How would you like to proceed?`
   - `Set up gh as your Git credential helper (recommended)`（これを選ぶ）
   - `Continue without it (you manage Git credentials yourself)`
   - `Cancel`

📸 **demo-05-login-prompts.png**（`gh` がすでに helper だと、helper の警告は出ない。手元は出なかった）

- 警告文（`This login requests an expiring token, which gh refreshes automatically. ...`）と、3 つの選択肢が、1 枚に入るように撮る
- **警告文が長いので、ターミナルの幅を広げて**、折り返しを減らす

その後、ブラウザーでデバイスコードを入力します。

- ⚠️ WSL でブラウザーが開かないときは、`https://github.com/login/device` を、Windows 側のブラウザーで開いて、ターミナルに出たコードを入力する（**そのブラウザーも `srohoman-bot` で**）
- `--scopes project` を付けたので、ログイン後のスコープに `project` が入るかも、パート 5 で確認する（記録表 #14）

**期待**: ログインの完了メッセージに、`✓ Received expiring refreshable token` が出る。続けて `✓ Logged in as <アカウント名>`。

📸 **demo-06-authorize-page-v2.png**（ブラウザーの承認ページ。IP アドレスと組織名を伏せる）と **demo-07-login-received-expiring.png**

- デバイスコード（`XXXX-XXXX`）の行は、塗りつぶす
- `Received expiring refreshable token` の行が、はっきり読めるように

📝 #6 #7 #8

**ログインの直後に、更新ログを有効にします**（パート 8 の待ち時間を、無駄にしないため）。

```bash
gh config set refresh_log_path ~/.config/gh
```

---

## パート 5：期限つきになったか確認する

**操作**

```bash
gh auth status
```

**期待**: Step 0（パート 1）になかった行が増える。

```text
  - Expiring token that gh refreshes automatically
  - Token expires: <日時> (in about …)
  - Refresh token expires: <日時> (in about …)
```

- `Token expires` は、**ログインからおよそ 8 時間後**のはず（GitHub Docs: アクセストークンは 8 時間）
- `Refresh token expires` は、**およそ 6 か月後**のはず（使わないまま 6 か月）
- 実際の値が違っていたら、記事の「GitHub の OAuth の仕様では、アクセストークンは 8 時間、…」の一文を、実測に合わせて直す

📸 **demo-08-status-expiring.png**

- `Expiring token ...` と、2 つの期限の行が、全部入るように撮る
- 2 アカウントともログインしているなら、切り替えたほうだけが写るように切り取る

次に、JSON で見ます。

```bash
gh auth status --json hosts \
  --jq '.hosts["github.com"][] | {active, refreshable, tokenExpiresAt, refreshTokenExpiresAt}'
```

**期待**: アカウントごとに 1 行ずつ。切り替えたアカウントは `"refreshable":true` と、2 つの `...ExpiresAt`。切り替えていないアカウントは、`refreshable` と期限が `null` と出る（実機で確認済み）。

📸 **demo-09-status-json.png**

📝 #9 #10 #14

---

## パート 6：Git の認証を確認する

**操作**

```bash
gh auth setup-git
git config --get-all credential.https://github.com.helper
git --version
```

**期待**: `!` つきの `gh auth git-credential` の行が出る（手元は、`!/home/shahin/.local/bin/gh auth git-credential`）。その前に、空の値の行が 1 つ付く。

次に、**どの helper が呼ばれるか**を見ます。手元の `~/.gitconfig` には、全ホスト向けの `cache --timeout=43200` と `store` があるので、github.com で `gh` だけが呼ばれることを確かめます（トークンは `/dev/null` に捨てるので、画面に出ません）。

```bash
printf 'protocol=https\nhost=github.com\n\n' \
  | GIT_TRACE=1 GIT_TERMINAL_PROMPT=0 git credential fill 2>&1 >/dev/null \
  | grep run_command
```

**期待**（2.107.0 の設定で確認済み）: `trace: run_command: '…/gh auth git-credential get'` の **1 行だけ**。`credential-cache` や `credential-store` が出たら、記事の説明が成り立たないので、記録して教えてください。

次に、認証が要る操作を 1 つ試します。**自分のプライベートリポジトリ**が使いやすいです。

```bash
git ls-remote https://github.com/<オーナー>/<プライベートなリポジトリ>.git HEAD
```

**期待**: ハッシュと `HEAD` の行が出る（認証が通った）。

⚠️ Git は 2.43.0 で、2.46 より古いです。`gh` が「2.46 以降を勧める」表示を出すか、**ログイン、`gh auth setup-git`、`git ls-remote` のどこかで**、画面を見ておきます（ドキュメントでは「1 回だけ表示する」とあります）。

📸 **demo-10-git-credential-helper.png** / **demo-11-git-trace-helper.png** / **demo-12-git-ls-remote-warning.png**

- `git config --get-all ...` の結果と、`GIT_TRACE` の 1 行、`git ls-remote` が通ったところが、1 枚に入るように（入らなければ、2 枚に分けて、記事には `GIT_TRACE` のほうを優先して使う）
- リポジトリ名が見えて困るときは、公開リポジトリで撮る（認証の確認には弱くなるので、その旨を記録表に書く）

📝 #11 #12 #17

---

## パート 7：期限つきを外す設定を撮る

⚠️ **本番の設定を書き換えないため、一時ディレクトリに分けて撮ります。**

```bash
export GH_CONFIG_DIR="$(mktemp -d)"
clear
```

**操作**（`clear` のあとで、撮る範囲）

```bash
gh config set expiring_credentials disabled
gh config list | grep expiring
```

**期待**: `expiring_credentials=disabled`（実機で確認済みの動作です）

📸 **demo-13-no-expiring-opt-out.png**

- コマンドと、`expiring_credentials=disabled` の出力が入るように
- `GH_CONFIG_DIR` の `export` は、`clear` で消えているので、写らなくて OK

撮り終わったら、すぐに戻します。

```bash
rm -rf "$GH_CONFIG_DIR"
unset GH_CONFIG_DIR
gh config list | grep expiring   # 本番の設定が、enabled のままか
```

📝 #15

---

## パート 8：8 時間後に更新ログを撮る

**まだ撮れていません**（トークンの期限は、`2026-12-22T02:21:56Z` ＝ 日本時間 12/22 11:21 です）。

⚠️ **後片付けで `refresh_log_path` を空にしてしまったので、更新が起きる前に、もう一度入れてください。** ログが有効になっていない状態で更新が走ると、記録が残りません。

```bash
gh config set refresh_log_path ~/.config/gh
```

**操作**（11:21 以降に実行）

```bash
gh auth status
cat ~/.config/gh/refresh.log
```

**期待**

- `gh auth status` の期限つきのアカウントに、`Token refreshed just now` の行が付く（`gh` のソースの文言）
- `refresh.log` に、JSON Lines で更新の記録（`"event":"start"` / `"exchange"` / `"persist"` / `"end"` など）が残る。トークンとアカウント名は入らない（ソースのコメント）
- 新しい `Token expires` が、更新した時刻の 8 時間後になる

⚠️ **11:21 を過ぎて、最初に `gh` を使った操作で、更新が走ります。** その画面を撮りたいので、**撮るまで、`gh` や Git の操作（`git push` なども）を挟まない**でください。先に別の操作で更新が走ったときは、`gh auth status` で、新しい期限と `refresh.log` を撮ります（`Token refreshed just now` は、更新が走ったその 1 回の実行にだけ付くため、出ないかもしれません）。

📸 **demo-14-refresh-log.png**（新規。撮れたら、記事の「本当に入れ替わるのか」の節に入れる）

- 更新後の `gh auth status`（新しい `Token expires`）と、`refresh.log` の数行が入るように。`refresh.log` が長いときは、`tail -n 8 ~/.config/gh/refresh.log` で切る
- ⚠️ **`gh auth status` や `gh auth token` を実行している間は、Ctrl+C を押さない**

**記事への反映**: 「本当に入れ替わるのか」の節の、「まだ更新を見ていません。結果は、確認できたら追記します」の段落を、結果の説明に置き換える。まとめの「実際の更新（8 時間後）は、まだ見ていません」の 1 行も消す。

📝 #13

---

## 後片付け

撮影後に行った分（確認済み）:

```bash
gh config set refresh_log_path ''      # ログを止める
rm -f ~/.config/gh/refresh.log
rm -rf ~/gh-demo-config                 # 分離案を使ったときだけ
unset GH_CONFIG_DIR
```

- パート 7 の一時ディレクトリは、`rm -rf "$GH_CONFIG_DIR"` と `unset GH_CONFIG_DIR` のあとに、`gh config list | grep expiring` で、本番の設定が `enabled` のままなのを確認済みです
- **パート 8 をやるときは、`refresh_log_path` を入れ直す**（上のパート 8）
- パート 2 で `mktemp -d` した、ダウンロード用のディレクトリは、消して構いません
- 切り替えていない `shahin99991` は、まだ期限なしのトークンです。時間のあるときに、同じ手順（更新 → ログアウト → ログイン）で切り替えます。**ブラウザーは `shahin99991` でログインしてから**です
- `~/.config/git/credentials` の github.com の 1 行（`shahin99991`）は、切り替えとは別に、要るか確認します

---

## 撮影した画像の一覧

| ファイル | 元の撮影 | 記事での場所 | マスキング |
| -------- | -------- | ------------ | ---------- |
| `demo-00-credential-helpers.png` | パート 0 | Step 5（cache / store の説明） | なし |
| `demo-01-before-status.png` | パート 1 | Step 0 | なし（トークンは `gh` が伏せ字） |
| `demo-02-upgrade-to-2108.png` | パート 2 | Step 1 | なし |
| `demo-03-login-help-and-config.png` | パート 2 | 2.108 で変わったこと | なし |
| `demo-04-logout.png` | パート 3 | Step 2 | なし |
| `demo-05-login-prompts.png` | パート 4 | Step 3 | **ワンタイムコードを塗りつぶし** |
| `demo-06-authorize-page-v2.png` | パート 4（ブラウザー） | Step 3 | **IP アドレス 2 か所と、Organization access の組織名・アイコンを塗りつぶし**（Qiita の画像キャッシュを避けるため `-v2`） |
| `demo-07-login-received-expiring.png` | パート 4 | Step 3 | なし |
| `demo-08-status-expiring.png` | パート 5 | Step 4 | 上のコマンド行を切り取り |
| `demo-09-status-json.png` | パート 5 | Step 4 | 上端の欠けた行を切り取り |
| `demo-10-git-credential-helper.png` | パート 6 | Step 5 | なし |
| `demo-11-git-trace-helper.png` | パート 6 | Step 5 | なし |
| `demo-12-git-ls-remote-warning.png` | パート 6 | Step 5 | なし |
| `demo-13-no-expiring-opt-out.png` | パート 7 | 期限つきにしたくないとき | なし |
| `demo-14-refresh-log.png` | **パート 8（未撮影）** | 本当に入れ替わるのか | — |

使わなかった元画像（`images/_original/`）: ヘルプの `-B1 -A3` 版（コマンドが賑やか）、承認ページの重複 1 枚、「Congratulations, you're all set!」の画面、後片付けの 2 枚。

---

## 記録表

| # | 確かめること | 期待 | 結果 |
| - | ------------ | ---- | ---- |
| 1 | 止まるものの洗い出し | 環境変数・シェル設定・helper に、トークンのコピーがない | ✅ 環境変数・シェル設定は「なし」。helper は github.com 向けが `gh` のみ（`cache` / `store` は全ホスト向けだが、github.com では呼ばれない） |
| 2 | 2.107.0 の `gh auth status` | `Expiring token` の行がない | ✅ `srohoman-bot` も `shahin99991` も、行なし。`srohoman-bot` のスコープは `gist` / `project` / `read:org` / `repo` / `workflow` |
| 3 | 2.108.0 の `gh auth login --help` | 「By default, `gh` requests expiring credentials…」と `--no-expiring` | ✅ 同じ文言。Git 2.46 の推奨と、kill の注意も同じヘルプにある |
| 4 | `gh config list` の初期値 | `expiring_credentials=enabled` | ✅ `enabled` |
| 5 | `gh auth logout` の表示 | revoke。他のアカウントは残る | ✅ `Revoked GitHub CLI OAuth token for srohoman-bot (github.com)` / `Logged out of github.com account srohoman-bot` / `Switched active account for github.com to shahin99991` |
| 6 | ログインのプロンプトの順 | ホスト → 認証方法 → プロトコル | ✅ 想定どおり。そのあと、ワンタイムコードがクリップボードにコピーされ、Enter でブラウザーが開く |
| 7 | helper の警告と 3 択 | 警告文＋ 3 択 | ➖ **出なかった**。`gh` がすでに credential helper だったため（ソース: helper が `gh` のときは、プロンプトを出さずに `workflow` スコープだけ足す）。記事は、その旨を注記して、ソースの文言として書いた |
| 8 | ログイン完了の表示 | `✓ Received expiring refreshable token` | ✅ 出た。あわせて `! Authentication credentials saved in plain text`（keyring なし） |
| 9 | `gh auth status` の期限つきの行 | `Expiring token that gh refreshes automatically` / `Token expires` / `Refresh token expires` | ✅ 想定どおりの 3 行 |
| 10 | `Token expires` と `Refresh token expires` の実際の値 | およそ 8 時間後 / およそ 6 か月後 | ✅ `2026-12-22T02:21:56Z (in about 8 hours)` / `2027-06-21T18:21:56Z (in about 6 months)`。ログインは 03:21 JST ごろ |
| 11 | credential helper の行 | `!…/gh auth git-credential` | ✅ `!/home/shahin/.local/bin/gh auth git-credential`。Git は 2.43.0 |
| 12 | Git 2.43.0 での、2.46 を勧める表示 | 出る（どの操作か、何回か） | ✅ `git ls-remote` で `WARNING: gh: this git version cannot mark the expiring token as non-cacheable; …`。**2 回続けて、2 回とも出た**（毎回出る） |
| 13 | 8 時間後の `Token refreshed just now` と `refresh.log` | 更新の記録が残る | ⏳ **未確認**（パート 8） |
| 14 | ログインし直したあとのスコープ | `--scopes project` を付ければ `project` が入る | ✅ `gist` / `project` / `read:org` / `repo` / `workflow`。付けなかった場合に外れるかは、未検証（記事は「既定以外は付いていない」と書いた） |
| 15 | `expiring_credentials=disabled` の設定 | `config list` に `disabled` と出る | ✅ 出た（一時ディレクトリで実行。本番は `enabled` のまま） |
| 16 | 切り替えていないアカウント | `gh auth status` で、生きている。JSON は期限なし | ✅ JSON は `refreshable` と期限が `null`（キーが無いのではなく、`null` と出る） |
| 17 | github.com で呼ばれる helper | `GIT_TRACE` に `gh auth git-credential get` の 1 行だけ | ✅ 2.108.0 でも、1 行だけ |
| 18 | `which -a gh` と、古い `gh` | `~/.local/bin/gh`（2.108.0）が先頭 | ✅ `/usr/bin/gh`（apt の 2.45.0）も残っている |
| 19 | ブラウザーの承認ページのアカウント | `wants to access your srohoman-bot account` | ✅ 出ている。`Existing access` に `Full control of projects` もある |

---

## 記事の文言の確認状況

| 記事の箇所 | 状況 |
| ---------- | ---- |
| Step 0 のコードブロック | ✅ 実機の出力どおり |
| Step 2 の出力と箇条書き | ✅ 実機の出力を入れた。箇条書きは、ヘルプの文言 |
| Step 3 のプロンプトの順、完了の出力 | ✅ 実機の出力に直した。helper の警告は、出なかったので、注記にした |
| Step 4 の 3 行と JSON | ✅ 実機の値に直した |
| Step 5 の Git の説明 | ✅ 実機の WARNING の文言に直した。「毎回出る」は、2 回連続で確認 |
| 「本当に入れ替わるのか」の節 | ⏳ 「追記します」の形。パート 8 のあとに書き換える |
| 「気をつけたいこと」の 4 つ | 公式 Issue の記述に基づく。実機では試していない |

---

## 公開前チェックリスト

- [x] `images/demo-00〜13` を撮った（パート 8 の `demo-14` は、翌日）
- [x] 画像に、トークン・デバイスコード・IP アドレスが写っていない（`demo-05` と `demo-06-v2` は塗りつぶし済み）
- [x] 未マスクの元画像は `images/_original/`（`.gitignore` 済み）。**push しない**
- [x] 記録表を埋めて、記事に反映した（#13 を除く）
- [ ] パート 8 の結果を記事に追記した（または、その節を外した）
- [ ] 画像を GitHub に push して、raw URL が開ける（`img-01〜03` と `demo-00〜14`）
- [ ] frontmatter の `ignorePublish` を `false` にした
- [x] 冒頭の :::note に、いいね・共有・コメント依頼と、X（@code_shahin）フォロー依頼が入っている
- [x] 記事末尾の「📣 最後に、少し宣伝させてください！」は、**今回は入れていない**（開催予定のイベントがなく、「紹介なし」の指示のため）
- [x] 一人アドカレの Advent Calendar のリンクが、正しい
