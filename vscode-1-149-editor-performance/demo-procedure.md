# VS Code 1.149 エディタ性能（WebAssembly ハイライト ＋ GPU レンダリング）デモ手順と撮影メモ

記事 [article-qiita.md](./article-qiita.md) に入れる実機スクリーンショットの撮影手順と、実測値の記録欄です。

- 画像保存先: `./images/`
- 画像URL形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/<ファイル名>`
- 解説図（`img-00` 〜 `img-03`）は生成済みで、`images/` に入っています
- 実機スクリーンショット（`demo-01` 〜 `demo-08`）は**未撮影**です。記事には、下の表のファイル名で URL を書いてあります。**同じファイル名で `images/` に保存して push すれば表示されます**（記事側の書き換えは不要）

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで、raw URL は 404 になります。記事公開前に、画像を先に push してください
> - 記事の front matter は `ignorePublish: true` にしてあります。実測値を入れ終えたら `false` に変えてください
> - 記事内の `【要記入】` が 0 件になるまで公開しないでください（`grep -n "【要記入" article-qiita.md` で確認）

## 記事に使う画像の一覧

| ファイル名 | 種類 | 記事内の位置 | 内容 | 状態 |
| ---------- | ---- | ------------ | ---- | ---- |
| `img-00-tldr-overview.png` | 解説図 | TL;DR | 3つのカード（色付け・描画・測る） | ✅ 生成済み |
| `img-01-textmate-wasm.png` | 解説図 | ① WebAssembly ハイライト | JS 版と Wasm 版の処理の流れ | ✅ 生成済み |
| `img-02-dom-vs-gpu.png` | 解説図 | ② GPU レンダリング | DOM 描画と GPU 描画の比較 | ✅ 生成済み |
| `img-03-decision-flow.png` | 解説図 | どっちから試す？ | 重さの原因で選ぶ判断フロー | ✅ 生成済み |
| `demo-01-textmate-setting.png` | 実機 | ① 有効にする | `editor.textMateWebAssembly` にチェック | ⬜ 未撮影 |
| `demo-02-textmate-output-log.png` | 実機 | ① 有効にする | Output > Window のログ | ⬜ 未撮影 |
| `demo-03-force-retokenize.png` | 実機 | ① 巨大ファイルで比べる | `Developer: Force Retokenize` | ⬜ 未撮影 |
| `demo-04-highlight-progress.png` | 実機 | ① 巨大ファイルで比べる | 開いて数秒後の色付きの範囲（off / on） | ⬜ 未撮影 |
| `demo-05-gpu-setting.png` | 実機 | ② 有効にする | `editor.experimentalGpuAcceleration` を on | ⬜ 未撮影 |
| `demo-06-gpu-console-true.png` | 実機 | ② 有効にする | Console の確認コードが `true` | ⬜ 未撮影 |
| `demo-07-gpu-process-explorer.png` | 実機 | ② 長い行で比べる | Process Explorer の CPU（off / on） | ⬜ 未撮影 |
| `demo-08-cjk-caret-compare.png` | 実機 | 海外と GitHub で出ている報告 | `mixed.md` のカーソル位置（off / on） | ⬜ 未撮影 |

撮れなかった画像は、記事の該当する `![...](...)` の1行を削除してください（文章だけでも成立するようにしてあります）。

## 撮影前のチェック

- [ ] VS Code は **1.149 以降**（`Help > About` で確認。バージョンと commit が分かる画面を1枚撮っておくと安心）
- [ ] 個人情報・ユーザー名（パスに含まれるもの）・通知・他のタブ・メニューバーが映り込んでいない
- [ ] ダークテーマ、ウィンドウ幅は広め（全画像で揃える。目安 1200〜1400px）
- [ ] 1枚で「何が分かるか」を1つに絞る
- [ ] 保存するファイル名は ASCII のみ
- [ ] 実測の前に、**拡張機能を無効にした専用プロファイル**を作る（`Profiles: Create Profile`）。拡張機能の影響を減らすため
- [ ] 他のアプリを閉じる。電源につなぐ。ノート PC は、省電力モードをオフにする
- [ ] 検証環境（OS / CPU / メモリ / GPU / ディスプレイの解像度とリフレッシュレート / 表示倍率）をメモする → 記事の「検証環境」表に入れる

## 事前準備

### 検証用ファイルを作る

```bash
cd vscode-1-149-editor-performance
python3 generate_test_files.py ./perf-testdata
```

期待する出力（私の環境で確認済み）:

```text
huge.ts           8.1 MB   200,000 行  最長 67 文字
longlines.js     11.7 MB     2,020 行  最長 5,913 文字
mixed.md          0.0 MB        52 行  最長 63 文字
```

`perf-testdata/` は計測用です。**コミットしないでください**（`.gitignore` には入れていないので、`git add` の対象に注意）。

### 設定の初期状態

`settings.json` を開いて、2つの設定が**入っていない**（= 既定）ことを確認します。

```json
{
  "editor.wordWrap": "off"
}
```

- `editor.textMateWebAssembly`: 未設定（`false`）
- `editor.experimentalGpuAcceleration`: 未設定（`off`）

## 手順 A: WebAssembly ハイライト

### A-1. 設定を入れる（`demo-01` / `demo-02`）

1. 設定画面（Ctrl+,）で `editor.textMateWebAssembly` を検索する
2. **📸 `demo-01-textmate-setting.png`**: チェックを入れた状態の設定画面（`Experimental` タグが見える位置で）
3. コマンドパレットで `Developer: Reload Window` を実行する
4. `View > Output`（Ctrl+Shift+U）を開き、右上のドロップダウンで **Window** を選ぶ
5. **📸 `demo-02-textmate-output-log.png`**: `[TextMate] using the WebAssembly build of vscode-textmate` が見える状態
   - 出ないとき: 設定が `true` か、Reload Window をしたかを確認。検索欄に `TextMate` と入れると絞れる

### A-2. 従来版（off）の計測

1. `editor.textMateWebAssembly` を **`false`** にして `Developer: Reload Window`
2. Output > Window に WebAssembly のログが**出ていない**ことを確認する
3. `perf-testdata/huge.ts` を開く
4. **📸 `demo-04-highlight-progress.png`（off 側）**: **開いた直後から数秒後**の画面。ファイルの末尾付近までスクロールしておくと、色が付いていない範囲が見える
   - 同じ「経過秒数」で on 側も撮る（例: ファイルを開いて 5 秒後）。撮るタイミングを、ストップウォッチで揃える
   - 色が付く速さが速くて差が見えないときは、この画像は使わず、記事の `![...](...demo-04...)` の1行を削除する
5. ファイルを開き直して、コマンドパレットから `Developer: Force Retokenize` を実行する
6. **📸 `demo-03-force-retokenize.png`**: コマンドパレットに `Developer: Force Retokenize` が見えている画面
7. 実行してから、ウィンドウが操作できるようになるまでの秒数を、ストップウォッチで測る（画面は固まるので、タイマーは別のデバイスか画面録画で）
8. 3回測って、記事の表に書く

| `huge.ts` | 1回目（秒） | 2回目（秒） | 3回目（秒） | 平均 |
| --- | --- | --- | --- | --- |
| `false`（従来） |  |  |  |  |
| `true`（WebAssembly） |  |  |  |  |

### A-3. WebAssembly 版（on）の計測

1. `editor.textMateWebAssembly` を **`true`** にして `Developer: Reload Window`
2. Output > Window にログが出ていることを確認する
3. A-2 の手順 3〜8 を、同じ条件で繰り返す
4. **📸 `demo-04-highlight-progress.png`（on 側）**: A-2 と同じ経過秒数の画面。off と on を**1枚に並べて**（画像編集で左右に結合）保存する

### A-4. 追加で測りたいとき（任意）

- 言語を変えて比べる: `generate_test_files.py` の出力は TypeScript だけ。CSS や JSON など、公式のグラフで伸びが小さかった言語の大きいファイルでも測ると、記事の説得力が上がる
- `Developer: Startup Performance` で起動時間を比べる（PR では、文法の読み込みが 35 ms → 52 ms になると書かれていた）

## 手順 B: GPU レンダリング

### B-1. 設定を入れる（`demo-05` / `demo-06`）

1. 設定画面で `editor.experimentalGpuAcceleration` を検索する
2. 値を **`on`** にする。**📸 `demo-05-gpu-setting.png`**: 値が `on` になっている設定画面（ドロップダウンに `off` / `on` / `editorView` が見える状態だと、記事の説明と合う）
3. `Help > Toggle Developer Tools` を開き、**Console** タブで次を実行する

   ```js
   !!document.querySelector('.editorView-experimental-canvas')
   ```

4. **📸 `demo-06-gpu-console-true.png`**: 結果が `true` の Console
   - `false` のとき: 新しい描画が起動せず、DOM に戻っている。Console にエラーが出ていれば、それも撮っておく（記事に「自分の環境では動かなかった」と書く材料になる）

### B-2. 長い行のファイルで計測（`demo-07`）

測る前に、両方の条件で次をそろえる。

- ウィンドウの大きさ、フォントサイズ、ズームレベル
- `perf-testdata/longlines.js` を開き、**他のエディタは閉じる**
- `editor.wordWrap` は `off`

**off（DOM 描画）**

1. `editor.experimentalGpuAcceleration` を `off` にする（再読み込みは不要）
2. `Developer: Open Process Explorer` を開いて、VS Code の横に並べる
3. エディタをクリックして、**Page Down を5秒間押しっぱなし**にする。その間の `window`（レンダラー）の CPU % を読む
4. 3回繰り返して、表に書く

**on（GPU 描画）**

1. `editor.experimentalGpuAcceleration` を `on` にする
2. B-1 の Console 確認で `true` を確認する
3. 上の 2〜4 を同じ条件で繰り返す

**📸 `demo-07-gpu-process-explorer.png`**: スクロール中に、Process Explorer の CPU が見える画面。off と on を**1枚に並べて**保存する

| `longlines.js`（スクロール中の CPU %） | 1回目 | 2回目 | 3回目 | 平均 |
| --- | --- | --- | --- | --- |
| `off`（DOM） |  |  |  |  |
| `on`（GPU） |  |  |  |  |

### B-3. fps も見たいとき（任意）

Developer Tools の `⋮` メニュー → `More tools` → `Rendering` → **Frame Rendering Stats** を有効にすると、fps が画面の隅に出ます。

- Electron の Developer Tools に項目が出ないときは、`Performance` タブで 5 秒間録画して、メインスレッドの使用時間を比べる
- ディスプレイが 60 Hz だと、どちらも 60 fps に張り付く可能性がある。その場合は fps ではなく CPU 時間の差を書く
- 画面録画（GIF / MP4）が撮れたら、記事に貼ると分かりやすい（Qiita は動画の直接アップロードに対応していないので、GIF にして `images/` に置く）

## 手順 C: 日本語混在行のカーソル位置（`demo-08`）

[microsoft/vscode#351715](https://github.com/microsoft/vscode/issues/351715) の再現確認です。

1. `perf-testdata/mixed.md` を開く
2. `editor.experimentalGpuAcceleration` を **`off`** にする。いずれかの行の末尾（End キー）にカーソルを置いて、**カーソルが最後の文字の直後にある**ことを確認する
3. **`on`** に切り替えて、同じ行の末尾にカーソルを置く
4. カーソルが英字の途中に来る、文字がにじむ、といった差があるか見る
5. **📸 `demo-08-cjk-caret-compare.png`**: 同じ行の末尾にカーソルを置いた画面を、off と on で**拡大して**撮り、左右に並べる
   - ずれが出なかったときも、その画面を撮る。記事の `【要記入】` に「自分の環境では出なかった」と書ける
6. 環境情報も記録する: フォント（`editor.fontFamily`）、`editor.fontSize`、`window.zoomLevel`、OS の表示倍率（Windows の「拡大/縮小」）
   - Issue では、**Windows の 125% 表示と小数のフォントサイズ**の組み合わせで再現したと書かれている。100% のときと、125% のときの両方で試すと、記事に書ける内容が増える

あわせて、文字のにじみ（[#351651](https://github.com/microsoft/vscode/issues/351651)）も目視で確認します。Windows や Linux で、off と on の文字を拡大して見比べてください（グレースケールのアンチエイリアスと ClearType の差）。

## 撮影後の作業

- [ ] 画像を `images/` に、記事と**同じファイル名**で保存する
- [ ] 記事の `【要記入】` を埋める（検証環境の表、`huge.ts` の表、`longlines.js` の表、感想、CJK の確認結果、常用するかどうか、まとめの一言）
- [ ] 公式の数字と、自分の実測値が混ざっていないか確認する（実測は表と【要記入】の箇所だけ）
- [ ] 実測の結果が公式と大きく違う場合は、その理由（GPU・ディスプレイ・OS）を書く
- [ ] 画像を commit して push してから、記事を公開する
- [ ] front matter の `ignorePublish` を `false` に変更する
- [ ] 公開後、Qiita のアドベントカレンダー（3日目）に記事を紐付ける

## 元に戻す

撮影が終わったら、設定を元に戻しておきます。

```json
{
  "editor.textMateWebAssembly": false,
  "editor.experimentalGpuAcceleration": "off"
}
```

`editor.textMateWebAssembly` を戻したあとは、`Developer: Reload Window` が必要です。`perf-testdata/` も削除してください。
