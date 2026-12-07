# 「When chat is the wrong UI」Canvas デモ手順・スクショ撮影ガイド

記事 [article-qiita.md](./article-qiita.md) のデモ手順と、スクショ撮影の記録です。
**2026/12/7 に `demo-01` 〜 `demo-06` を撮影して、記事に反映済みです。** 再撮影するときは、`images/` に**同じファイル名**で上書きすれば、記事側はそのまま差し替わります。

- レビュー用: [article-preview.md](./article-preview.md)（画像をローカル参照に置き換えたもの。`python3 make-preview.py` で `article-qiita.md` から作り直せる）
- 画像保存先: `./images/`
- 画像 URL 形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/<ファイル名>`
- ファイル名は半角英数と `-` のみ（日本語名は raw URL で崩れることがある）

> ⚠️ **公開前の注意**: 画像を GitHub に push するまで raw URL は 404 になります。記事公開前に、必ず**画像を先に push**してください。

## 画像の一覧

| ファイル名 | 状態 | 記事内の位置 | 撮るタイミング |
| ---------- | ---- | ------------ | -------------- |
| `img-00-tldr-overview.png` | ✅ 生成済み（GPT Image） | TL;DR | - |
| `img-01-canvas-architecture.png` | ✅ 生成済み（GPT Image） | Canvas は「小さなフルスタックアプリ」 | - |
| `img-02-agent-as-tool.png` | ✅ 生成済み（GPT Image） | 「エージェントを道具にしない」 | - |
| `img-03-workflow-gates.png` | ✅ 生成済み（GPT Image） | ワークフロー全体を Canvas にする | - |
| `demo-01-connect4-prompt.png` | ✅ 撮影済み | デモ 1 | プロンプトと、作成完了の報告（60.2 クレジット）が見える画面 |
| `demo-02-connect4-board.png` | ✅ 撮影済み | デモ 1 | 自分の駒（赤）を 1 つ置いた盤面。「エージェントの番です」の表示 |
| `demo-03-connect4-agent-move.png` | ✅ 撮影済み | デモ 1 | エージェントがアクションで黄色を打った直後（チャットの返答つき） |
| `demo-04-git-panel.png` | ✅ 撮影済み | デモ 2 | Git パネルの全体と、作成の報告（63 クレジット） |
| `demo-04b-git-panel-stage.png` | ✅ 撮影済み | デモ 2 | ファイルを選んで diff を表示。「選択をステージ」とメッセージ欄が赤枠 |
| `demo-04c-git-panel-committed.png` | ✅ 撮影済み | デモ 2 | 「コミットしました (5e6bc3c)。」の表示 |
| `demo-05-credits-chat-3runs.png` | ✅ 撮影済み（3 枚を縦に結合） | デモ 2 | チャットで 3 回頼んだときの消費（7.6 / 3.2 / 3.4 クレジット） |
| `demo-06-sqlite-viewer.png` | ✅ 撮影済み（パスの一部をぼかし済み） | デモ 3 | テーブル一覧、SQL、結果の表、作成の報告（47.4 クレジット） |

元のスクショは `images/_original/`（`.gitignore` 済み）に退避してあります。`demo-06` は、Windows のユーザー名がパスに映っていたため、その部分をぼかしています。

画像の差し替えは、同じファイル名で上書きするだけです。

## 実施結果の記録（2026/12/7）

| 項目 | 結果 |
| ---- | ---- |
| Connect 4 の作成 | 48 ステップ・3 分 23 秒・**60.2 クレジット**（Claude Sonnet 5.5）。アクションは `get_state` / `drop_piece` / `new_game`。作成中の動作確認で、アクション呼び出しが 1 回失敗してリトライした |
| Connect 4 の対戦 | 「あなたの番です」と伝えると、エージェントが `drop_piece` で真ん中の列に打った |
| チャットで「変更を確認して、コミットしておいて」 | **3 回**実施（Claude Haiku 4.5）: 7.6 / 3.2 / 3.4 クレジット（合計 14.2、1 回あたり約 4.7） |
| Git パネルの作成 | 33 ステップ・3 分 29 秒・**63 クレジット**（Claude Sonnet 5.5）。アクションは `get_status` / `get_diff` の 2 つ |
| Git パネルの操作 | ステージ・コミットは **0 クレジット**（AI への問い合わせなし）。`extension.json` をコミット（`5e6bc3c`） |
| SQLite ビューアの作成 | 17 ステップ・2 分 26 秒・**47.4 クレジット**（Claude Sonnet 5.5）。1 回の指示で動いた。生成時の確認で `DELETE FROM` が拒否された |
| 損益分岐 | 63 ÷ 4.7 ≒ 13.3 → **14 回目から元が取れる** |

**記事に書いた注意点**:

- チャット（Haiku 4.5）と Canvas の作成（Sonnet 5.5）で、**モデルが違う**
- チャットの対象は「1 行足しただけ」の軽い変更
- Canvas の操作（0 クレジット）は、パネルでの実コミットを 1 回確認した（5 回の繰り返しはしていない）。使用量ページの画面は撮っていない
- Workspace スコープで作ったので、Canvas 自身のファイル 7 個がパネルの変更一覧に出た

## 事前準備

- [ ] VS Code を最新に更新（`Help > About` でバージョンを控える。記事の「1.142 時点」の記述と合うか確認）
- [ ] `chat.canvases.enabled` を ON（変更したら**新しいセッション**を作る）
- [ ] 新しいセッションの**ハーネスが Copilot** になっている（Local / Claude / Codex では動かない）
- [ ] 検証用リポジトリ **[srohoman-bot/canvas-chat-wrong-ui-demo](https://github.com/srohoman-bot/canvas-chat-wrong-ui-demo)**（**private**）をクローンして、VS Code で開く（Git パネルで実際にコミットするので、**本番リポジトリは使わない**）

  ```bash
  git clone https://github.com/srohoman-bot/canvas-chat-wrong-ui-demo.git
  cd canvas-chat-wrong-ui-demo
  code .
  ```

- [ ] 構築済みの環境（2026/12/7 に構築。スクリプトの動作は確認済み）

  | パス | 内容 |
  | ---- | ---- |
  | `a.txt` `b.txt` `c.txt` | デモ 2 で変更・コミットする対象（各 1 行のベースライン） |
  | `sample.db` | デモ 3 用。`articles` テーブル 6 行（`published` 3 / `review` 1 / `draft` 2） |
  | `scripts/make-change.sh [ファイル]` | 未コミットの変更を 1 つ作る（既定は `a.txt`） |
  | `scripts/reset.sh` | タグ `demo-baseline` の状態に戻す（変更・コミットを破棄。`.github/extensions/` は残す） |
  | `scripts/make_sample_db.py` | `sample.db` を作り直す |
  | `.vscode/settings.json` | `chat.canvases.enabled: true`（**設定を反映するには新しいセッションが必要**） |

- [ ] 撮影の前に `./scripts/reset.sh` で、ベースラインの状態にそろえる
- [ ] `sample.db` が壊れたら `python3 scripts/make_sample_db.py` で作り直す（`sqlite3` コマンドが無い環境でも、Python だけで動く）
- [ ] 画面は**ダークテーマ・ウィンドウ幅は広め**（Canvas とチャットが横並びで読める幅）
- [ ] AI クレジットの使用量を見られる画面を用意する（GitHub の Billing / 使用量ページなど。**撮影前に、どこで見るかを決める**）
- [ ] 個人情報・API キー・トークン・**メールアドレス**・Organization 名が映り込まないか確認（映るならぼかす / トリミング）

## デモ 1: Connect 4 でエージェントと対戦する（→ `demo-01` 〜 `demo-03`）

1. 新しい Copilot ハーネスのセッションを開く
2. チャットに次のプロンプトを貼る（**まだ送信しない**）

   ```text
   /create-canvas Connect 4 の Canvas を作って。
   - 私がボードをクリックして駒を置ける
   - エージェントが、アクションで自分の手を打てる
   - 勝敗が決まったら、画面に結果を表示する
   ```

3. 📸 **`demo-01-connect4-prompt.png`**: プロンプトを入力した状態のチャット欄
4. 送信する。Canvas が作られてチャットの横に開くまで待つ
5. 盤面の列をクリックして、自分の駒を 1〜2 個置く
6. 📸 **`demo-02-connect4-board.png`**: 開いた Canvas と、自分の駒が置かれた盤面
7. チャットで「あなたの番です。Canvas のアクションで打ってください」と送る
8. 📸 **`demo-03-connect4-agent-move.png`**: エージェントが打った直後。**チャットの返答（アクションを呼んだ様子）と盤面が同時に写る**ようにする

**記録するもの**:

- [ ] エージェントは、指示どおりアクションで手を打てたか
- [ ] 1 手にかかった時間（体感で OK）
- [ ] 作成にかかった時間と、消費したクレジット（デモ 2 の比較にも使う）
- [ ] うまくいかなかった点（あれば、そのまま書く）

## デモ 2: 「stage and commit」をボタンにする（→ `demo-04` / `demo-05`）

### 2-A. 基準を取る（チャットで頼む。実施は 3 回）

1. `./scripts/reset.sh` でベースラインに戻す
2. ターミナルで `./scripts/make-change.sh` を実行して、`a.txt` に未コミットの変更を作る
3. チャットで「変更を確認して、コミットしておいて」と頼む
4. 「`make-change.sh` → チャットで依頼」を繰り返す（今回は 3 回）
5. 各回の応答の右下に出る消費クレジット（例: `Claude Haiku 4.5 • 7.6 credits`）を記録する（📸 → `demo-05-credits-chat-3runs.png`）。**モデル名も控える**

### 2-B. Canvas を作る

1. 新しいセッション（または同じセッション）で、次のプロンプトを送る

   ```text
   /create-canvas Git 操作パネルの Canvas を作って。
   - 変更ファイルの一覧と、ファイルごとの diff を表示する
   - チェックを入れたファイルだけをステージできる
   - コミットメッセージを入力して、コミットボタンで確定できる
   - git の操作は、この画面のボタンだけで完結させる
   - reset や force push のような破壊的な操作は入れない
   ```

2. 作成が終わったら、**作成にかかった AI クレジットの消費**を記録する（これが作成コスト）
3. 生成された `extension.mjs` を一度読む。`git reset` / `push` / `clean` などの**破壊的なコマンドが入っていない**ことを確認する
4. `./scripts/make-change.sh` で `a.txt` に変更を作ってから、Canvas を開く
5. 📸 **`demo-04-git-panel.png`**: パネルの全体と、作成の報告（消費クレジット）
6. 📸 **`demo-04b-git-panel-stage.png`**: ファイルを選んで diff を表示し、「選択をステージ」を押す
7. 📸 **`demo-04c-git-panel-committed.png`**: コミットして「コミットしました (...)」が出た状態

### 2-C. Canvas で操作する

1. `./scripts/reset.sh` でベースラインに戻す（`.github/extensions/` は消えないようにしてあるので、作った Canvas は残る）
2. `./scripts/make-change.sh` で変更を作り、パネルで、ファイルにチェック → メッセージを入力 → コミットボタン、を繰り返す
3. 消費が 0 のままか確認する（応答の消費表示は出ない。気になれば使用量ページで確認する。違ったら、そのまま書く）

### 2-D. 比較して撮る

1. 3 つの値を表にする（下の記入欄を参照）
2. 📸 **`demo-05-credits-compare.png`**: 使用量ページに、チャット 5 回 / Canvas 作成 / Canvas 5 回の消費が分かる画面（時間帯で区別できるように、**撮影の順番は 2-A → 2-B → 2-C**）
   - 1 枚に収まらなければ、メモ（表）を画像にしてもよい。ただし、その場合は記事に「自分で計測して表にした」と書く

**測定のしかた（記録用。今回の値は「実施結果の記録」を参照）**

| 方法 | 回数 | 消費 | 1 回あたり | 備考 |
| ---- | ---- | ---- | ---------- | ---- |
| チャットで頼む（2-A） | | | | モデル名も控える |
| Canvas を作る（2-B・1 回だけ） | 1 | | - | 作成にかかった時間も控える |
| Canvas のボタン（2-C） | | | | |

損益分岐 = 作成コスト ÷（チャット 1 回あたり − Canvas 1 回あたり）= **　　回**

## デモ 3: SQLite ビューアを作る（→ `demo-06`）

1. 検証用リポジトリのルート（`sample.db` がある場所）で、新しいセッションを開く
2. 次のプロンプトを送る

   ```text
   /create-canvas SQLite ビューアの Canvas を作って。
   - ./sample.db を開いて、テーブル一覧を左に表示する
   - SQL を入力して実行し、結果を表で表示する
   - 読み取り専用（SELECT だけ実行できる）にする
   ```

3. Canvas が開いたら、`select * from articles where status = 'published';` を実行する
4. 📸 **`demo-06-sqlite-viewer.png`**: テーブル一覧、SQL 入力欄、結果の表が 1 枚に入っている画面
5. （任意）`delete from articles;` を実行して、**拒否される**ことを確かめ、📸 `demo-06b-sqlite-readonly-rejected.png` として撮る（撮れたら、記事のデモ 3 に差し込む。撮っていない間は、記事は「生成時の確認で拒否された」という書き方にしてある）

**記録するもの**:

- [x] 1 回の指示で作れたか → 作れた（47.4 クレジット）
- [ ] 読み取り専用の制限が、自分の操作でも効いているか（任意）

## 記事の本文を直すポイント

- [x] デモ 1 の感想を、実際の挙動で書いた
- [x] デモ 2 の測定値を、表にした
- [ ] 追加で撮ると説得力が上がるもの（任意）: ① 使用量ページで、パネル操作の前後で消費が変わっていない画面（0 クレジットの裏取り）、② SQLite の `DELETE` が拒否される画面（`demo-06b`）、③ チャットを Sonnet 5.5 で頼んだ場合の消費（モデルを揃えた比較）
- [ ] 記事冒頭の注意書き（`chat.canvases.enabled`、1.142 時点の Preview）が、撮影した VS Code のバージョンと合っているか見直す

## 公開前チェック

- [x] 画像（`img-00` 〜 `img-03`、`demo-01` 〜 `demo-06`）が `images/` に揃っている
- [ ] 画像を GitHub に **push 済み**（raw URL が 200 になる）
- [x] 画面に個人情報・トークン・メールアドレス・Organization 名が映っていない（`demo-06` のパスはぼかし済み。確認済み）
- [x] 記事に TODO コメントが残っていない
- [ ] ブログ原文（[When chat is the wrong UI](https://github.blog/ai-and-ml/github-copilot/when-chat-is-the-wrong-ui/)）の記述と、記事の要約が食い違っていない
- [ ] 末尾の宣伝セクションのイベント日時・URL が、公開日時点で最新（connpass を確認）
- [ ] 記事に、アドカレ 7 日目の挨拶とカレンダーへの紐付け（公開後に Qiita 側で）が入っている

## 画像の生成について

`img-00` 〜 `img-03` は、GPT Image の画像生成ツールで作成しました。描画する日本語テキストをプロンプトに正確に列挙すると、誤字が出にくいです。作り直すときは、同じファイル名で上書きしてください。

| ファイル名 | 描いた内容 |
| ---------- | ---------- |
| `img-00-tldr-overview.png` | チャットだけの作業 → Canvas の流れ |
| `img-01-canvas-architecture.png` | あなた / 画面 / サーバー側 / エージェントの関係 |
| `img-02-agent-as-tool.png` | 毎回頼む場合と、一度だけ作らせる場合のコスト比較 |
| `img-03-workflow-gates.png` | 6 ステップのうち、エージェントが進める区間と人が承認する区間（※承認の位置は筆者のイメージ） |
