# VS Code 1.149 Model router 設定エディタ デモ手順と撮影メモ

記事 [article-qiita.md](./article-qiita.md) に入れた実機スクリーンショットの一覧と、残りの確認項目です。
画像は撮影済みで、記事に入れてあります。差し替えるときは、`images/` に**同じファイル名**で上書きして push すれば表示されます。

- 画像保存先: `./images/`
- 画像URL形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-model-router-gui/images/<ファイル名>`
- 解説図（`img-00` 〜 `img-03`）は GPT Image で生成済み
- レビュー用: [article-preview.md](./article-preview.md)（画像をローカル参照に置き換えたもの。`python3 make-preview.py` で `article-qiita.md` から作り直せる）

> ⚠️ **公開前の注意**: 画像を GitHub に push するまで raw URL は 404 になります。記事公開前に必ず画像を先に push してください。
> 記事の frontmatter は `ignorePublish: true` にしてあります。画像を push して確認できたら `false` に変えてください。

## デモ環境

検証用のリポジトリ: **[srohoman-bot/Model-Router-Demo](https://github.com/srohoman-bot/Model-Router-Demo)**（小さな Todo API。軽い依頼と重い依頼の両方が作れるように、不具合を2つ入れてある）

- フォームに入れる値、依頼文（Q1〜Q3 / E1 / H1〜H2）、記録表は、リポジトリの `docs/DEMO.md` にあります
- 撮影に使ったルーターの Name は `daily-driver-DEMO`（できたファイルは `daily-driver-demo.model-router.yaml`）

## 記事に使った画像（確定版）

| ファイル名 | 元のスクショ（撮影時刻） | 内容 | 記事内の位置 |
| ---------- | ------------------------ | ---- | ------------ |
| `demo-01-enable-setting.png` | 19:46:36 | 設定エディタで `chat.copilot.modelRouter.enabled` を検索してオン（赤枠） | 作る 0 |
| `demo-02-manage-language-models.png` | 19:47:44 | コマンドパレットで `Chat: Manage Language Models`（赤枠） | 作る 1 |
| `demo-02b-model-routers-tab.png` | 19:48:06 | Language Models 画面。Model Routers タブ（赤枠） | 作る 1 |
| `demo-03-model-routers-list.png` | 19:48:18 | Model Routers タブの一覧（過去のルーターも並んでいる） | 作る 1 |
| `demo-04-add-router-button.png` | 19:48:33 | Add Router ボタン（赤枠） | 作る 2 |
| `demo-05-form-routes.png` | 19:50:55 | 3つの route を入力したフォーム（赤枠） | 作る 2 |
| `demo-05b-create-button.png` | 19:51:07 | Create ボタン（赤枠） | 作る 2 |
| `demo-06-router-created-list.png` | 19:51:51 | Create 後の一覧。`daily-driver-DEMO` | 作る 3 |
| `demo-07-generated-yaml.png` | 20:05:33 | フォームが書いた YAML。`switching: auto`（赤枠）は Route switching をオンにした後の状態 | 作る 3 / Route switching |
| `demo-08-picker-routers-tab.png` | 19:54:32 | モデルピッカーの Routers タブ | 選ぶ |
| `demo-08b-picker-search.png` | 19:55:52 | 検索欄に `Daily` | 選ぶ |
| `demo-09a-details-button.png` | 19:54:50 | Details ボタン（赤枠） | 選ぶ |
| `demo-09-router-details.png` | 19:54:58 | Details（route・effort・Route switching: Off） | 選ぶ |
| `demo-14-default-model-setting.png` | 19:57:04 | `chat.defaultModel` の行（赤枠） | 選ぶ |
| `demo-10a-routing-line-quick.png` | 19:58:20 | 軽い質問のルーティング行（quick・Haiku 4.5） | ルーティング行 |
| `demo-10b-routing-line-deep.png` | 20:01:39 | 重い依頼のルーティング行（deep・Opus 5.5・High） | ルーティング行 |
| `demo-11a-decisions-quick.png` | 20:02:45 | 判断パネル（quick 0.88） | ルーティング行 |
| `demo-11b-decisions-deep.png` | 20:02:03 | 判断パネル（deep 0.99） | ルーティング行 |
| `demo-12-route-switching-toggle.png` | 20:03:17 | Route switching オン（赤枠） | Route switching |
| `demo-13a-more-actions-menu.png` | 20:03:31 | More Actions のメニュー | フォームの先 |
| `demo-13-edit-with-ai.png` | 20:05:58 | Edit with AI…（赤枠） | フォームの先 |
| `demo-13b-model-router-skill-input.png` | 20:06:06 | `/model-router In daily-driver-demo.model-router.yaml,` が入った入力欄 | フォームの先 |
| `demo-15a-when-removed.png` | 20:07:08 | `deep` の `when` を消した YAML（赤波線・問題 1 件） | フォームの先 |
| `demo-15b-edit-with-ai-result.png` | 20:08:44 | Edit with AI の結果（`when` と `examples` が足された） | フォームの先 |

## 撮影順（実際に行った流れ）

1. `Chat: Manage Language Models` → **Model Routers** → **Add Router** で `daily-driver-DEMO` を作る（Create）
2. 生成された YAML を確認する（`display-name`、小文字のファイル名、正確なモデル ID）
3. モデルピッカーの **Routers** タブ → **Details**、検索、`chat.defaultModel` を設定
4. 新しいチャットで、軽い質問（Q3）→ 重い依頼（H1）を送り、ルーティング行と判断パネルを確認
5. **Route switching** をオンにして、YAML に `switching: auto` が入ることを確認
6. **Edit with AI**：`deep` の `when` を消して保存 → `/model-router` を送って直させる

## 記事に反映した、実機で分かったこと

- フォームは、Name を `display-name` に入れ、ファイル名は**小文字**にする
- フォームは `model` を正確な ID（`claude-sonnet-5.5` など）で書く。Effort が `Default` の route には `effort` の行が入らない
- Q3（正規表現の意味）→ quick 0.88、決定 1.205 秒。H1（バグ調査と修正）→ deep 0.99、決定 947 ms
- 判断パネルの「Sent with the message」に、ワークスペース名とリポジトリ名（`Workspace: Model-Router-Demo (srohoman-bot/Model-Router-Demo)`）が出る
- Edit with AI は、続きを書かずに送っても、無効な route（`when` なし）だけを直して、残りを聞き返す。表示は「Claude Sonnet 5.5 · 18.7 credits · 44s」

## まだ確かめていないこと（やれば記事に足せる）

- [ ] **Route switching が実際に切り替わるか**: オンにした新しいチャットで、Q3 → `続けて` → H2 → Q1 の順に送り、点数を記録する（記事は Issue の報告を紹介しているだけ）
- [ ] **迷う依頼の点数**: 記事は「迷う依頼の点数は未検証」と書いている。リポジトリの E1（`完了済みの todo を一括で消す DELETE /todos/completed を足して。テストも1つお願い。`）や Q2 を送って、everyday / quick / deep の点数を記録する
- [ ] **`chat.defaultModel` が効くか**: `demo-14` は `model-router:daily-driver-DEMO`（大文字）。ファイル名は小文字の `daily-driver-demo.model-router.yaml`。新しいチャットが最初からルーターで始まるか、大文字・小文字でどうなるかを確かめる
- [ ] **Fix with AI**: `when` を消したルーターの More Actions に出る **Fix with AI**（記事は公式ドキュメントの記述として紹介している。画像なし）
- [ ] **フォームの上部（Name / Description）**: `demo-05` は route の部分だけ。空のフォームで、Name・Description の欄が見える画像があれば、`demo-04b-form-top.png` などで追加できる
- [ ] 同じ名前で Add Router すると作成できないか / route に Name を付けずに同じモデルを2つ使うと Create が失敗するか
- [ ] フォームの **Edit… > Save** で、YAML のコメントが消えるか（[#351168](https://github.com/microsoft/vscode/issues/351168)）
- [ ] VS Code のバージョン（Stable / Insiders）を `Help > About` で確認して、記事の「対象」に書く

## 公開前のチェック

- [ ] **ユーザー名の映り込み**: `demo-14-default-model-setting.png`（`C:\Users\<ユーザー名>\AppData\...`）と `demo-07-generated-yaml.png`（パンくずの `C:\Users\<ユーザー名>\.agents\...`）に、Windows のユーザー名が写っている。気になるなら、ぼかすか撮り直す
- [ ] `demo-03` などに、過去の検証用ルーター名（`Daily DriverTEST`、`demo-router`）が並んでいる。問題なければそのまま
- [ ] `ignorePublish` を `false` に変える
- [ ] 画像を push して、raw URL が表示されることを確認する

## 差し替え・追加の手順

1. 撮影した画像を、**半角英数のファイル名**で `images/` に保存する（上の表のファイル名にそろえる）
2. `python3 make-preview.py` でプレビューを作り直して確認する
3. `git add vscode-1-149-model-router-gui && git commit && git push`
4. ブラウザで raw URL を開いて、画像が表示されることを確認する
