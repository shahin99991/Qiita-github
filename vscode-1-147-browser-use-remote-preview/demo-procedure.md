# VS Code 1.147 Browser Use + リモート HTML プレビュー デモ手順・撮影メモ

記事 [article-qiita.md](./article-qiita.md) に入れる実機スクリーンショット（`demo-01` 〜 `demo-11`）の撮影手順です。
画像は `images/` に**同名で置いて push するだけ**で、記事側の URL は変更不要です。

- 保存先: `vscode-1-147-browser-use-remote-preview/images/`
- ファイル名は ASCII のみ（日本語・スペースは URL で壊れやすい）
- 画像の raw URL は push して `main` に入るまで 404 になる

## 撮影状況（2026/12/02 更新）

記事に使用済みの実機スクリーンショットは、`images/` に配置済みです。環境は Browser Use が Windows の VS Code + Chrome、リモート HTML が WSL: Ubuntu です。

| ファイル名 | 内容 | 状態 |
| ---------- | ---- | ---- |
| `demo-00-start-server.png` | `npm run check` → `npm start` | ✅ 使用中 |
| `demo-01-search-extension.png` / `demo-01-add-to-chrome.png` | Chrome Web Store の検索結果と追加ボタン | ✅ 使用中 |
| `demo-01-not-connected.png` / `demo-01-connected.png` | 拡張機能の Not connected → Connected | ✅ 使用中 |
| `demo-02-enable-setting.png` | `chat.agentHost.browserUse.enabled`（**オフの状態**） | ⚠️ オンにした状態に差し替え可 |
| `demo-03-plugin-enable.png` | `/plugin enable browser-use` | ✅ 使用中 |
| `demo-04-prompt-tool-confirm.png` | 依頼と、VS Code 側のツール許可 | ✅ 使用中 |
| `demo-05-approval-open-tab.png` / `demo-05-approval-run.png` | 拡張機能の許可ダイアログ 2 種 | ✅ 使用中 |
| `demo-05-copilot-tab-group.png` | Chrome の Copilot タブグループ | ✅ 使用中 |
| `demo-07-result.png` / `demo-07-result-click-links.png` | 結果（一覧のみ / クリックして確認） | ✅ 使用中 |
| `demo-09-remote-setting.png` / `demo-10-...png` / `demo-11-...png` | リモート HTML プレビュー（WSL） | ✅ 使用中 |
| `demo-08-doctor.png` | `/browser-use:doctor` の出力 | ❌ 未撮影（記事は画像なしで成立） |

次に試すと記事が強くなるもの: `/dashboard` を使ったログイン済みセッションの再利用、拡張機能の Permission settings（`block` / `always allow`）、WSL セッションでの Browser Use、`dataStorage` を `global` にしたとき。手順は下の Part B / C を参照してください。

以下は、撮影前に書いた元の手順です（ファイル名は記事の最終版と異なる箇所があります）。

## 撮影前チェック

- [ ] VS Code が **1.147 以降**（Help > About で確認）
- [ ] ダークテーマ、ウィンドウ幅は広め
- [ ] Chrome（または Edge）に、**ログイン済みの個人サイトを開いたままにしない**（タブ・ブックマーク・拡張機能アイコンの写り込みに注意）
- [ ] Node.js 22 以上（`node -v`）。WSL の場合は **Windows 側と WSL 側の両方**で確認
- [ ] 検証用のダミーアカウント / テスト用サイトを用意（実アカウントで撮らない）
- [ ] `.env`・トークン・社内 URL・メールアドレスが映る画面を開いていない
- [ ] 通知（Teams / Slack / メール）をオフにする

## 全体の流れ

| # | やること | 撮るもの | 記事内の位置 |
| - | -------- | -------- | ------------ |
| 1 | 拡張機能を入れる | demo-01 | 設定と使い方: 1. ブラウザ拡張を入れる |
| 2 | VS Code の設定をオン → 再起動 | demo-02 | 2. VS Code の設定をオンにして再起動する |
| 3 | `/plugin enable browser-use` | demo-03 | 3. ローカルのセッションでプラグインを有効にする |
| 4 | ブラウザ操作を依頼 | demo-04 | 4. ブラウザの作業を頼む |
| 5 | 許可ダイアログ・権限設定 | demo-05, demo-06 | 5. サイトへのアクセスを許可する |
| 6 | 結果を確認 | demo-07 | 6. 結果を確認する |
| 7 | `/browser-use:doctor` | demo-08 | 7. うまくいかないとき |
| 8 | リモート HTML プレビュー | demo-09, 10, 11 | リモート HTML のプレビュー |

## Part A: Browser Use

### 準備: 動作確認用のローカルページを用意する

ログイン不要の localhost ページで試すのが安全です。

```bash
mkdir -p ~/demo-browser-use && cd ~/demo-browser-use
python3 -m http.server 3000
```

`index.html` は、ナビゲーションが2〜3個あるだけの簡単なページで構いません。

### 1. 拡張機能のインストール → `demo-01-install-extension.png`

1. Chrome Web Store で「GitHub Copilot」（提供元: GitHub）を開く
2. **撮影タイミング**: 「Chrome に追加」を押す**直前**、または追加後の「Chrome から削除」表示になった状態
3. 写すもの: 拡張機能名・提供元（GitHub）・バージョン
4. 写り込み注意: ブラウザのプロフィール名・アカウントのアイコン

### 2. 設定をオン → `demo-02-enable-setting.png`

1. VS Code の設定（`Ctrl+,`）で `browser use` を検索
2. `chat.agentHost.browserUse.enabled` にチェックを入れる
3. **撮影タイミング**: チェックを入れた**直後**の画面（設定名と説明文が両方見える状態）
4. VS Code を再起動する（再起動後に次へ進む）

### 3. プラグインを有効化 → `demo-03-plugin-enable.png`

1. **自分のマシン上**のローカル Copilot セッションを開く（リモートや Cloud ではない）
2. チャット入力欄に `/plugin enable browser-use` を入力して送信
3. **撮影タイミング**: コマンドを実行して、有効になった旨の応答が出た直後

> 補足: GitHub Docs（IDE 向け）には、設定をオンにするだけで使えるように読める記載もあります。
> `/plugin enable browser-use` が不要だった / エラーになった場合は、その旨を記事に追記してください。

### 4. 依頼を送る → `demo-04-prompt.png`

次のプロンプトを送ります（ログイン不要・データを変更しない内容）。

```text
Open my app at localhost:3000, check the navigation, and capture a screenshot.
Do not submit any forms or change any data.
```

**撮影タイミング**: 送信直後、エージェントが動き始めた画面（ブラウザ側のタブが開く瞬間も撮れると◎）

### 5. 許可ダイアログ → `demo-05-approval.png` / `demo-06-extension-permissions.png`

1. **demo-05**: 初めてのサイトにアクセスするときに出る許可の確認画面。**ダイアログが出た瞬間**に撮る（許可を押す前）
   - 許可ダイアログが出ない場合: 拡張機能の設定で、そのドメインがすでに「always allow」になっていないか確認
   - Edge / Chrome の拡張機能アイコン（ツールバー）から開く形の場合は、アイコンを含めて撮る
2. **demo-06**: 拡張機能の設定ページ（ブラウザ権限）。`require approval` / `always allow` / `block` が選べる画面
   - 写り込み注意: 設定済みの他サイトのドメイン一覧に、個人のサイトが並んでいないか

### 6. 結果 → `demo-07-result.png`

1. エージェントの応答（確認したナビゲーションの内容、取得したスクリーンショットの有無）が見える状態
2. **撮影タイミング**: エージェントが完了して、最終の応答が出たあと
3. 写り込み注意: スクリーンショットに写ったページに個人情報がないこと

### 7. doctor → `demo-08-doctor.png`

1. 次のコマンドを実行する

```text
/browser-use:doctor
```

2. **撮影タイミング**: 診断結果（passed / warnings / failures など）が出たあと
3. もし「コマンドが認識されない」場合は、その画面も撮っておく（microsoft/vscode#349865 と同じ症状なら、記事の注意書きの裏付けになる）

## Part B: 記事に書ける追加検証（任意だが強い）

記事の「確認できていないこと」を、ここで埋めます。結果は記事に ✅ / ⚠️ で追記します。

| 確認したいこと | 手順 | 結果の書き先 |
| -------------- | ---- | ------------ |
| **WSL で動くか** | WSL にいる VS Code（Remote - WSL）で Browser Use を試す。拡張機能アイコンが **Connected** か **Not connected** かを撮る | 「始める前に確認すること」の warn ブロック、「確認できていないこと」 |
| **Windows 側のみで動くか** | WSL を使わず、Windows ネイティブの VS Code で同じ手順を試す | 同上（WSL との比較） |
| **ログイン済みセッションの再利用** | テスト用アカウントでログインしたサイトを開いたまま、「このページのタイトルを教えて」と依頼。ログイン状態のページが読めるか | 「統合ブラウザと Browser Use」の表 |
| **サイトごとのルール** | 拡張機能の設定で `block` にしたドメインへのアクセスを依頼し、拒否されるか | 「任せる前に決めておきたい4つのこと」 |
| **認証エラー時の振る舞い**（#336321 の観点） | 認証が失敗する状況を意図的に作り（例: トークンなしで GitHub のツールを呼ばせる）、ブラウザで回避しようとしないか。プロンプトに「認証エラーなら止まって」と書いた場合の違いも比べる | 「任せる前に決めておきたい4つのこと」の 4 |
| **サインイン画面での挙動** | ログインが必要なテスト用ページを開かせて、認証情報の入力をエージェントが止まって待つか | 「許可を求められたとき」 |

## Part C: リモート HTML プレビュー

### 準備: リモート側に HTML を置く

WSL / SSH / Dev Container のいずれかで、CSS・JS・画像を相対パスで読み込む HTML を用意します。

```bash
mkdir -p ~/demo-remote-html && cd ~/demo-remote-html
cat > index.html <<'EOF'
<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <title>Remote HTML Preview</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <h1>Remote HTML Preview</h1>
  <p id="msg">JS が読み込まれていません</p>
  <script src="script.js"></script>
</body>
</html>
EOF
echo 'body{font-family:sans-serif;background:#eef6ff}h1{color:#007acc}' > style.css
echo 'document.getElementById("msg").textContent = "script.js が読み込まれました";' > script.js
```

### 8. 設定 → `demo-09-remote-setting.png`

1. `workbench.browser.enableRemoteProxy` を検索してオンにする
2. `workbench.browser.dataStorage` が `default` のままであることも確認（`global` ではないこと）
3. **撮影タイミング**: オンにした直後の設定画面

### 9. 右クリック → `demo-10-open-in-integrated-browser.png`

1. **リモートのワークスペース**（SSH / WSL / Dev Container）を開く
2. Explorer で `index.html` を右クリック → **Open in Integrated Browser**
3. **撮影タイミング**: 右クリックメニューが開いて、該当項目が見えている状態
4. 写り込み注意: Explorer のほかのフォルダ名（個人プロジェクト名など）

### 10. プレビュー表示 → `demo-11-remote-html-preview.png`

1. 統合ブラウザで開いた画面
2. **写すもの**: アドレスバーが `file://` のまま / 左下か右上のリモートインジケーター / **CSS が適用**（背景が薄い青）/ **JS が実行**（「script.js が読み込まれました」の表示）
3. これで「参照されるスクリプト・スタイルもリモートから読み込まれる」という公式の記述を、実機で裏付けられる

### 追加で確認できること（任意）

| 確認したいこと | 手順 | 結果の書き先 |
| -------------- | ---- | ------------ |
| Restricted Mode での挙動 | フォルダを信頼せずに開いて、同じ手順を試す。開けない / 警告が出るか | 「知っておきたい条件」 |
| `dataStorage` が `global` のとき | 設定を `global` に変えて、リモートの HTML が開けなくなるか | 「使い方」の 1 |
| Agents ウィンドウから | リモートの Agent Host のセッションで、エージェントに HTML を書かせて、右クリックから開く | 「リモート HTML のプレビュー」 |

## 撮影後の作業

- [ ] 11 枚を `images/` に配置（ファイル名を記事と一致させる）
- [ ] 個人情報・URL・アカウントの写り込みがないか全画像を目視確認
- [ ] 「確認できていないこと」の節を、検証結果で書き換える（試せたものは ✅ に）
- [ ] WSL の結果を、「始める前に確認すること」の warn ブロックに反映する
- [ ] `git add` → push して raw URL を有効化
- [ ] 画像が記事プレビューで表示されることを確認
- [ ] front matter の `ignorePublish` を `false` に戻す
- [ ] [article-qiita.md](./article-qiita.md) 冒頭の HTML コメント（TODO を含む）を削除

## 画像だけ差し替えたいとき

同名のファイルを `images/` に上書きして push すれば、記事側の URL 変更は不要です。解説画像（`img-00` 〜 `img-05`）は GPT Image 2.5 で生成したものなので、作り直す場合も同じファイル名で保存してください。
