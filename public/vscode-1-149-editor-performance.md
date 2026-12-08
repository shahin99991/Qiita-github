---
title: VS Code 1.149からエディタが軽くなる！？GPU 描画と WebAssembly ハイライトの設定方法と公式の測定まとめ
tags:
  - VSCode
  - パフォーマンス
  - WebAssembly
  - Rust
  - GPU
private: false
updated_at: '2026-12-08T19:41:42+09:00'
id: e55faa315d644e9f0491
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ8日目のロホマン シャヒンです！
この記事は、[VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops) の８日目です。

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

2026年12月2日にリリースされた **VS Code 1.149** に、エディタそのものを速くする Experimental 設定が2つ入りました。

- `editor.textMateWebAssembly`: シンタックスハイライトを WebAssembly 版にする
- `editor.experimentalGpuAcceleration`: エディタの描画を DOM ではなく GPU にする

この記事では、設定のしかたと、**公式が出している測定結果**をコンパクトにまとめます。2つとも、私の環境で設定を有効にするところまで試しました。

:::note warn
どちらも Experimental なので、設定名や挙動は今後変わるかもしれません。2026年12月8日に、公式リリースノートと microsoft/vscode の情報を確認して書いています（VS Code 1.149.0）。
:::

## 2つの設定は、速くする場所が違う

| | 色付け | 描画 |
| --- | --- | --- |
| 設定 | `editor.textMateWebAssembly` | `editor.experimentalGpuAcceleration` |
| 内容 | TextMate 文法のトークン化を、Rust ポートの WebAssembly 版にする | DOM の代わりに GPU でエディタを描く |
| 効く場面 | 大きいファイルで、全体に色が付くまで | 重い画面のスクロール |
| 反映 | `Developer: Reload Window` が必要 | 設定した瞬間に切り替わる |

## ① WebAssembly ハイライト

コードの色付けは、[vscode-textmate](https://github.com/microsoft/vscode-textmate) が TextMate 文法の正規表現（Oniguruma）を回して行っています。1.149 では、この Rust ポートを WebAssembly にした版を選べます。

![従来の JavaScript 版と、新しい WebAssembly 版のハイライト処理を並べた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/img-01-textmate-wasm.png)

*解説図は GPT Image 2.5 の画像生成ツールで作成しました。*

### 公式の測定

リリースノートでは、**色は従来と同じで、多くの言語で 2〜3 倍速く、行ごとのメモリは約半分**とされています。速くなった理由は、Rust への移植より、Oniguruma に入れた改良のほうが大きいそうです。

採用された PR（[microsoft/vscode#351000](https://github.com/microsoft/vscode/pull/351000)）に、もう少し詳しい数字が載っていました。測定は Apple M5 Pro の macOS 版 VS Code です。

| 測ったもの | 従来 → WebAssembly |
| --- | --- |
| ファイルを開いて、全行のトークン化が終わるまで（8言語・8ファイル） | 35.7 秒 → 18.8 秒（**1.9 倍**） |
| `Developer: Force Retokenize`（同じ 8 ファイル） | 21.2 秒 → 9.7 秒（**2.2 倍**） |
| 201,040 行の `typescript.js` | 26.1 秒 → 14.5 秒 |
| `typescript.js` の全行のハイライト状態 | 約 130 MB → 約 70 MB |

言語ごとの伸びは、Node.js で測ると CSS が 1.3 倍、C++ が 1.5 倍、Rust が 3.1 倍です。CSS や C++ は正規表現の処理に時間の大半を使うので、伸びが小さくなります。コストは、製品サイズの増加が約 786 KB。ハイライトの出力も、109 個の fixture と 14 個の大きいファイルで、従来と差がないことが確認されています。

### 有効にしてみた

設定画面（`Ctrl+,`）で `editor.textMateWebAssembly` を検索します。説明文にも「Requires a window reload」と書いてあります。

![Settings で editor.textMateWebAssembly を検索した画面。チェックが外れている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/demo-01-setting-off.png)

チェックを入れます。`settings.json` なら、こう書くだけです。

```json:settings.json
{
  "editor.textMateWebAssembly": true
}
```

![editor.textMateWebAssembly にチェックを入れた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/demo-02-setting-on.png)

この設定はウィンドウの起動時に1回だけ読まれるので、コマンドパレットから `Developer: Reload Window` を実行します。

![コマンドパレットで Developer: Reload Window を実行する画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/demo-03-reload-window.png)

効いているかは、Output パネルで確認できます。右上のドロップダウンから **Window** を選びます。

![Output パネルのドロップダウンで Window を選ぶ画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/demo-04-output-window.png)

次のログが出ていれば、WebAssembly 版で動いています！

![Output の Window に、WebAssembly 版の vscode-textmate を使っているログが出た画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/demo-05-output-log.png)

```text
[TextMate] using the WebAssembly build of vscode-textmate
```

ハイライトが従来と違って見えるファイルがあれば、公式は Issue で報告してほしいとのことです。

## ② GPU レンダリング

普段のエディタは、DOM（HTML の要素）で描かれています。1行が長いほど、必要な要素が増えます。GPU レンダリングは、Rust を WebAssembly にした描画の仕組みで、これを GPU に任せます。

![DOM 描画と GPU 描画の違いを左右に並べた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/img-02-dom-vs-gpu.png)

*解説図は GPT Image 2.5 の画像生成ツールで作成しました。*

### 公式の測定

最初に、公式はこう断っています。**普通のファイルでは、体感は変わりません。** DOM 描画は元から速くて、公式の動画でもどちらも 120 fps です。変わるのは、1フレームあたりの仕事量です。測定は MacBook Pro（M5 Pro / 120 Hz）です。

| 条件 | DOM 描画 | GPU 描画 |
| --- | --- | --- |
| 通常ファイルのスクロール（CPU 時間） | 基準 | **27% 減** |
| 長い行・折り返しなしのスクロール（CPU 時間） | 基準 | **57% 減** |
| 5K 相当のウィンドウに、細かいコードを敷き詰めてスクロール | 120 fps | 120 fps（CPU 時間は半分） |
| 同じ画面で、スクロールバーをドラッグ | 68 fps | **115 fps** |
| 同じ画面で、メインスレッドを 4 倍遅くする | 43 fps | **114 fps** |

下の2行は、フォント 10 px の画面に、空白の表示・ブラケットのガイド・インレイヒント・数千件の検索ヒットを全部重ねた条件です。描くものが多いほど差が開く、というのが公式の説明でした。ちなみに、スクロールバーをドラッグして毎フレーム新しい画面を出すときだけは、GPU 描画のほうが GPU 時間を多く使うとも書かれています。

### 有効にしてみた

設定画面で `editor.experimentalGpuAcceleration` を検索すると、`off`（既定）・`on`・`editorView` の3つから選べます。`on` を選びます。

![editor.experimentalGpuAcceleration のドロップダウンで on を選ぶ画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/demo-06-gpu-setting-options.png)

![editor.experimentalGpuAcceleration が on になった画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/demo-07-gpu-setting-on.png)

ちなみに、この設定で検索すると、Glyph Cache・Incremental Rendering・Overscan という `editorView` 向けの関連設定も並んで出てきました。リリースノートには出てこない設定ですが、どんどん調整できる土台が育っている感じがして、ちょっとワクワクします。

`settings.json` なら、こう書くだけです。

```json:settings.json
{
  "editor.experimentalGpuAcceleration": "on"
}
```

再読み込みは要りません。開いているエディタが、その場で新しい描画に切り替わります。描画に失敗したウィンドウは、再読み込みするまで DOM 描画に戻ります。

## 試す前に知っておきたい既知の問題

GPU 描画は、リリース直後に microsoft/vscode の Issue でいろいろ報告が出ていました。

| 報告 | 内容 | 状態（12/8 時点） |
| --- | --- | --- |
| [#351651](https://github.com/microsoft/vscode/issues/351651) | 文字がにじむ（ClearType ではなく、グレースケールのアンチエイリアスで描かれていた） | Closed |
| [#351715](https://github.com/microsoft/vscode/issues/351715) | 日本語・中国語と英数字が混ざる行で、文字がカーソルや選択範囲とずれる | Closed |
| [#351726](https://github.com/microsoft/vscode/issues/351726) | Jupyter ノートブックのコードセルで、表示が崩れる | Closed |
| [#351522](https://github.com/microsoft/vscode/issues/351522) | DOM 描画との差異の一覧 | Open |

上の3件は、12/4 の **Insiders に修正が入りました**（報告者からも直ったという返信がついています）。Stable の 1.149.0 には、まだ入っていません。日本語で書くことが多い人は、Insiders で試すか、次の Stable を待つのが安心だと思います。

## どっちから試す？

![重さの原因から、どの設定を試すかを選ぶ判断フロー図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-149-editor-performance/images/img-03-decision-flow.png)

*解説図は GPT Image 2.5 の画像生成ツールで作成しました。*

- 大きいファイルで、色が付くまでが遅い → `editor.textMateWebAssembly`
- 1行が長いファイルのスクロールが重い → `editor.experimentalGpuAcceleration`

気に入らなければ、元に戻せます（ハイライトのほうは Reload Window も忘れずに）。

```json:settings.json
{
  "editor.textMateWebAssembly": false,
  "editor.experimentalGpuAcceleration": "off"
}
```

### それでも重いときは、まず「測る」

今回の2つは、エディタ本体の中身を速くする設定です。でも「VS Code が重い」原因は、拡張機能やファイル監視、TypeScript の読み込みにあることも多いんですよね。

そんなときは、先日書いた [海外で話題！「VS Codeが重い」を軽くする方法。まず測って、効く順に削る（2026年11月版）](https://qiita.com/shahin0809/items/46b64d3f76c9a4440298) が使えます。Process Explorer で重いプロセスを見つけて、拡張機能を Extension Bisect で絞り込む流れを、私の WSL 環境で実際に測りながらまとめました（`extension-host` が 724 MB あった、というところからスタートしています）。「原因を特定してから、新しい設定を試す」の順番だと、今回の設定の効果も見えやすくなると思います。

## まとめ

- `editor.textMateWebAssembly` は、色はそのままでハイライトを速くする設定。公式は多くの言語で 2〜3 倍、PR の VS Code 実測は 1.9〜2.2 倍。有効化には Reload Window が必要
- `editor.experimentalGpuAcceleration` は、重い画面で CPU の仕事を減らす設定。普通のファイルでは、公式も体感差はないと書いている
- GPU 描画の文字のにじみや日本語混在行のずれは、Insiders で修正済み。Stable への反映待ち
- 数字はどれも公式の測定環境のものなので、気になる方は自分の環境でも比べてみてください

## 参考

- [Visual Studio Code 1.149](https://code.visualstudio.com/updates/v1_149)
- [microsoft/vscode#351000 Adopt the WebAssembly build of vscode-textmate behind an experimental setting](https://github.com/microsoft/vscode/pull/351000)
- [microsoft/vscode-textmate#315 Add a Rust port of vscode-textmate under rust/](https://github.com/microsoft/vscode-textmate/pull/315)
- [microsoft/vscode#351651](https://github.com/microsoft/vscode/issues/351651) / [#351715](https://github.com/microsoft/vscode/issues/351715) / [#351726](https://github.com/microsoft/vscode/issues/351726) / [#351522](https://github.com/microsoft/vscode/issues/351522)

## 📣 Microsoft Student Ambassadorsよりイベントのお知らせ

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを2つ紹介させてください。どちらも参加無料です。

### 12/9(水) MS Tech Camp #26：GitHubを学ぼう

**学生・初学者向けの GitHub 勉強会**です（社会人の方も参加できます）。GitHub の基本と全体像、GH-900 とキャリアの話、学生目線の GH-900 ＆ GH-300 合格体験談、現場で活きる GitHub 活用術まで、約70分で一気に学べます。私も、オープニングと合格体験談で登壇します。

- 日時: 2026年12月9日(水) 21:00〜22:15
- 形式: オンライン（Microsoft Teams）、参加費無料
- 参加方法: カメラ OFF・ミュートでOK。質問は Teams のチャットで受け付けます
- 🔗 [MS Tech Camp #26 GitHubを学ぼう（connpass）](https://mspjp.connpass.com/event/412037/)

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot のモデル選びやコスパ、Metrics Viewer の進化、サポート業務での使い方など、10分 LT 2本と、25分のセッション2本をお届けします。初参加の方も、聞くだけの方も大歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

※ 内容やタイムテーブルは、変更になる場合があります。最新の情報は、各 connpass のページを確認してください。
