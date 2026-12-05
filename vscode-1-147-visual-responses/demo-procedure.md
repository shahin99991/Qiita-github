# VS Code 1.147 Visual chat responses ＋ 画面添付 撮影メモ（更新版）

記事 [article-qiita.md](./article-qiita.md) に使った実機スクリーンショットと、**デモ用コードベースの作り方**、撮り直すときの手順です。
スクショは 2026/12/05 に撮影し、`images/demo-XX-*.png` として記事に入れてあります。**同じファイル名で上書きすれば、記事側の URL は変えなくて済みます**。

## 0. 検証環境

| 項目 | 内容 |
| ---- | ---- |
| 検証用リポジトリ | [srohoman-bot/Visual-chat-responses-Demo](https://github.com/srohoman-bot/Visual-chat-responses-Demo) |
| ワークスペース | リモート（`/workspaces/Visual-chat-responses-Demo`）。タイトルバーにクラウドのアイコン、入力欄は「Chat with Copilot Cloud」、モデルは Auto |
| ブラウザ | 手元の Windows の Chrome（`file:///C:/Users/.../web/index.html`）。画面添付はこのウィンドウを撮った |
| ウィンドウ | **Agents ウィンドウ** |
| 設定 | `chat.htmlPreview.enabled`・`chat.nativeComponents.enabled`・`chat.appWindowScreenshots.enabled` が、いずれも**オン**（`demo-01`・`demo-01b`・`demo-18`） |

`chat.appWindowScreenshots.enabled` は、Stable の既定ではオフのはずです。既定のままオンだったのか、実験（experiment）で有効になったのかは、切り分けていません。

## 1. デモ用コードベースを用意する

デモ専用のリポジトリを用意してあります。**[srohoman-bot/Visual-chat-responses-Demo](https://github.com/srohoman-bot/Visual-chat-responses-Demo)**（動作確認済み。依存パッケージなし）。ここで検証と撮影を行います。

```bash
git clone https://github.com/srohoman-bot/Visual-chat-responses-Demo.git
cd Visual-chat-responses-Demo
code .
```

構成は次のとおりです。

```text
Visual-chat-responses-Demo/
├─ bench/results.json     … デモ1（/vscode-ui）の材料。フルビルドと差分ビルドの5回分の時間
├─ docs/cache-options.md  … デモ2（/html-preview）の材料。2つのキャッシュ方式のメモ
├─ web/
│  ├─ index.html          … デモ3（画面添付）の材料。料金プランのカード2枚
│  └─ style.css           … わざとレイアウトを崩してある（Team の「購入する」が価格に重なる）
├─ scripts/median.js      … デモ1の正解（中央値）を計算する
├─ PROMPTS.md             … 3つのデモのプロンプト集（この MD と同じ内容）
└─ package.json           … npm run start / median / reset
```

| ファイル | 仕込み | 期待する動き |
| -------- | ------ | ------------ |
| `bench/results.json` | 5回分の `full` / `incremental` | 中央値は full 12.4 s / incremental 1.8 s（-85.5%）。`npm run median` で確認できる。`/vscode-ui` の `Metric` と `BarChart` で見せやすい |
| `docs/cache-options.md` | ファイルキャッシュ vs リモートキャッシュ | `/html-preview` の比較表・図・折りたたみで見せやすい |
| `web/style.css` | `.cta` が `position: absolute; left: 110px` | Team カードの価格「¥1,200」に、ボタンが重なる（Free は重ならない） |

| コマンド | 内容 |
| -------- | ---- |
| `npm run start` | `web/` を `http://localhost:8080` で配信（`python3 -m http.server`）。ブラウザで開いて崩れを確認する |
| `npm run median` | デモ1の正解（中央値）を表示する |
| `npm run reset` | `web/style.css` を崩れた状態に戻す。デモ3を撮り直すときに使う |

### 崩れを確認する

`npm run start` のあと、`http://localhost:8080` をブラウザ（Chrome / Edge）で開きます（`web/index.html` を直接開いてもOK）。

ウィンドウ幅 760px 前後で、Team カードの「購入する」が価格に重なるのが見えれば OK です。**ブラウザのウィンドウ幅は、画面添付のデモでもそのまま使います**。

### 検証用リポジトリで気をつけること

- 検証でエージェントに直させるのは `web/style.css` だけです（デモ3）。デモ1・2は「ファイルは変更しないで」を添えます
- 撮り直すたびに `npm run reset`（`git checkout -- web/style.css`）で戻します。コミットが必要な変更が出たら、検証ごとにブランチを切ると履歴が汚れません
- 他アプリのウィンドウを撮るので、このリポジトリの外のウィンドウ（通知・別タブ）の映り込みに注意します

## 2. 撮影済みのスクリーンショット

| ファイル名 | 内容 | 記事内の位置 |
| ---------- | ---- | ------------ |
| `demo-01-settings-html-preview.png` | `chat.htmlPreview` を検索。Enabled にチェック | 設定：1.147 では既定オフ、1.148 から既定オン |
| `demo-01b-settings-native-components.png` | `chat.nativeComponents` を検索。Enabled にチェック、Experimental | 同上 |
| `demo-03-vscode-ui-result.png` | `/vscode-ui` の返答（Metric と棒グラフ） | デモ：ビルド時間の前後比較を棒グラフで |
| `demo-05-vscode-ui-unit-attr.png` | 書式違反を頼んだが、`unit="s"` で正しく描画された | わざと書式違反をさせてみた |
| `demo-06-html-preview-result.png` | `/html-preview` の返答（比較表と SVG の図） | デモ：2つのキャッシュ方式を比較する |
| `demo-07-html-preview-context-menu.png` | プレビューの右クリック。Cut / Paste も出ている | プレビューの操作 |
| `demo-07a-menu-open-preview.png` | メニューで Open Preview を選択（赤枠） | 未使用（予備） |
| `demo-07b-menu-show-source.png` | メニューで Show Source を選択（赤枠） | 未使用（予備） |
| `demo-07c-menu-save-html.png` | メニューで Save HTML... を選択（赤枠） | 未使用（予備） |
| `demo-08-html-preview-open-preview.png` | Open Preview で開いた HTML Preview タブ | Open Preview：大きな画面で読む |
| `demo-09-html-preview-show-source.png` | Show Source で見えた SVG のソース（テーマ変数） | Show Source で、元の HTML を見る |
| `demo-10-html-preview-save-dialog.png` | Save Sanitized HTML Preview（OK / Show Local） | Save HTML：保存するときは「Sanitized」 |
| `demo-11-bug-page-browser.png` | ブラウザで開いた崩れたページ | デモ：崩れたレイアウトを、画面ごと渡して直してもらう |
| `demo-12-screenshot-add-context.png` | Add Context のメニュー（Screenshot App Window...） | 撮る方法は2つ |
| `demo-13-window-picker.png` | 「Select the window of the app to capture」 | 同上 |
| `demo-14-screenshot-attached.png` | 入力欄に添付ピル（Plans - Google Chrome） | 同上 |
| `demo-15-markup-button.png` | ピル末尾の鉛筆アイコン（赤枠） | Mark Up |
| `demo-16-markup-editor.png` | Edit Screenshot（ペンで赤く囲んだ状態） | Mark Up |
| `demo-17-agent-result.png` | 送信した依頼と、CSS を直した返答 | デモ：崩れたレイアウトを… |
| `demo-18-screenshot-setting.png` | `chat.appWindowScreenshots` を検索。Enabled、Experimental | 使う前の注意 |

## 3. 未撮影（任意で追加すると強くなるもの）

| ファイル名（案） | 撮るもの | 追記する場所 |
| ---------------- | -------- | ------------ |
| `demo-02-slash-candidates.png` | 新しいセッションの入力欄で `/` を打ち、`/vscode-ui` と `/html-preview` が候補に出ている | デモ：ビルド時間の前後比較 |
| `demo-04-vscode-ui-show-source.png` | `/vscode-ui` の返答を右クリック → Show Source でタグが見える | 同上 |
| `demo-19-html-preview-light-theme.png` | テーマをライトにして、同じプレビューを撮る（ダークと並べる） | Show Source のあとの「ライトテーマに切り替えても馴染むはず」の段落 |
| `demo-20-keybinding-tip.png` | ショートカット（`Ctrl+Alt+Shift+S`）を初めて使ったあとに出る「Enable ... in all apps」のヒント | 使う前の注意 |
| `demo-21-after-fix.png` | 直したあとのブラウザ（再読み込み）。ボタンが価格と離れているか | 「ちなみに、直し方は…」の段落 |
| `demo-22-markup-clipboard.png` | クリップボードの画像を貼り付けて、Mark Up する | Mark Up |

## 4. 撮り直すときの手順

1. `npm run reset` で `web/style.css` を崩れた状態に戻す
2. ブラウザを `http://localhost:8080`（`npm run start`）で開く
3. [PROMPTS.md](https://github.com/srohoman-bot/Visual-chat-responses-Demo/blob/main/PROMPTS.md) のプロンプトを順に送る

**デモ1（`/vscode-ui`）**

```text
/vscode-ui bench/results.json を読んで、フルビルドと差分ビルドの時間を比較して。中央値で。ファイルは変更しないで。
```

**デモ1b（書式違反を頼む）**

```text
/vscode-ui bench/results.json の中央値を、棒グラフで見せて。ただし Bar の value には、単位つきの "12.4 s" のような文字列を入れて。ファイルは変更しないで。
```

**デモ2（`/html-preview`）**

```text
/html-preview docs/cache-options.md の2つのキャッシュ方式を、表と図で比較して。ファイルは変更しないで。
```

**デモ3（画面添付）**: Add Context → Screenshot App Window... でブラウザを選ぶ → 鉛筆アイコンで赤く囲む → 次を送る。

```text
添付の画面の、赤丸のところが崩れています。web/style.css を直して、原因を一言で教えて。
```

## 4b. 活用デモ（資格の学習）の撮影メモ（任意）

記事の「活用アイデア：私は「資格の勉強」で使いたい」の3つのプロンプトは、**まだ実行していません**。材料は検証 repo の `study/` にあります（サンプルデータ。実際の試験の結果ではありません）。実行したら、記事の `:::note info`（「まだ実行して出力を確かめてはいません」）を書き換えてください。

| ファイル名（案） | プロンプト | 撮るもの | 確認すること |
| ---------------- | ---------- | -------- | ------------ |
| `demo-23-study-bar-chart.png` | 学1（`/vscode-ui`） | 分野別の正答率の棒グラフと「要復習」の Badge | 正解は 80 / 70 / 90 / 50 / 60。70% 未満は GitHub Actions とセキュリティ。`Bar` の `unit` が `%` になっているか |
| `demo-24-study-flow-diagram.png` | 学2（`/html-preview`） | ブランチの流れの図つき比較 | 図が出たか。Save HTML で保存して、ブラウザで開けるか |
| `demo-25-study-flashcards.png` | 学3（`/html-preview`） | 折りたたみの確認問題 | `details` を開くと答えが見えるか（プレビューの中で開閉できるか） |

プロンプトは [PROMPTS.md](https://github.com/srohoman-bot/Visual-chat-responses-Demo/blob/main/PROMPTS.md) の「活用デモ: 資格の学習」にあります。

## 5. 撮影前後のチェック

- [ ] 個人情報・API キー・トークン・メールアドレス・社内のチャット通知が映り込んでいない
- [ ] **ローカルのパスのユーザー名**（`file:///C:/Users/<名前>/...`）、**ブラウザのタブの列・プロファイル名**が写っていないか。今回の `demo-11` と `demo-16` には、パスとタブが写っている。気になるなら、タブを整理した別ウィンドウで撮り直すか、トリミングする
- [ ] 他アプリのウィンドウを撮った画像は、送信前のサムネイルで写り込みを目視する
- [ ] 画像は `images/` に ASCII のファイル名で置く（日本語・スペースは URL で壊れやすい）
- [ ] push して `main` に入るまで、raw URL は 404 になる

## 6. 画像だけ差し替えたいとき

記事内の URL は変えずに、**同じファイル名で上書きして push** すれば差し替わります。
Qiita 側は画像をキャッシュすることがあるので、反映されないときは、ファイル名にバージョンを付ける（例: `demo-03-vscode-ui-result-v2.png`）か、少し時間を置いてから確認してください。

## 7. 生成画像（GPT Image 2.5）

`images/img-00` 〜 `img-04` は、GPT Image 2.5 で生成した解説画像です。

| ファイル名 | 内容 | 記事内の位置 |
| ---------- | ---- | ------------ |
| `img-00-tldr-overview.png` | TL;DR の概要図（3つの機能） | TL;DR |
| `img-01-two-ways-compare.png` | HTML プレビューとネイティブビジュアルの比較 | 3つの機能を、まず並べて整理する |
| `img-02-html-preview-support.png` | HTML プレビューで動くもの・動かないもの | `/html-preview` |
| `img-03-screenshot-markup-flow.png` | 画面を撮って、Mark Up して、送る4ステップ | 画面を撮って、印をつけて、頼む |
| `img-04-decision-flow.png` | どれで返してもらうかの早見フロー | どっちを使う？ |

記事の内容（既定値の変更など）と合わせて作っています。記事の事実を変えたら、画像の文言も合わせて作り直してください。
