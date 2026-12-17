# デモ手順書：Copilot app の MCP Apps（2026-12-16）

記事 [article-qiita.md](./article-qiita.md) のスクリーンショットを撮って、記事の `【要実機確認】` を埋めるための手順書です。
**上から順にやれば、記事の `demo-XX` 画像が全部撮れて、確かめたいことも全部埋まる**ように並べてあります。

- 所要時間の目安: **約50分**（準備5分、Excalidraw 15分、PR 10分、Three.js 5分、自作サーバー10分、確認と記録5分）
- **検証用リポジトリ**: [srohoman-bot/github-copilot-app-mcp-apps-demo](https://github.com/srohoman-bot/github-copilot-app-mcp-apps-demo)（**構築済み**。**public**。中身はすべてダミー）
- ローカルの作業フォルダー: `~/github-copilot-app-mcp-apps-demo`（WSL。clone 済み。以降のコマンドは bash 前提）
- 構築済みのもの:
  - `main`: 小さな「Task Board」（`web/`・`api/`・`worker/`・`docker-compose.yml`）。CI（`npm test`）は緑
  - `feature/task-stats`: PR 作成フォームのデモ用ブランチ（`GET /api/tasks/stats` の追加。push 済み、**PR は未作成**）
  - `mcp-servers/commit-chart/`: 自作の MCP App サーバー（記事の「試す④」と同じ `server.py`。仮想環境は `./scripts/setup-mcp-server.sh` で作る）
  - `scripts/`: `setup-mcp-server.sh`（MCP サーバーの準備）／`prepare-pr-branch.sh`（PR 用ブランチを作り直す）／`reset-pr-demo.sh`（PR を閉じてブランチを消す）
- 画像の保存先: `./images/`（記事の画像パスは、先に書いてあります）
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-app-mcp-apps/images/<ファイル名>`
- 生成済みの図解（撮影不要）: `img-00-tldr-overview.png` / `img-01-how-mcp-apps-work.png` / `img-02-text-vs-app.png` / `img-03-six-checks.png`（GPT Image 2.5 で作成。`images/` に入っています）
- 自作サーバー: [demo-server/server.py](./demo-server/server.py)（記事に載せている版）と、検証用リポジトリの `mcp-servers/commit-chart/server.py` は**同じ内容**です（Python 3.11 以上。FastMCP 4.2.10 で、MCP クライアントからのツール・リソースの取得と呼び出し、stdio 起動を確認済み。ビューの JavaScript は、`App` を差し替えた jsdom 上で、描画・クリック・2つのボタンの動きを確認済み。**本物の ext-apps と Copilot app での描画は未確認**）
- 環境の確認済みの点（2026-12-18、WSL）: Node.js 22、Python 3.12、Copilot CLI 1.0.125（`copilot mcp add / list / get / remove` あり。`copilot mcp --help` に、ワークスペースの設定は `.mcp.json` か `.github/mcp.json` とある）
- **Copilot app は Windows、リポジトリと仮想環境は WSL**です。ここを取り違えると、MCP サーバーが起動しません（下の「環境の構成」）

### 環境の構成（Windows の Copilot app ＋ WSL）

| 何が | どこにある | 設定ファイル |
| ---- | ---------- | ------------ |
| Copilot app（GUI） | Windows | `C:\Users\<ユーザー名>\.copilot\mcp-config.json`（WSL からは `/mnt/c/Users/<ユーザー名>/.copilot/mcp-config.json`） |
| Copilot CLI（`copilot`）と、この会話のエージェント | WSL | `~/.copilot/mcp-config.json` |
| 検証用リポジトリのローカルコピー、`.venv` | WSL（`~/github-copilot-app-mcp-apps-demo`） | － |
| アプリが作る作業コピー（worktree） | Windows（`~\copilot-worktrees\…`） | － |

- **Copilot app に登録した MCP サーバーは、Windows のプロセスとして起動されます**。WSL の `/home/...` のパスは、そのままでは起動できません（`failed to spawn MCP server process … os error 3`。記事の `demo-15` はこの画面）
- 自作サーバー（`commit-chart`）は、**`wsl.exe --exec <python> <server.py>`** で起動する形にしてあります。`wsl.exe` 経由で stdio の `initialize` と `tools/list` が通ることは、確認済みです
- HTTP のサーバー（`excalidraw`・`threejs`）は、OS に関係なく動きます。ただし、**アプリと CLI は設定ファイルが別**なので、アプリで使うものは、アプリ側に追加する
- 現在の設定（2026-12-18 時点）:
  - アプリ側（Windows）: `excalidraw`（HTTP）、`commit-chart`（`wsl.exe` 経由に修正済み。元の設定は `mcp-config.json.bak-20261218` に退避）
  - CLI 側（WSL）: `threejs`（HTTP）、`commit-chart`（WSL のパスで直接起動）
  - → **`threejs` は、アプリ側にまだ入っていません**（パート 4 で、Customize から追加する）

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで raw URL は 404 です。記事を公開する前に、必ず画像を先に push してください
> - 記事の frontmatter は `ignorePublish: true` にしてあります。画像を入れて、`【】` をすべて消してから `false` にします
> - 記事は、公式 changelog・Docs・Copilot app の `changelog.md`・MCP Apps の公式ドキュメント・Microsoft の開発者ブログ・VS Code / Claude / Datadog の公式情報・HN・Replyant の記事から組み立てました。**実機の結果とズレていたら、本文を直してください**
> - **ダミーの内容だけ**を使います。トークン・API キー・個人のメールアドレス・社外秘のリポジトリ名が、スクリーンショットに写り込んでいないか、保存前に必ず確認する
> - 検証用リポジトリは **public** です。**何をコミットしても、世界中から見えます**（トークンや個人情報を入れない）
> - Excalidraw の公開サーバー（`mcp.excalidraw.com`）には、**図にする内容が送られます**。社外秘のリポジトリは使わない（記事にも書いています）
> - **YOLO（自動承認）モードは使わない**。パート 5 の「同意の確認」を見るときは、通常の確認が出るモードで試す

## 進捗（2026-12-18 03:15 時点）

**撮影も、記事への反映も、すべて終わりました。** 記事の `【】` は 0 件で、`demo-XX` の画像はすべて `images/` にあります（元のスクリーンショットは `images/_original/` に退避済み。`.gitignore` で、git の対象外にしてあります）。**残りは、公開だけ**です（このファイルの末尾の「公開の手順」）。

### 最後に撮れた2つ

- **GitHub MCP の PR フォーム**（`demo-08` / `demo-09` / `demo-24`）：1回目は `gh pr create` で作られて、2回目は「create_pull_request は、このセッションでは使えません」（`demo-22`）。**Customize の MCP 一覧（ディレクトリ）から、GitHub の MCP サーバーを追加**したら、「Open new pull request」のフォームが出て、Create pull request で **PR #2** ができた。タイトルと説明は、フォームの内容どおり。**フォームの入力欄は、書き換えられた**（ただし、PR #2 は初期値のまま送ったので、書き換えた内容が PR に入るかは未確認）。追加のときの認証の手順は、特になかった（HTTP のサーバーとして追加）
- **Three.js のサンプル**（`demo-10` / `demo-23`）：1回目はアプリに入っておらず、エージェントが自作（`demo-21`）。アプリに `threejs` を追加して `show_threejs_scene` を名指ししたら、App が出た。**最初の描画は、モデルが書いたコードの typo で `Error: Invalid or unexpected token`**。エージェントが直して再描画した。**回転もズームもできた**

### 後片付け（公開が終わってから）

- **PR #2 は、まだ open です**。`~/github-copilot-app-mcp-apps-demo` で `./scripts/reset-pr-demo.sh` を実行して、閉じてブランチを消す（記事の画像は撮り終わっているので、公開後で構いません）
- アプリの Customize → MCP から、追加した `excalidraw`・`threejs`・`commit-chart`・（追加した）GitHub のサーバーを消す。WSL の CLI 側は、`copilot mcp remove threejs` と `copilot mcp remove commit-chart`
- `~/github-copilot-app-mcp-apps-demo/mcp-servers/commit-chart/.venv/` を消す
- Windows 側の `mcp-config.json.bak-20261218` を消す（`C:\Users\<ユーザー名>\.copilot\`）

### 記事に反映済みの確認結果

| 確認したこと | 結果 | 記事の場所 |
| ------------ | ---- | ---------- |
| Excalidraw：日本語の依頼で、図が出たか | ✅ 出た（会話の中に App として） | 試す①・TL;DR |
| サイドパネルで、続けて頼めたか | ✅ 「図に「ユーザー」の箱を足して」で、図が更新された | 試す①・TL;DR |
| Edit で編集できたか | ✅ 編集モードで、箱をドラッグできた | 試す① |
| Open in Excalidraw | ✅ excalidraw.com に開く。**文字が端で切れた** | 試す① |
| MCP Apps を Off にして、同じ依頼 | ⚠️ `No tools found matching pattern 'excalidraw'`。エージェントは `.excalidraw` ファイルを直接作ろうとした（原因は未切り分け） | 試す①・注意点 |
| 自作サーバー：Windows のアプリ（WSL のパス直指定） | ⚠️ `os error 3`。**`wsl.exe --exec` 経由で ✅** | 試す④ |
| 自作ビュー：描画 | ✅ 会話の中に、棒グラフとボタン2つ | 試す④ |
| 「別の週を読み込む」（`callServerTool`） | ✅ データが入れ替わった。**確認ダイアログは出なかった**（`readOnlyHint: True` のせいかは未切り分け） | 試す④・セキュリティ |
| 「分析してもらう」（`sendMessage`） | ✅ **確認ダイアログ**「Send this message from the commit-chart app?」→ Send で、エージェントが答えた | 試す④・セキュリティ |
| `copilot mcp add` の書式 | ✅ CLI 1.0.125 の `--help` と一致 | 準備 |
| アプリ側の MCP Apps の設定 | ✅ Settings > Experimental > Sessions > MCP Apps（On だった） | 準備 |
| アプリのバージョン | `github.exe` の ProductVersion が **1.7.0**（アプリ内の表示と違えば、記事の `v1.7.0` を直す） | はじめに |

## 撮影する画像の一覧

| 状況 | 記事の画像名 | 記事の場所 | 何を撮る | 撮るタイミング |
| ---- | ------------ | ---------- | -------- | -------------- |
| ✅ | `demo-01-customize-mcp.png` | 準備：MCP サーバーを追加する | サイドバーの Customize → MCP。Installed に、入れたサーバーが並んだ画面 | パート 2 で Excalidraw を追加した**あと**（Installed に `excalidraw` がある状態） |
| ✅ | `demo-02-mcp-apps-setting.png` | 準備：MCP サーバーを追加する | 設定 → Experimental → Sessions の **MCP Apps** のスイッチ（On の状態） | パート 1 |
| ✅ | `demo-03-add-excalidraw.png` | 試す①：つなぐ | カスタムサーバーの追加フォーム。名前・種類・URL を入れた状態 | 保存**する直前** |
| ✅ | `demo-04-excalidraw-inline.png` | 試す①：図にしてもらう | 会話の中に、Excalidraw の図が出た画面 | 図が**描き終わったあと**（描いている途中は、予備で別に1枚撮る） |
| ✅ | `demo-05-excalidraw-side-panel.png` | 試す①：図にしてもらう | 「Open in side panel」で、サイドパネルに開いた図と、会話の続き | サイドパネルに移したあと、**続けて1往復**してから |
| ✅ | `demo-06-excalidraw-fullscreen.png` | 試す①：図にしてもらう | 全画面の編集画面。箱をドラッグしている途中 | ドラッグ中 |
| ✅ | `demo-07-excalidraw-apps-off.png` | 試す①：Off にして同じ依頼 | MCP Apps を Off にして再起動したあと、同じ依頼をした結果 | 返答が**出そろったあと** |
| ✅ | `demo-08-github-pr-form.png` | 試す②：PR を作ってもらう | PR 作成の編集ビュー（タイトル・説明・ブランチ・レビュアー） | ビューが出た**直後**（まだ何も直していない状態） |
| ✅ | `demo-09-github-pr-created.png` | 試す②：PR を作ってもらう | 編集した内容で作られた PR（GitHub 側のページ） | PR を作った**あと**、タイトルと説明が見える状態 |
| ✅ | `demo-10-threejs-side-panel.png` | 試す③：Three.js | サイドパネルで開いた Three.js のサンプル（太陽系） | **回した・ズームした**あとの画面 |
| ✅ | `demo-11-own-server-chart.png` | 試す④：つないで、動かす | 自作サーバーの棒グラフが、会話の中に出た画面 | 描画された**直後** |
| ✅ | `demo-12-own-server-refresh.png` | 試す④：つないで、動かす | 「別の週を読み込む」を押したあと（グラフと、ステータス文言が変わった状態） | ボタンを押した**あと**。押す前の画面は、`demo-11` と見比べられるように |
| ✅ | `demo-13-own-server-send-message.png` | 試す④：つないで、動かす | 「この週を Copilot に分析してもらう」を押して、チャットにメッセージが届いた画面 | メッセージが**チャットに出たあと**（返答が来たら、それも写す） |
| ✅ | `demo-14-gh-pr-create-instead.png` | 試す②：最初は、フォームが出なかった | 「PR を作って」と頼んだら、`gh pr create` でそのまま作られた画面（**撮影済み**。1回目の結果） | － |
| ✅ | `demo-15-commit-chart-spawn-error.png` | 試す④：Windows の Copilot app で、WSL に置いたサーバーを動かすとき | `failed to spawn MCP server process … os error 3` の画面（**撮影済み**） | － |
| ✅ | `demo-16-excalidraw-followup.png` | 試す①：サイドパネルに移して、続けて頼む | 「図に「ユーザー」の箱を足して」のあと、サイドパネルの図が更新された画面（**撮影済み**） | － |
| ✅ | `demo-17-excalidraw-open-in-browser.png` | 試す①：Open in Excalidraw | excalidraw.com に開いた図（文字が端で切れている）。ブラウザの上部バー（拡張機能のアイコン・プロフィール）は**切り取り済み** | － |
| ✅ | `demo-18-commit-chart-add-wsl-path.png` | 試す④：Windows の Copilot app で、WSL に置いたサーバーを動かすとき | Add MCP Server（Local）に、WSL のパスを入れた画面（**撮影済み**） | － |
| ✅ | `demo-19-commit-chart-ok.png` | 試す④：同上 | `wsl.exe` 経由に直して、`commit-chart` が緑のチェックになった画面（**撮影済み**） | － |
| ✅ | `demo-20-send-message-consent.png` | 試す④：「この週を Copilot に分析してもらう」を押す | 「Send this message from the commit-chart app?」の確認ダイアログ（**撮影済み**） | － |
| ✅ | `demo-21-threejs-tool-not-found.png` | 試す③：最初は、サーバーを入れていないのと同じだった | threejs のツールが見つからず、エージェントが three.js を自作した、という説明の画面（**撮影済み**。アプリが作った太陽系の画面は MCP App ではないので、使っていない） | － |
| ✅ | `demo-22-create-pull-request-unavailable.png` | 試す②：GitHub MCP を指定して、もう一度 | 「create_pull_request は、このセッションでは使えません」と、その理由を聞いたときの答え（**撮影済み**） | － |
| ✅ | `demo-23-threejs-inline.png` | 試す③：直したあとの表示 | 直したあと、会話の中に出た太陽系（**撮影済み**） | － |
| ✅ | `demo-24-pr-form-submitted.png` | 試す②：送信すると、PR が作られた | 送信後の「Pull request created successfully」（**撮影済み**） | － |

**撮影のコツ**

- 幅は 1200px 前後。Copilot app のウィンドウを、画面いっぱいにせず、**会話が読める大きさ**にする
- **ライトテーマ**に統一する（記事の図解が薄い青白の背景なので、揃う）
- 画面に写ってはいけないもの：個人のメールアドレス、トークン、非公開のリポジトリ名、他の会話の内容。写ったら、**撮り直す**かぼかす
- 撮ったら、すぐに `images/` に、上の名前で保存する（名前を変えると、記事の画像パスと合わなくなる）
- うまく撮れなかった画像は、**記事から段落ごと外して**構いません（記事に「後で足す」は残さない）

---

## パート 0：事前準備（約5分）

### 0-1. Copilot app を最新にする

1. [github/app](https://github.com/github/app#install) から、最新版を入れる（すでに入っていれば、更新する）
2. アプリのバージョンを控える（設定画面などで確認）。→ 記事の **`【バージョン記入】`** を、このバージョンに書き換える
3. 今日の日付を、記事の **`【日付記入】`** に入れる（例：`2026年12月18日`）

> 記事は「v1.8.0 から既定で On」と書いています。**手元のバージョンが v1.8.0 以降か**を確認する。それより古いなら、アップデートする

### 0-2. 検証用リポジトリを Copilot app で開く

検証用リポジトリは**構築済み**です。やることは、Copilot app で開くだけです。

1. Copilot app に、**`srohoman-bot` でサインイン**しているかを確認する（リポジトリの持ち主なので、PR の作成・ブランチの削除ができる）。別のアカウント（`shahin99991` など）でサインインしている場合は、先にリポジトリの Collaborators に招待して、**Write 権限**を付ける
2. Copilot app の「ローカルフォルダー」か、`srohoman-bot/github-copilot-app-mcp-apps-demo` を選んで、セッションを開く（ローカルは `~/github-copilot-app-mcp-apps-demo`）
3. ローカルの状態を確認する

```bash
cd ~/github-copilot-app-mcp-apps-demo
git status --short          # 何も出ない（きれい）
git branch -a               # main と feature/task-stats（ローカルと remotes/origin）がある
npm test                    # 6 件、すべて pass
```

> Excalidraw に送られるのは、このリポジトリの構成（ダミー）です。`web/`・`api/`・`worker/`・`docker-compose.yml` があるので、「ブラウザ → API ← ワーカー」くらいの図は描けるはずです。

### 0-3. CLI の確認

記事では、`copilot mcp add` を紹介しています。この環境では、Copilot CLI 1.0.125 が入っていて、`copilot mcp add / list / get / remove` が使えることを確認済みです。

```bash
copilot --version
copilot mcp list            # 組み込みのサーバー（github-mcp-server など）と、追加したサーバーが並ぶ
```

> `copilot mcp list` に、**`github-mcp-server (http)` が組み込みで出ています**。Copilot app でも同じなら、パート 3 で GitHub MCP を追加する必要はありません（確認して、記事の `【要実機確認：GitHub MCP が…】` を埋める）。

CLI を使わない場合は、**Customize の画面から追加する**手順だけで足ります（記事の本文は、どちらでも読めるように書いてあります）。

---

## パート 1：MCP Apps の設定を確認する（約5分）

1. 設定を開く → **Experimental** → 「Sessions」の下の **MCP Apps** を探す
2. スイッチが **On** になっているのを確認する
3. 📸 **`demo-02-mcp-apps-setting.png`**：MCP Apps のスイッチが見える状態で撮る

**確かめたいこと**

- [ ] 手元のバージョンで、**既定が On** か（記事は「v1.8.0 から既定で On」）。Off なら、記事の表現（TL;DR の表・「準備」）を書き換える
- [ ] 項目の名前が、記事どおりか（Settings > Experimental > Sessions > MCP Apps）

---

## パート 2：Excalidraw（約15分）

### 2-1. サーバーを追加する

1. サイドバーの **Customize** → **MCP**
2. カスタムサーバーを追加する
   - 名前：`excalidraw`
   - 種類：HTTP
   - URL：`https://mcp.excalidraw.com/mcp`
3. 📸 **`demo-03-add-excalidraw.png`**：フォームを埋めた状態で、**保存する直前**に撮る
4. 保存して、**Installed** に `excalidraw` が出るのを確認する
5. 📸 **`demo-01-customize-mcp.png`**：Installed に並んだ状態で撮る

> CLI でも追加できます。
>
> ```bash
> copilot mcp add --transport http excalidraw https://mcp.excalidraw.com/mcp
> ```

**確かめたいこと（記事の `【要実機確認：フォームの項目名】` を埋める）**

- [ ] カスタムサーバー追加フォームの**項目名**（名前・種類・URL など）が、記事の「名前は `excalidraw`、種類は HTTP、URL は…」と合っているか。違うなら、本文の項目名を書き換える
- [ ] 追加したときに、**認証や同意の画面**が出たか（出たなら、記事に1行足す）

### 2-2. 図にしてもらう

1. ダミーのリポジトリ（`~/github-copilot-app-mcp-apps-demo`）で、新しいセッションを開く
2. 次の依頼を送る

```text
このリポジトリの構成を、Excalidraw でアーキテクチャ図にして
```

3. 図が**描かれていく様子**を見る（README は「ストリーミングで描く」と書いています）
4. 描き終わったら、📸 **`demo-04-excalidraw-inline.png`**
   - 描いている**途中**の画面も、1枚撮っておく（記事には使わなくても、書き換えの材料になります）

**確かめたいこと（記事の `【要実機確認】` を埋める）**

- [ ] **日本語の依頼で、図が出たか**（記事は「日本語でも図が出るかを、試します」）。出たなら、この一文を「日本語の依頼でも図が出ました」に書き換える。出なかったら、英語の依頼（README の例）で試して、その結果を書く
- [ ] 図が出たのは、**会話の中（インライン）**か
- [ ] 図が、**少しずつ描かれる**様子が見えたか

### 2-3. サイドパネルに移す

1. 図の近くに **「Open in side panel」** ボタンがあるかを探す
2. 押して、サイドパネルに移す
3. 続けて1往復する（例：`図に「ユーザー」の箱を足して`）
4. 📸 **`demo-05-excalidraw-side-panel.png`**：サイドパネルの図と、会話の続きが**一緒に**見える状態で撮る

**確かめたいこと**

- [ ] ボタンが**あった**か（Docs は「あれば」と書いています）。なかったら、記事の該当の段落を「ボタンは出ませんでした」に書き換えるか、段落ごと外す
- [ ] サイドパネルに開いたまま、会話を続けられたか

### 2-4. 全画面で編集する

1. 図に、**全画面で編集**するボタンがあれば押す（README は「interactive fullscreen editing」と書いています）
2. 箱を1つ、ドラッグする
3. ドラッグ中に、📸 **`demo-06-excalidraw-fullscreen.png`**

**確かめたいこと**

- [ ] 全画面の編集が、**できた**か。編集した結果が、会話の図にも**反映**されたか

### 2-5. MCP Apps を Off にして、同じ依頼をする

1. 設定 → Experimental → Sessions → **MCP Apps** を Off にして、**アプリを再起動**
2. 新しいセッションで、2-2 と**同じ依頼**を送る
3. 返答が出そろったら、📸 **`demo-07-excalidraw-apps-off.png`**
4. 撮ったら、**MCP Apps を On に戻して**、再起動する（後のパートで使います）

**確かめたいこと（記事の `【要実機確認】` を埋める）**

- [ ] Off のときの返答は、**テキストだけ**か、図が別の形（画像・リンク・コード）で出たか
- [ ] 記事は「UI がないツールは、これまでどおり動くはず」と書いています。**エラーになったら**、その文言を記事に書く

---

## パート 3：GitHub MCP の PR フォーム（約10分）

### 3-1. 準備

**ブランチは、構築済みです**（`feature/task-stats`。`GET /api/tasks/stats` を足す、1コミット。push 済みで、PR は未作成）。

> 2026-12-18 に1回目を試して、PR #1 が作られたので閉じました（下の「1回目の結果」）。ブランチは作り直してあり、**今は PR が1本もない状態**です。

```bash
cd ~/github-copilot-app-mcp-apps-demo
git ls-remote --heads origin       # main と feature/task-stats がある
gh pr list --head feature/task-stats --state open   # 何も出ない（open な PR はない）
```

やり直したいとき（PR を作ったあとなど）は、スクリプトで作り直せます。

```bash
./scripts/reset-pr-demo.sh         # PR を閉じて、ブランチを消す
./scripts/prepare-pr-branch.sh     # feature/task-stats を作って push（PR は作らない）
```

### 1回目の結果：フォームは出なかった（記事に使う）

「feature/task-stats ブランチの変更で、PR を作って」と頼んだら、エージェントは **`gh pr create` で PR を作りました**（GitHub MCP のツールは使っていない）。そのため、**フォームは出ませんでした**。この画面は、記事の「最初は、フォームが出なかった」に使っています（📸 **`demo-14-gh-pr-create-instead.png`** ＝ **撮影済み**）。

原因は、GitHub MCP サーバーの実装（`shouldDeferToForm`）にあります。`create_pull_request` がフォームを出すのは、次の条件がそろったときだけです。

1. MCP Apps が有効（既定で有効。`mcp_apps_disable_form_deferral` を立てると、フォームを出さずに実行）
2. クライアントが `io.modelcontextprotocol/ui` の capability を伝えている
3. 呼び出しが、フォームの送信そのものではない
4. 渡された引数が、フォームで扱えるものだけ（owner・repo・title・body・head・base・draft・maintainer_can_modify・reviewers）

→ **エージェントが `create_pull_request` を選ばなければ、フォームは出ません。** 2回目は、ツールを名指しします（3-2）。

**確かめたいこと（記事の `【要実機確認：create_pull_request が呼ばれたか、フォームが出たか】` を埋める）**

- [ ] **GitHub MCP サーバーが、使える状態**か（Customize → MCP → Installed を見る）。CLI の `copilot mcp list` には、`github-mcp-server (http)` が組み込みで出ています。**ツールの一覧に `create_pull_request` があるか**も見る（読み取り専用の構成だと、書き込みのツールが出ない）
- [ ] 入っていなければ、追加の手順（どこから入れたか）を、記事の「準備」に書き足す

### 3-2. PR を作ってもらう（2回目：ツールを指定する）

1. 検証用リポジトリの**新しいセッション**で、次の依頼を送る

```text
GitHub MCP サーバーの create_pull_request で、feature/task-stats の PR を作って。gh コマンドは使わないで
```

> 記事の本文も、この依頼文で書いてあります。**実際に送った依頼文**が違う場合は、記事の依頼文を書き換える。

2. 会話に **`create_pull_request`**（`github-mcp-server`）のツール呼び出しが出て、**編集できる PR のビュー**が出たら、**何も直さない**状態で、📸 **`demo-08-github-pr-form.png`**
   - 変更の中身は、`GET /api/tasks/stats` の追加（`api/store.js`・`api/app.js`・テスト）です。タイトルと説明は、エージェントが差分から書きます
3. タイトルと説明を、少し直す（例：説明に1行足す）。**Submit** のようなボタンで、PR を作る
4. GitHub 側の PR のページで、📸 **`demo-09-github-pr-created.png`**（タイトルと説明が見える状態）

**確かめたいこと**

- [ ] 使われたツールは、**`create_pull_request`** だったか（`gh` や別のツールに回られていないか）
- [ ] ビューで、**タイトル・説明・ブランチ・レビュアー**を編集できたか（記事は Docs の記載どおりに書いています）。足りない項目があれば、記事を書き換える
- [ ] **直した内容が、そのまま PR に入っていた**か
- [ ] **今度もフォームが出なかった**場合は、次を順に確認して、結果を記事に書く（それも、記事の価値になります）
  - 使われたツールは何か（`gh pr create`、`create_pull_request`、別のもの）
  - 設定 → Experimental の **MCP Apps** が On か
  - `github-mcp-server` が有効か（Customize → MCP → Installed）
  - エージェントが、フォームにない引数（たとえば `labels` など）を渡していないか（渡すと、フォームを出さずに実行されます）
- [ ] PR を作ったあと、**CI（`npm test`）が緑**になるか（撮らなくてよい。記事には書かない）

### 3-3. 後片付け

PR を **close** して、ブランチを消す（ダミーのリポジトリでも、PR は残さない）。

```bash
cd ~/github-copilot-app-mcp-apps-demo
./scripts/reset-pr-demo.sh
```

---

## パート 4：公式サンプルサーバー（約5分）

1. サーバーを **Copilot app（Windows 側）に**追加する（Customize → MCP → カスタムサーバー）。HTTP なので、OS に関係なく動く。種類は HTTP、URL は次のとおり

```text
https://example-server.modelcontextprotocol.io/threejs/mcp
```

> CLI（WSL）には、すでに `threejs` が入っています（`copilot mcp list` で確認済み）。**アプリ側には入っていない**ので、画面から足す。CLI で足しても、アプリには反映されません。

2. 新しいセッションで、次のように頼む

```text
threejs のツールで、太陽系を見せて
```

3. ビューが出たら、**サイドパネルに移して**、回す・ズームする
4. 📸 **`demo-10-threejs-side-panel.png`**

**確かめたいこと**

- [ ] 記事は「Pamela Fox さんの記事では、太陽系を回したりズームしたりしている様子が紹介されている。自分の環境でも同じように見えるかを試します」と書いています。**同じように見えたら**、「同じように、回したりズームしたりできました」に書き換える。**違ったら**、違いを書く
- [ ] ビューが重い・描画されない・白い画面になる、などが起きたら、記事に正直に書く
- [ ] 余裕があれば、**`/map/mcp`**（CesiumJS Map Server）も試す。結果を、記事の「試す③」に1〜2行足してもよい（画像は任意）

---

## パート 5：自作サーバー（約10分）

### 5-1. サーバーを用意する

検証用リポジトリのスクリプトで、仮想環境を作ります（Python は **3.11 以上**。FastMCP 4.2 の要件）。この環境では、実行して動作を確認済みです。

```bash
cd ~/github-copilot-app-mcp-apps-demo
./scripts/setup-mcp-server.sh
```

最後に、**Copilot app に登録するコマンド**が、絶対パスで表示されます（`.venv/` は `.gitignore` で、git の対象外です）。

### 5-2. Copilot app につなぐ

**Copilot app は Windows で動いている**ので、スクリプトが表示する **【B】の形（`wsl.exe --exec …`）**で登録します。

- **すでに登録済みです**: アプリ側（Windows）の `commit-chart` は、`wsl.exe` 経由に修正してあります。アプリの Settings の「MCP Servers」で、`commit-chart` の **Try again** を押してください（エラーが消えて、緑になれば OK）。直らなければ、アプリを再起動する
- 手で直す場合は、`C:\Users\<ユーザー名>\.copilot\mcp-config.json` の `commit-chart` を、次の形にする

```json
"commit-chart": {
  "type": "local",
  "command": "wsl.exe",
  "args": [
    "--exec",
    "/home/shahin/github-copilot-app-mcp-apps-demo/mcp-servers/commit-chart/.venv/bin/python",
    "/home/shahin/github-copilot-app-mcp-apps-demo/mcp-servers/commit-chart/server.py"
  ],
  "tools": ["*"]
}
```

- アプリの画面から追加し直す場合は、Customize → MCP → カスタムサーバー → **STDIO**。コマンドは `wsl.exe`、引数は `--exec` と、`.venv/bin/python` の絶対パス、`server.py` の絶対パス（上の JSON の `args` と同じ並び）

WSL 側の CLI（`copilot mcp list`）では、`commit-chart` は**WSL のパスのまま**で動きます（確認済み）。

> 記事のコマンド（`cd github-copilot-app-mcp-apps/demo-server` から始まる）は、**Qiita 記事用リポジトリの `demo-server/`** を指しています。検証用リポジトリの `mcp-servers/commit-chart/` と中身は同じなので、どちらでも動きます。記事には、**Windows の Copilot app で WSL に置いたサーバーを動かすときの注意**（`wsl.exe` 経由、`demo-15` のエラー画面）を、書き足してあります。

**確かめたいこと**

- [ ] `commit-chart` の状態が、**エラー（赤）から、正常に変わったか**。変わったら、記事の「Windows の Copilot app で、WSL に置いたサーバーを動かすとき」に、「`wsl.exe` 経由にしたら、動きました」と1文足す
- [ ] 直らなかったら、アプリの表示（ツールチップ）の文言を控えて、原因を調べる（`wsl.exe` が見つからない、ディストリビューション名の指定が必要、など）

### 5-3. グラフを出す

1. 新しいセッションで、次のように頼む

```text
commit-chart の weekly_commits で、今週のコミット数を見せて
```

2. 棒グラフが会話の中に出たら、📸 **`demo-11-own-server-chart.png`**

**確かめたいこと（記事の `【要実機確認】` を埋める）**

- [ ] **ビューが描画されたか**。描画されなければ、次を順に確認する
  - ツール名が `weekly_commits` で呼ばれたか（ツール呼び出しの表示を見る）
  - `unpkg.com` からのスクリプト読み込みが**CSP でブロック**されていないか（開発者ツールが使えるなら、コンソールを見る）
  - サーバーを再起動して、もう一度試す
- [ ] 描画できなかった場合：**記事の「試す④」は、「Copilot app では描画できなかった」と正直に書く**。その場合の原因（CSP・ホストの対応状況など）が分かれば、注意点に足す
- [ ] **ツールの結果のテキスト**（`Total … commits this week (dummy data). Busiest day: …`）が、会話に出ているか

### 5-4. ボタンを押す

1. **「別の週を読み込む」**を押す
   - グラフが入れ替わり、下に「サーバーから新しいデータを取得しました」と出るはず
   - 📸 **`demo-12-own-server-refresh.png`**
2. **「この週を Copilot に分析してもらう」**を押す
   - チャットに、`この週のコミット数（Mon:…）から、傾向を一言で教えて` が届いて、返答が来るはず
   - ステータスに「Copilot に送りました」と出るはず
   - 📸 **`demo-13-own-server-send-message.png`**

**確かめたいこと**

- [ ] 「別の週を読み込む」で、**`callServerTool` が通った**か。通らなければ、ステータスに何が出たか
- [ ] 「分析してもらう」で、**`sendMessage` が通った**か。「ホストに拒否されました」と出たら、記事にそう書く
- [ ] ボタンを押したときに、**確認のダイアログ（同意）が出たか**（出たなら、そのスクリーンショットを撮って、記事の「セキュリティ」に1枚足すと説得力が増す。画像名の案：`demo-14-consent-prompt.png`）
- [ ] 棒をクリックすると、ステータスに「曜日: 件数」が出るか

> 記事の「Copilot app が、ビューからの呼び出しをどこまで確認するかは、Docs に詳しい記載が見当たらなかったので、自分の環境で挙動を確かめるのが確実です」の部分は、**このパートの結果で、具体的に書き換えられます**。確認が出た・出なかった、どちらでも貴重な情報です。

---

## 記事の書き換えチェックリスト

デモが終わったら、次の順で記事を直します。

1. `grep -n "【" article-qiita.md` で、**`【】` が残っている行**を全部洗い出す
2. 下の表の「書き換え」に従って、**実際の結果に合わせて**本文を直す。**結果と違う文は、必ず直す**
3. もう一度 `grep -n "【" article-qiita.md` を実行して、**0件**になるのを確認する

すべて書き換え済みです（`【】` は 0 件）。

**時制を直す**（`【】` を消すだけでは足りません）

記事は、デモの前に書いているので、「〜はずです」「試します」「見ます」という**未来形**の文があります。結果が出たら、**過去形の実績**に直します。

- 例：「図が出るはずです」→「図が出ました」／「図は出ませんでした」
- 例：「日本語でも図が出るかを、試します」→「日本語の依頼でも、図が出ました」
- 冒頭の `:::note warn`（「…に動かしました」）は、**動かせなかったもの**があれば、その旨を書き足す（例：「Three.js のサンプルは、描画されませんでした」）
- 「私の側で確認できたこと」の最後（「本物の `App`（ext-apps）と、Copilot app で実際に描画されるかは、これから試します」）は、結果に合わせて書き換える

**ほかに、実機の結果で見直したほうがいい文**

- 「私の側で確認できたこと」の最後の一文（「ビューが Copilot app で実際に描画されるかは、次の手順で確かめます」）：描画できたら「Copilot app でも描画できました」に直す。できなかったら、その旨を書く
- 試す④の冒頭にある、ボタン 2 つの説明：実際の動きに合わせる
- 「使う前の注意点」の YOLO の項目：**パート 5-4 で確認が出るか**に合わせて、補足を足してもよい
- まとめの最後の段落：**実際に触った感想**（良かった点・引っかかった点）を、1〜2文足す。ここは、読み物としていちばん効く場所です
- TL;DR に、**「試して分かったこと」の結果表**（✅ / ⚠️）を足したくなったら、足してよい。前回の PR artifacts の記事と同じ形式にすると揃います

---

## 記録表（デモをしながら埋める）

| 項目 | 値 |
| ---- | -- |
| 実施日 | 2026-12-18 |
| Copilot app のバージョン | 1.7.0（`github.exe` の ProductVersion から。アプリ内の表示で要確認） |
| OS | Windows（アプリ）＋ WSL Ubuntu（リポジトリ・CLI） |
| MCP Apps の既定（On / Off） | On（スクリーンショットの状態。既定だったかは未確認） |
| Excalidraw：日本語の依頼で図が出た | ☑ はい ☐ いいえ |
| Excalidraw：「Open in side panel」があった | ☑ はい ☐ いいえ |
| Excalidraw：編集（Edit）ができた | ☑ はい ☐ いいえ |
| Excalidraw：Off のときの返答 | ツールが見つからず、`.excalidraw` ファイルを直接作ろうとした |
| GitHub MCP：標準で入っていた | ☐ はい ☐ いいえ（CLI では組み込み。アプリ側は残り① で確認） |
| GitHub MCP：PR の編集ビューが出た | ☐ はい ☐ いいえ |
| GitHub MCP：編集した内容が PR に入った | ☐ はい ☐ いいえ |
| Three.js：サイドパネルで操作できた | ☐ はい ☐ いいえ |
| 自作：グラフが描画された | ☑ はい ☐ いいえ |
| 自作：「別の週を読み込む」が動いた | ☑ はい ☐ いいえ |
| 自作：「分析してもらう」が動いた | ☑ はい ☐ いいえ |
| 自作：ボタンで確認（同意）が出た | 「分析してもらう」：☑ 出た ／ 「別の週を読み込む」：出なかった |

---

## 後片付け

- [ ] Copilot app の Customize → Installed から、`excalidraw`・`threejs`・`commit-chart` を削除する（CLI で足した場合は、`copilot mcp remove excalidraw` のように、1つずつ消せる。`copilot mcp list` で確認）
- [ ] パート 3 の PR を close して、ブランチを消す（`./scripts/reset-pr-demo.sh`）。**記事の公開が終わるまでは、ブランチを残しておくと、撮り直しに使える**
- [ ] `~/github-copilot-app-mcp-apps-demo/mcp-servers/commit-chart/.venv/` を消す（`rm -rf mcp-servers/commit-chart/.venv`）。Qiita 記事用リポジトリ側で `demo-server/.venv` を作った場合も、同じ
- [ ] スクリーンショットに、**個人情報・トークンが写っていない**ことを、もう一度見る
- [ ] 検証用リポジトリを、記事の公開後に**アーカイブする**か、残すかを決める（public なので、そのまま残しても問題ありません）

## 公開の手順

1. `images/` の画像と、`demo-server/`（`.venv/` を除く）を、**先に GitHub に push する**（画像の raw URL と、記事の「公開リポジトリから取れます」のリンクを有効にするため）
2. 記事の `【】` が **0件**であること、`demo-XX` の画像がすべて `images/` にあることを確認する
3. frontmatter の `ignorePublish: true` を `false` にする
4. [qiita-publish-with-images](../.github/skills/qiita-publish-with-images/SKILL.md) の手順で、Qiita に公開する
