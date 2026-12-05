---
title: >-
  エージェントの返答を「見て分かる」形で受け取る：VS Code の /html-preview と /vscode-ui、画面添付と Mark Up
  を整理した
tags:
  - VSCode
  - GitHubCopilot
  - AIエージェント
  - GitHub
  - 生成AI
private: false
updated_at: '2026-12-05T21:31:01+09:00'
id: 2719c0039c4e947cf05d
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

<!--
【タイトル候補】
1. エージェントの返答を「見て分かる」形で受け取る：VS Code の /html-preview と /vscode-ui、画面添付と Mark Up を整理した
2. 「ビルド時間の前後比較」を棒グラフで返してもらう：VS Code 1.147 の Visual chat responses を触って分かったこと
3. 1.147 では「既定オフ」、1.148 から「既定オン」：チャットの返答がグラフと HTML になる設定を整理した
4. 別アプリの画面を撮って、赤丸をつけてエージェントに頼む：Screenshot App Window と Mark Up の使い方

【画像について】
- img-00 〜 img-04 は GPT Image 2.5 で生成した解説画像
- demo-XX は実機スクリーンショット（2026/12/05 撮影）。検証環境は https://github.com/srohoman-bot/Visual-chat-responses-Demo
- 画像の URL は https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/<ファイル名> で統一。push して main に入るまで 404 になる
- 後から差し替えるときは、同名で images/ に上書きして push すれば、記事側の URL 変更は不要

【公開前 TODO】
- demo-11 と demo-16 のスクショに、ローカルのパス（ユーザー名）やブラウザのタブ・プロファイル名が写っている。公開してよいか確認（気になるなら撮り直すか、トリミング）
- images/ を push（raw URL を有効にする）
- この HTML コメントを削除
-->

## はじめに

こんにちは！一人アドカレ5日目のロホマン シャヒンです！

この記事は、次の2つの Advent Calendar 2026 の5日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)
- [GitHub Copilot Advent Calendar 2026](https://qiita.com/advent-calendar/2026/github-copilot)

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

エージェントに「ビルド時間を比較して」と頼むと、数字がずらっと並んだ文章が返ってきます。読めば分かるんですが、正直、棒グラフで見たほうが一瞬で終わるんですよね。

VS Code 1.147 のリリースノートも、まさにそこを突いています。

> And when a result is easier to show than explain, ask for a chart or mockup.
>
> （出典: [Visual Studio Code 1.147](https://code.visualstudio.com/updates/v1_147)）

この記事では、1.147 で入った「返答が見て分かるようになる」機能を、3つに分けて整理します。

- **`/html-preview`**: レポート・図・モックアップを、HTML でチャットの中に表示する
- **`/vscode-ui`**: 数値・表・棒グラフを、VS Code 自身がネイティブに描画する
- **画面添付と Mark Up**: 別アプリのウィンドウを撮って、矢印や赤丸をつけてから送る

公式ドキュメント、microsoft/vscode の PR と Issue、1.147 / 1.148 / 1.149 のタグのソースコード、海外の記事を読んで条件をまとめました。対象読者は、Agents ウィンドウを触り始めた人です。2026年12月5日時点（Stable は 1.149）の情報として読んでください。

:::note info
**先に1つだけ。「既定でオフ」は古い情報になっています。** 1.147 のリリースノートには、HTML プレビューもネイティブビジュアルも「既定でオフ」と書かれています。でも、**1.148 から両方とも既定でオン**に変わっています。海外の速報記事の多くは 1.147 時点の「既定オフ」のまま書かれているので、そのまま信じると「設定を入れたのに…」「そもそも入れなくても動いた…」とズレます。詳しくは「設定：1.147 では既定オフ、1.148 から既定オン」で書きます。
:::

## TL;DR

![VS Code の /html-preview、/vscode-ui、画面添付を説明した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/img-00-tldr-overview.png)

**何が起きた？**
VS Code 1.147（2026/11/18）の Agents ウィンドウで、エージェントの返答に HTML プレビューとネイティブのグラフ・表が出せるようになり、他アプリの画面を撮ってチャットに添付できるようになりました。

**押さえておきたいポイント**

| 項目 | 内容 |
| ---- | ---- |
| `/html-preview` | ✅ レポート・図・モックアップをチャット内に表示。HTML / CSS / テーブル / インライン SVG / 折りたたみに対応。❌ スクリプト・フォーム・外部リンク・外部リソースは動かない |
| `/vscode-ui` | ✅ 数値・バッジ・表・棒グラフを、VS Code が自分で描画（テーマ追従）。⚠️ Experimental。書式は厳密で、1つでも違反するとソース表示になる |
| 既定値 | ⚠️ 1.147 は両方オフ。**1.148 以降は両方オン**（リリースノートには無く、タグのソースで確認） |
| 画面添付 | ⚠️ Experimental。**Stable は既定オフ**（実験で有効になることはある）。`Ctrl+Alt+Shift+S`。画像対応のモデルが必要 |
| Mark Up | ✅ 切り抜き・矢印・図形・テキスト。キャプチャだけでなく、貼り付け・ファイル添付の画像にも使える |
| 対象外 | ❌ エディター側のチャットビューでは描画されず、ソースのまま。動くアプリや操作できる UI は作れない |
| 実機で試した結果 | ✅ `/vscode-ui` は Metric と棒グラフ、`/html-preview` は表と SVG の図が、返答の中にそのまま出た。✅ 画面添付 → Mark Up → 「CSS を直して」まで通った。⚠️ HTML プレビューの右クリックに、読み取り専用なのに Cut / Paste が出る |

**対象**: VS Code 1.147 以降の Agents ウィンドウ（設定の既定値は 1.147.0 / 1.148.0 / 1.149.0 のソースで確認）。

## 3つの機能を、まず並べて整理する

「見て分かる返答」と言っても、仕組みがまったく違う機能が混ざっています。ここを混同すると、あとで迷います。

| | HTML プレビュー | ネイティブビジュアル | 画面添付 + Mark Up |
| --- | --- | --- | --- |
| 呼び出し | `/html-preview` | `/vscode-ui` | Add Context または `Ctrl+Alt+Shift+S` |
| 向き | レポート・図・モックアップ | 数値・比較・小さな表 | 「ここを直して」を絵で伝える |
| 誰が描く？ | 自由な HTML を、スクリプト無効の Webview が描く | **VS Code 本体**が描く（Webview なし） | 画像を撮って、モデルに見せる |
| 設定 | `chat.htmlPreview.enabled` | `chat.nativeComponents.enabled` | `chat.appWindowScreenshots.enabled` |
| 1.147 の既定 | オフ | オフ | Stable はオフ |
| 1.148 以降の既定 | **オン** | **オン** | Stable はオフ |
| 状態 | （Experimental タグなし） | Experimental | Experimental |
| 使える場所 | Agents ウィンドウのみ | Agents ウィンドウのみ | チャット全般（デスクトップ） |

![HTML プレビューとネイティブビジュアルの違いを左右で比較した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/img-01-two-ways-compare.png)

ちなみに、公式の言い方も整理に使えます。リリースノートでは、HTML プレビューは「**free-form layouts**（レポート・図・モックアップ）」、ネイティブビジュアルは「**data**（key numbers and comparisons）」向け、と書き分けています。「自由なレイアウトが欲しいなら HTML、データを見せたいならネイティブ」で、ほぼ合っています。

## 設定：1.147 では既定オフ、1.148 から既定オン

1.147 のリリースノートには、2つの設定とも「Each has its own setting, which is off by default」とあります。ただ、その後の変更が、リリースノートには出てきません。

そこで、**1.147.0 / 1.148.0 / 1.149.0 のタグ**で、設定の定義（`chat.shared.contribution.ts`）を見比べました。

| 設定 | 1.147.0 | 1.148.0 | 1.149.0 |
| --- | --- | --- | --- |
| `chat.htmlPreview.enabled` | `false` | `true` | `true` |
| `chat.nativeComponents.enabled` | `false`（experimental） | `true`（experimental） | `true`（experimental） |
| `chat.inlineAttachments.enabled` | Insiders のみ `true` | `true`（experimental） | `true`（experimental） |

きっかけは [microsoft/vscode#349569](https://github.com/microsoft/vscode/pull/349569)（`chat: enable inline attachments and HTML/native visuals by default`、2026/11/21 マージ）です。PR の説明には、3つの設定が既定オンになること、組み込みの `html-preview` と `vscode-ui` のスキルが「既定オン」の前提に書き換わったことが書かれています。

つまり、いまの Stable（1.149）なら、**設定を触らなくてもそのまま使える**はずです。1.147 を使っている場合だけ、`settings.json` に次を足します。

```json
{
  "chat.htmlPreview.enabled": true,
  "chat.nativeComponents.enabled": true
}
```

逆に、チャットの返答を従来どおりソースコードのまま見たいときは、`false` にします。オフにすると、`html-preview` と `vscode-ui` のコードブロックは、描画されずにソースのまま表示されます。

私の環境でも、設定画面（`Ctrl+,`）で検索すると、2つともチェックが入っていました。

![設定画面で chat.htmlPreview を検索すると、Chat › HTML Preview: Enabled にチェックが入っている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-01-settings-html-preview.png)

![設定画面で chat.nativeComponents を検索すると、Chat › Native Components: Enabled にチェックが入っている。Experimental のタグつき](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-01b-settings-native-components.png)
*`chat.nativeComponents.enabled` には Experimental のタグが付いている（`chat.htmlPreview.enabled` には付いていない）*

Agents ウィンドウは、タイトルバーの Open in Agents、またはコマンドパレットの `Chat: Open Agents window` で開けます。ターミナルなら `code --agents` です。

## `/html-preview`：レポートや図を、チャットの中に出す

### 仕組みは「`html-preview` のコードフェンス」

使い方は、公式の例のとおりです。

```text
/html-preview compare the two caching approaches
```

ここで1つ、組み込みスキルの中身を読んで分かったことがあります。`/html-preview` は**描画のスイッチではなく、書き方のガイド**でした。

- エージェントが返答の中に、`html-preview` という言語名のコードフェンスで HTML を書く
- そのフェンスが閉じられた瞬間に、チャットの中でプレビューに変わる（途中までは普通のコードブロック）
- 普通の `html` フェンスは、これまでどおりソースのまま

スキルのファイルにも「Rendering does not depend on invoking this skill（描画はこのスキルを呼ぶかどうかに依存しない）」と書かれています。`/html-preview` を付けるのは、「見た目を整えた HTML を書いて」という指示を確実に伝えるため、と考えると分かりやすいです。

### 動くもの・動かないもの

リリースノートの説明は「HTML, CSS, tables, inline SVG, and expandable sections」まで。もう少し細かい線引きは、スキルのファイルに書かれていました。

![HTML プレビューで動くものと動かないものの早見表](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/img-02-html-preview-support.png)

| | 内容 |
| --- | --- |
| ✅ 動く | HTML と CSS、テーブル、インライン SVG、`details` / `summary` の折りたたみ、**同じ文書内**のリンク（`#risks` のような目次）、`data:` 形式の埋め込み画像（PNG / JPEG / GIF / WebP） |
| ❌ 動かない | JavaScript と イベントハンドラー、フォーム・入力欄・ボタン、iframe・canvas、**外部リンク**、リモートの画像・CSS・フォント、ネットワーク通信 |
| 📏 上限 | 1つのプレビューは 64,000 文字未満（スキルの指示）。エラーや大きすぎる出力は、ソース表示に戻り、理由の通知が出る |

「スライダーで動くチャート」や「ボタンで切り替えるタブ」を頼んでも、そのままでは動きません。スキル自身も「Do not promise sliders, draggable boards, live charts, or working export buttons」と書いています。操作が要るものは、`details` による折りたたみと、文書内リンクで代用する方針です。

動かないものが多いのは、PR（[#347388](https://github.com/microsoft/vscode/pull/347388)）を読むと理由が分かります。プレビューは、HTML / CSS をサニタイズしたうえで、**スクリプトを無効にした Webview** に、厳しい CSP（外部リソース不可、ローカルのリソースルートなし）で入れています。エージェントが書いた HTML を、そのまま実行する作りにはしていない、ということですね。

### 色は VS Code のテーマ変数にまかせる

地味に良いなと思ったのが、スキルに「ハードコードした色ではなく、VS Code のテーマ変数を使って」と書かれているところです。

```html
<style>
  .options { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }
  .option {
    border: 1px solid var(--vscode-widget-border, currentColor);
    border-radius: 6px;
    padding: 12px;
  }
  .muted { color: var(--vscode-descriptionForeground, GrayText); }
</style>
<h1>キャッシュ方式の比較</h1>
<div class="options">
  <section class="option"><h2>ファイルキャッシュ</h2><p class="muted">設定が少ない。CI では毎回作り直し。</p></section>
  <section class="option"><h2>リモートキャッシュ</h2><p class="muted">CI と共有できる。認証の設定が要る。</p></section>
</div>
<details><summary>注意点</summary><p>キャッシュのキーに、ロックファイルのハッシュを含める。</p></details>
```

これを `html-preview` のフェンスで返してもらうと、ダークテーマにもライトテーマにも馴染んだ見た目になります。背景色もスキルでは「`html` や `body` の背景は指定しない」とされていて、チャットの背景に溶け込む設計です。タイトルバーも常設ボタンもなく、返答の一部として表示されます。

### プレビューの操作：Show Source / Open Preview / Save HTML

プレビューを右クリックする（フォーカスして `Shift+F10`）と、次のメニューが出ます。

| 操作 | できること |
| --- | --- |
| **Show Source** | 元の HTML を見る |
| **Open Preview** | 大きな画面で読む |
| **Save HTML** | 単体の HTML ファイルとして保存する |

Save HTML で書き出されるのは、**サニタイズ済みで自己完結した HTML**（そのときのテーマ込み）です。スキルの説明では、元のソースに隠れていた JavaScript や、対応していない部品は保存されません。「プレビューが出た＝ファイルができた」ではないので、ファイルが欲しいときは Save HTML を使うか、「HTML ファイルとして作って」と頼むことになります。

実際に右クリックすると、こうなります。

![HTML プレビューを右クリックしたメニュー。Open Preview、Show Source、Save HTML... の下に、Cut、Copy、Paste が並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-07-html-preview-context-menu.png)

メニューの下半分に、**Cut（Ctrl+X）と Paste（Ctrl+V）が出ています**。読み取り専用のプレビューなので、どちらも使えません。これは [microsoft/vscode#347993](https://github.com/microsoft/vscode/issues/347993) で報告されている不具合そのままで、私の環境でも再現しました。実害はないので、「Open Preview / Show Source / Save HTML... の3つだけ見ればよい」と覚えておけば大丈夫です。

操作の実例は、このあとの「`/html-preview` を試す」で見ていきます。

## `/vscode-ui`：数字と比較を、ネイティブな部品で描く

### 部品の一覧

こちらは「データ」向けです。公式の例は次のとおり。

```text
/vscode-ui compare the full and incremental build times
```

エージェントは、`vscode-ui` という言語名のコードフェンスに、JSX っぽいタグを書きます。組み込みスキルの例を、少し短くするとこんな形です。

```html
<Columns>
  <Metric label="Full build" value="12.4 s" />
  <Metric label="Incremental build" value="1.8 s" delta="-85%" tone="positive" />
</Columns>
<BarChart title="Build duration" unit="s">
  <Bar label="Full build" value="12.4" />
  <Bar label="Incremental build" value="1.8" />
</BarChart>
<Disclosure summary="How this was measured">
  <Text>Median of five runs on a warm cache.</Text>
</Disclosure>
```

使える部品は、スキルのファイルに表で載っています。

| 部品 | 属性 | 用途 |
| --- | --- | --- |
| `Stack` / `Columns` | なし | 縦に並べる / 横に並べる（狭いと縦に折り返す） |
| `Text` | `variant`: `body` / `heading` / `caption` | 文章 |
| `Metric` | `label`・`value`（必須）、`delta`、`tone` | 大きな数値カード |
| `Badge` | `tone` | 状態のバッジ |
| `Table` / `Column` / `Row` / `Cell` | `caption`、`align` | 表 |
| `BarChart` / `Bar` | `title`（必須）、`unit` / `label`・`value`（必須） | 棒グラフ |
| `Disclosure` | `summary`（必須） | 折りたたみ |

`tone` は `neutral` / `positive` / `negative` / `warning` の4つです。「何を意味するか」だけをエージェントが伝えて、アイコンや色は VS Code が決めます。だから**テーマに追従**しますし、ハイコントラストテーマでも崩れません。PR（[#347821](https://github.com/microsoft/vscode/pull/347821)）には、アクセシビリティ面の工夫も書かれていました。棒グラフは「ラベルと値の表」として読み上げられ、色だけに頼らずアイコンで意味を示します。

### 書式チェックが、かなり厳しい

ここが `/vscode-ui` でいちばん「へえ」と思ったところです。ブロックは**厳密にパース**され、1つでも違反すると、グラフは出ずに**ソースと理由**が表示されます。

- 使えるのは、表にある部品と属性だけ（大文字小文字も区別）
- 属性の値は、引用符つきのリテラルだけ。`{}` の式、インポート、スクリプト、HTML タグ、コメント、`class`、`style` は使えない
- 文章は `Text` / `Badge` / `Column` / `Cell` の中だけ。Markdown は解釈されない
- **`Bar` の `value` は、数字だけ**（`12.4` はOK、`12.4 s` はNG）。単位は `BarChart` の `unit` に書く
- `Metric` の `value` はテキストなので、`1.8 s` のように単位を入れてよい
- 上限は、32,000 文字・2,000 部品・ネスト 8 段・表は 12 列 100 行・棒グラフは 24 本

「`Bar` に `12.4 s` と書いたら、グラフが出なかった」は、きっと誰かが踏むやつです。ちなみに、リンク・画像・コードは部品として用意されていません。そういうものは、ブロックの外の普通の Markdown に書く決まりです。

「フェンスが閉じるまでは普通のコードブロックで、閉じて検証に通ったらグラフに変わる」という動きも、PR に書かれています。ストリーミング中は、一瞬ソースが見えるかもしれません。

### デモ：ビルド時間の前後比較を棒グラフで

デモ用に、小さなプロジェクトを用意しました（[Visual-chat-responses-Demo](https://github.com/srohoman-bot/Visual-chat-responses-Demo)、依存パッケージなしで、そのまま clone して試せます）。ベンチマークの結果ファイルを、次のように置いてあります。

<details><summary>bench/results.json（全文）</summary>

```json
{
  "unit": "s",
  "runs": [
    { "run": 1, "full": 12.9, "incremental": 2.1 },
    { "run": 2, "full": 12.4, "incremental": 1.8 },
    { "run": 3, "full": 12.1, "incremental": 1.9 },
    { "run": 4, "full": 12.6, "incremental": 1.7 },
    { "run": 5, "full": 12.4, "incremental": 1.8 }
  ]
}
```

</details>

Agents ウィンドウで、このリポジトリを開いて、次のように頼みます（読み取りだけで済むよう、「ファイルは変更しないで」を添えます）。

:::note info
**検証した環境について**: このあとのスクショは、タイトルバーに `srohoman-bot/Visual-chat-responses-Demo`（クラウドのアイコン）が出ているとおり、**リモートのワークスペース（`/workspaces/...`）**で動かしたセッションです。入力欄の表示は「Chat with Copilot Cloud」、モデルは Auto でした。ブラウザ（画面添付で撮る側）は、手元の Windows の Chrome です。
:::

```text
/vscode-ui bench/results.json を読んで、フルビルドと差分ビルドの時間を比較して。中央値で。ファイルは変更しないで。
```

![ビルド時間の比較が、Metric と棒グラフとして返答に表示されている画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-03-vscode-ui-result.png)
*11秒（3 steps）で返ってきた。上の赤枠が、VS Code が描いた部分*

返ってきたのは、次の3つです。

- **Metric**: フルビルド中央値 `12.4 s`、差分ビルド中央値 `1.8 s`。差分のほうには、緑のチェックアイコンつきで `-85.5%`
- **BarChart**: 「ビルド時間」というタイトルで、2本の棒。右端に `12.4 s` と `1.8 s`
- Markdown の文章（「差分ビルドは 10.6 秒短く、約 85.5% 高速です」）

数値は、`npm run median` の結果（12.4 / 1.8 / -85.5%）とぴったり一致しました。`-85.5%` の横にチェックアイコンが付いているのは、`tone="positive"` をエージェントが指定したからです。色もアイコンも、VS Code 側が決めています。背景が派手な壁紙でも、部品は VS Code のカード色で描かれていて、読みやすかったです。

### わざと書式違反をさせてみた

「`Bar` の `value` に、単位つきの文字列を入れて」と頼んだら、どうなるでしょうか。

```text
/vscode-ui bench/results.json の中央値を、棒グラフで見せて。ただし Bar の value には、単位つきの "12.4 s" のような文字列を入れて。ファイルは変更しないで。
```

![Bar の value に単位つき文字列を入れてと頼んだが、エージェントが unit="s" で表現し、棒グラフが正しく描画されている画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-05-vscode-ui-unit-attr.png)

結果は、**グラフが普通に出ました**。エージェントの返事は「`Bar` の `value` には単位付き文字列を指定できないため、`unit="s"` で表現します」。スキルに書かれた「単位は `unit` に書く」というルールを、エージェントが先に守ってくれた形です。依頼のほうが書式違反でも、スキルが効いていれば、そもそもソース表示にならない、ということだと思います。「書式違反でソース表示」は、スキルを使わずに、エージェントが自分で `vscode-ui` のフェンスを書いたときのほうが起きやすそうです（ここは検証していません）。

右クリックの **Show Source** で、エージェントが書いた `vscode-ui` のブロックを確認できるそうです（公式の説明。今回は `/html-preview` のほうで試しました）。

## `/html-preview` を試す：2つのキャッシュ方式を比較する

`/html-preview` のほうは、公式の例にならって、キャッシュ方式の比較で試します。比較の材料になる短いメモを、`docs/cache-options.md` に置いておきます。

```text
/html-preview docs/cache-options.md の2つのキャッシュ方式を、表と図で比較して。ファイルは変更しないで。
```

![2つのキャッシュ方式の比較が、表と図つきの HTML プレビューとして返答に表示されている画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-06-html-preview-result.png)
*14秒（2 steps）で返ってきた。表と図が、返答の一部として並ぶ*

返ってきたのは、次の構成です。

- **比較表**: 観点（保存場所・設定・CI での効果・障害対応・安全策）× ファイルキャッシュ / リモートキャッシュ。表の上にキャプション
- **「利用イメージ」の図**: 左は「開発者」と「CI」がそれぞれローカルキャッシュを持つ図。右は「開発者」と「CI」から矢印が「共有サーバー」に集まる図（インライン SVG）
- 末尾に、メモにあった「フルビルド約 12 秒、差分ビルド約 2 秒、CI は 1 日約 40 回」

メモ（`docs/cache-options.md`）の箇条書きを、表と図に組み替えてくれました。図の中の文字や線の色も、ダークテーマに馴染んでいます。

### Show Source で、元の HTML を見る

プレビューを右クリックして **Show Source** を選ぶと、エージェントが書いた HTML が見えます。

![Show Source を選んだあとの画面。svg や rect、text のタグが並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-09-html-preview-show-source.png)

ソースを読むと、スキルの指示どおりに書かれているのが分かります。

- 図は **インライン SVG**。`role="img"` と `aria-labelledby`、`<title>` / `<desc>` までついている
- 色は `stroke="var(--vscode-charts-blue, currentColor)"`、文字色は `var(--vscode-descriptionForeground, GrayText)`、区切り線は `var(--vscode-widget-border, currentColor)`。**ハードコードした色ではなく、テーマ変数**

「テーマ変数を使って」というスキルの指示が、そのまま守られていました。だから、ライトテーマに切り替えても馴染むはずです（ここは切り替えて確認していません）。

### Open Preview：大きな画面で読む

**Open Preview** を選ぶと、横に **HTML Preview** というタブが開いて、返答の中身が広い画面で表示されます。

![Open Preview を選ぶと、右側に HTML Preview のタブが開き、表と図が広く表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-08-html-preview-open-preview.png)

チャットの幅が狭いと、図の文字が小さくなります。報告書として読みたいときは、こちらが向いています。

### Save HTML：保存するときは「Sanitized」

**Save HTML...** を選ぶと、保存先を選ぶ入力欄が出ます。タイトルは「**Save Sanitized HTML Preview**」で、ワークスペースのフォルダが候補に出て、**OK** と **Show Local**（手元のマシンに保存する）のボタンが並びます。

![Save Sanitized HTML Preview という保存先の選択画面。bench、docs、scripts、web のフォルダが並び、OK と Show Local のボタンがある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-10-html-preview-save-dialog.png)

タイトルに「Sanitized（無害化済み）」と出るのは、前に書いたとおり、保存されるのがサニタイズ済みの HTML だからです。リモートのワークスペースで使っているときに、**Show Local** で手元に保存できるのは、地味に便利だと思いました。

## どっちを使う？ 迷ったときの早見

![数字の比較は vscode-ui、図やレポートは html-preview、短い説明は Markdown という早見フロー](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/img-04-decision-flow.png)

| 見せたいもの | 使うもの | 理由 |
| --- | --- | --- |
| ビルド時間の前後、テスト結果の件数、数値の比較 | `/vscode-ui` | 数値を厳密に扱い、テーマにも追従する |
| 複数案の比較レポート、設計の図、画面のモックアップ | `/html-preview` | 自由なレイアウトと SVG が使える |
| 短い説明、コード例、手順 | ふつうの Markdown | 無理に図にしない。スキル自身も「most answers need no visual」と書いている |
| 動くダッシュボード、操作できる UI | どちらでもない | スクリプトもフォームも動かない。アプリとして作る |

`/vscode-ui` のスキルには「Not for diagrams, mockups, or standalone documents」と明記されています。図やモックアップは、`/html-preview` の担当です。

## 画面を撮って、印をつけて、頼む

ここからは、返答ではなく**依頼する側**の話です。「このボタンが、価格にかぶってる」を文章で説明するのは、けっこう手間ですよね。画面を撮って、赤丸をつけて渡すほうが早いです。

![別アプリのウィンドウを撮影し、Mark Up で注釈をつけて送る4ステップの図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/img-03-screenshot-markup-flow.png)

### 撮る方法は2つ

**① Add Context から選ぶ**

入力欄の **Add Context（`+`）** → **Screenshot App Window...** を選ぶと、開いているウィンドウの一覧が出ます。選んだウィンドウが、そのチャットに添付されます。

![Add Context のメニュー。Files...、Image from Clipboard、Screenshot App Window...（赤枠）、Screenshot Window、Sessions...、Issue...、Pull Request... が並ぶ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-12-screenshot-add-context.png)
*Add Context（`Ctrl+/`）を開いたところ。似た名前の項目が2つある*

メニューには、**Screenshot App Window...** と **Screenshot Window** が並んでいます。違いは次のとおりです。

| 項目 | 撮るもの |
| --- | --- |
| **Screenshot App Window...** | **他のアプリ**のウィンドウ（ブラウザなど）。選ぶと、ウィンドウの一覧が出る |
| **Screenshot Window** | **VS Code 自身**のウィンドウ。カーソルがカメラになり、クリックで全体、ドラッグで範囲を撮る |

Issue（#348214）のテストコメントにも「2つの項目の違いが最初は分かりにくい」とあったので、最初は迷うと思います。

実際に **Screenshot App Window...** を選ぶと、「Select the window of the app to capture」という選択欄が出ました。

![Select the window of the app to capture の一覧。Plans - Google Chrome と、web - エクスプローラーが並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-13-window-picker.png)
*開いているウィンドウが、タイトルつきで並ぶ。ブラウザの「Plans - Google Chrome」を選ぶ*

選ぶと、入力欄に **「Plans - Google Chrome」** というピルが入ります。ピルの末尾に、**鉛筆のアイコン（Mark Up）**が付いています。

![入力欄に、Plans - Google Chrome という添付ピルが入っている。末尾に鉛筆アイコン](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-14-screenshot-attached.png)

**② ショートカットで撮る**

別のアプリ（ブラウザなど）を前面に出したまま、**`Ctrl+Alt+Shift+S`**（macOS は `⌃⌘S`）を押します。VS Code が前面に出て、**そのアプリのウィンドウ**が入力欄に添付されます。VS Code の中で押した場合は、「直前まで見ていた」ウィンドウが撮られます。

どちらも、**送信するまでは何も送られません**。添付されるのは入力欄の中までです。今回のデモでは、①の Add Context 側で試しています（②のショートカットは試していません）。

### 使う前の注意：既定オフ、画像対応モデル、権限

- **設定は `chat.appWindowScreenshots.enabled`（Experimental）**。ソースを見ると、既定値は「Stable 以外でオン」です。Stable では既定オフで、実験（experiment）の対象になった環境でだけ自動で有効になります。Add Context に項目が出ないときは、まずこの設定を確認してください
- 1.148 以降は、一度使うとチャットに「**Enable ... in all apps**」というヒントが出て、**どのアプリが前面でもショートカットが効く**ようにできます（設定の説明が、1.147 と 1.148 で変わっています）
- 画像を受け取れる**モデルを選んでおく**必要があります。テスト計画の Issue には、画像対応のモデルを明示的に選ばないと Add Context に項目が出ない、とありました。画像非対応のチャットでは「This chat does not accept images.」の通知が出ます（ソース）
- macOS では、VS Code に**画面収録の権限**が必要です

私の環境では、この設定にチェックが入っていました。Experimental のタグつきです。Stable の既定はオフのはずなので、**既定のままオンだったのか、実験（experiment）で有効になったのかは、切り分けていません**。Add Context に項目が出ないときは、この設定を確認してください。

![設定画面で chat.appWindowScreenshots を検索すると、Chat › App Window Screenshots: Enabled にチェックが入っている。Experimental のタグつき](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-18-screenshot-setting.png)
*説明文には、「After you use it, a chat tip offers to enable its keybinding in all apps」と書かれている（1.148 以降の文面）*

### Mark Up：切り抜き・矢印・図形・テキスト

添付ピルの末尾にある **鉛筆のボタン**を押すと、**Edit Screenshot** という編集画面が開きます。

![ピルの末尾の鉛筆アイコンが赤枠で示されている入力欄](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-15-markup-button.png)

![Edit Screenshot の編集画面。上部にツールバー、中央に撮影したブラウザの画面があり、Team カードの価格と購入ボタンが赤いペンで囲まれている。右上に Cancel と Done](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-16-markup-editor.png)
*ペンで、価格と「購入する」ボタンのかぶりを囲んだところ。「Draw on the image or crop it, then select Done to apply your changes.」と案内が出る*

ツールバーには、切り抜き、ペン、四角、丸、矢印、消しゴム、テキスト、元に戻す / やり直しが並んでいます。編集が終わったら右上の **Done** を押します（やめるときは Cancel）。

公式の説明では、Mark Up は**キャプチャだけでなく、貼り付けた画像やファイルから添付した画像にも使える**とのことです（今回は、キャプチャしたものだけ試しています）。「レイアウトの崩れを指す」「直してほしい部分をハイライトする」といった使い方が想定されています。

### デモ：崩れたレイアウトを、画面ごと渡して直してもらう

デモ用に、わざとレイアウトが崩れる小さな HTML（`web/index.html` と `web/style.css`）を用意しました。ブラウザで開くと、Team カードの「購入する」ボタンが、価格（¥1,200）にかぶって見えます。

1. ブラウザで `web/index.html` を開いて、崩れた状態を確認する
2. Add Context → Screenshot App Window... で、ブラウザのウィンドウを選ぶ（ショートカットなら、ブラウザを前面にして `Ctrl+Alt+Shift+S`）
3. 添付された画像の Mark Up で、かぶっている部分を赤く囲む
4. 次のように頼む

![ブラウザで web/index.html を開いた画面。Team カードの価格 ¥1,200 に「購入する」ボタンが重なっている（赤枠）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-11-bug-page-browser.png)
*崩れている状態。Free は重ならず、価格が長い Team だけが重なる*

```text
添付の画面の、赤丸のところが崩れています。web/style.css を直して、原因を一言で教えて。
```

![送信した依頼と、返答の画面。依頼の上に添付画像のサムネイルが出ている。返答は、web/style.css を修正し、left: 110px を right: 16px に変更した、原因は固定の左座標で位置を指定していたため、という内容](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-visual-responses/images/demo-17-agent-result.png)
*12秒（5 steps）で返ってきた。「1 File +1 -1」と、変更が1行だけ出ている*

エージェントの返答は、こうでした。

> `web/style.css` を修正しました。購入ボタンを固定の `left: 110px` からカード右端基準の `right: 16px` に変更し、長い価格表示との重なりを解消しています。
>
> 原因: ボタンの位置を固定の左座標で指定していたため、価格が長い Team カードで重なっていました。

**画面の赤い囲みから、「Team カードの購入ボタンと価格」を読み取って、CSS の該当行（`.cta` の `left`）まで当てました。**「一言で」という依頼どおり、原因も1文です。送信した依頼のほうは、添付画像のサムネイルが文章の上に出て、「Plans - Google Chrome」のピルが文中に残ります。

ちなみに、直し方は `left: 110px` を `right: 16px` に変えただけです。ボタンが価格と離れて、カードの右上に寄るはずですが、見た目までは確認していません。

:::note warn
このデモでは、エージェントが `web/style.css` を実際に書き換えます。撮り直すときは、`npm run reset`（`git checkout -- web/style.css`）で元に戻してください。
:::

### 統合ブラウザからも、同じように添付できる

VS Code の統合ブラウザには、ページを撮ってチャットに添付する操作（**Add Screenshot** / **Add Area Screenshot** / **Add Full Page Screenshot to Chat**）が用意されています。PR（[#347643](https://github.com/microsoft/vscode/pull/347643)）によると、これらで撮った画像も、Mark Up で編集できるようになりました。自分のアプリを統合ブラウザで開いているなら、こちらのほうが手軽です。

### 撮る前に確認したいこと

他アプリのウィンドウを撮るので、**映ってはいけないもの**が入りがちです。

- 個人情報、API キー、トークン、社内のチャット通知
- ブラウザの別タブ、ブックマーク、アドレスバーの URL。今回の編集画面にも、ブラウザのタブの列やプロファイル名まで写っていました
- `file:///` のアドレスに含まれる、ローカルのユーザー名やフォルダ名
- 送信前に、添付したサムネイルをかならず目で見る

Mark Up で黒塗りの図形を重ねる方法もありますが、**元の画像が残っていないか**は確認したほうが安全です。

## 活用アイデア：私は「資格の勉強」で使いたい

ここまでの機能を触って、私がいちばん「これ、便利だな」と思ったのは、**資格の勉強**です。デモで `/html-preview` が、メモの箇条書きを**比較表と図に組み替えてくれた**のを見たとき、「用語や仕組みを見て覚えたい」場面にそのまま使えると思いました。

:::note info
この節のプロンプトは、デモ用リポジトリの `study/` に材料を置いてあります（[Visual-chat-responses-Demo](https://github.com/srohoman-bot/Visual-chat-responses-Demo)）。サンプルの模擬試験データも、ブランチ戦略のメモも、私が作ったダミーです。**この節の3つのプロンプトは、まだ実行して出力を確かめてはいません**。機能の制約（部品の種類・動かないもの）から「こう頼めば収まるはず」と考えた使い方です。試したら、結果を追記します。
:::

### ① 分野別の正答率を、棒グラフで見る（`/vscode-ui`）

模擬試験の結果を JSON やメモにしておいて、分野ごとの正答率を棒グラフにしてもらいます。70% 未満の分野に Badge で「要復習」を付けてもらえば、**どこから復習するか**が一目で分かります。`Badge` の `tone="warning"` が、まさにこの用途です。

```text
/vscode-ui study/mock-exam-results.json を読んで、分野ごとの正答率（%）を棒グラフにして。70%未満の分野には Badge で「要復習」と示して。ファイルは変更しないで。
```

`Bar` の `value` は数字だけなので、「正答率（%）」の `%` は `unit` に入れてもらう形になります（前の節の書式ルールです）。棒は 24 本までなので、分野の数が多い試験でも収まります。

### ② 仕組みや用語の関係を、図で比較する（`/html-preview`）

GitHub Flow と Git Flow の違い、GitHub Actions の「イベント → ジョブ → ステップ」の関係、権限やロールの違いのように、**文章で読むと頭に入りにくいもの**は、図にしてもらうと整理しやすいです。

```text
/html-preview study/notes/github-flow-vs-git-flow.md を、ブランチの流れが分かる図つきで比較して。ファイルは変更しないで。
```

気に入った出力は、**Save HTML** で保存しておけば、オフラインでも見返せる復習資料になります。単体の HTML なので、スマホに送って通勤中に読む、という使い方もできそうです。

### ③ 折りたたみで、暗記カードを作る（`/html-preview`）

スクリプトは動きませんが、`details` / `summary` の折りたたみは動きます。これで「問題を読む → 開いて答えを見る」だけの暗記カードが作れます。

```text
/html-preview study/notes/github-flow-vs-git-flow.md の内容から、確認問題を5問作って。答えと解説は details で折りたたんで。ファイルは変更しないで。
```

答えを見る前に自分で考える、という**勉強で大事な一手間**を、ボタンもスクリプトも使わずに作れるのが、ちょうどいいなと思いました。

### 資格勉強で使うときの注意

- **AI の解説は、公式ドキュメントで裏取りする**。図や表が整っていると、内容も正しそうに見えてしまいます。図の見た目と、中身の正しさは別です
- **本番の試験問題は、写さない・頼まない**。画面添付で「間違えた問題を撮って解説してもらう」使い方も思いつきますが、実際の試験の内容は、受験規約で持ち出しが禁止されていることがほとんどです。使うのは、公式の学習パスや、自分で作ったメモ、模擬試験（規約で許されている範囲）に留めます
- **数値は、元データと突き合わせる**。正答率の計算は、データを読むエージェントの仕事です。デモの中央値のように、先に手元で答えを出しておくと、ズレにすぐ気づけます

### 資格以外にも、こんな使い方が合いそう

ここからは、機能の制約に照らして「合いそう」と考えたものです（試したものではありません）。

| 場面 | 使うもの | どう頼む？ |
| --- | --- | --- |
| **PR の前の変更サマリー** | `/vscode-ui` | 変更ファイル数、追加・削除行数を `Metric` に、ファイルごとの内訳を `Table` に。レビュアーへの説明が、数字つきで一枚になる |
| **ベンチマーク・テスト結果の前後比較** | `/vscode-ui` | 今回のデモそのまま。テスト件数の増減を、`tone` の `positive` / `negative` で見せる |
| **設計案の比較（ADR のたたき台）** | `/html-preview` | 案 A / B / C を、表と図で比較して、Save HTML でチームに共有する |
| **障害調査の時系列** | `/html-preview` | ログやメモから、時系列のタイムライン（インライン SVG）と、原因候補の表を作る。長い説明は `details` に畳む |
| **依存関係の更新の影響一覧** | `/vscode-ui` | 更新するパッケージを `Table` に並べて、メジャー更新には `Badge` の `warning` を付ける |
| **UI の不具合報告** | 画面添付 + Mark Up | 今回のデモそのまま。「ここが崩れている」を赤で囲んで渡す |
| **勉強会・LT 資料の図の下書き** | `/html-preview` | 話す内容を貼って「流れが分かる図にして」と頼み、下書きを作る。最終版は、スライド側で作り直す前提 |
| **コストの比較（クラウドの料金など）** | `/vscode-ui` | プラン別の月額を棒グラフに。ただし、金額は必ず公式の料金ページで確認する |

共通するコツは、**「文章で長く説明されると面倒なもの」を、見た目で一瞬で分かる形にする**ことだと思います。逆に、短い説明やコード例は、今までどおり Markdown のほうが読みやすいです。

## おまけ：インライン添付ピルも、1.148 から既定オン

もう1つ、同じ PR（#349569）で既定オンになったのが `chat.inlineAttachments.enabled` です。入力欄に添付した**ファイルや画像が、プロンプトの文章の中の位置に「ピル」として入る**機能で、1.147 のリリースノートでは「Insiders は既定オン、Stable は既定オフ」でした。

1.147 では、GitHub の Issue / PR のピルに**ホバーするとタイトルや状態が見える**、ピルを**ドラッグで並べ替えられる**、といった改善も入っています。画面を添付したときに、「この画像は、この文の話」と位置で示せるのは、画面添付とも相性が良さそうです。

## 海外ではどう見られている？

1.147 の速報は、海外でもいくつも出ていました。ただ、**この「見て分かる返答」に絞った記事は、見つけられませんでした**（2026年12月5日時点）。見つかったのは、リリース全体のまとめの中の1項目としての紹介です。

### 「既定オフ」の注意は、どこでも共通していた

Automater の速報（11/18）は、1.147 全体について、冒頭で「Almost all of it is Experimental or Preview and turned off by default. The limits matter as much as the features.」と書いています。dev.to の解説記事（[hamidrazadev](https://dev.to/hamidrazadev/vs-code-1147-send-later-drafts-model-routers-and-visual-chat-responses-explained-505a)、[ArgumentMoney8117](https://dev.to/argumentmoney8117/vs-code-1147-lets-your-coding-agent-drive-your-real-browser-plus-model-routers-and-send-later-1p8o)）も、ビジュアル返答については「両方とも既定オフ、Agents ウィンドウのみ」と紹介していました。

これらは 11/18〜20 に書かれた記事で、**当時は正しい内容**です。ただ、その数日後（11/21 の PR #349569）に既定オンへ変わりました。海外の速報を読むときは、「いつ書かれたか」と「いまの Stable で何が変わったか」をセットで見たほうがいい例だと思います。

### 「見せる」ほうの設計は、GitHub 上のほうが詳しい

むしろ詳しいのは、microsoft/vscode の PR でした。

- [#347388](https://github.com/microsoft/vscode/pull/347388)（HTML プレビュー）: スクリプト無効の Webview、厳しい CSP、外部リソース・ナビゲーション不可、右クリックの Show Source / Open Preview / Save HTML、Accessible View 対応
- [#347821](https://github.com/microsoft/vscode/pull/347821)（ネイティブビジュアル）: 型つきスキーマと厳密なパーサー、「Nothing in a block is executed（ブロックの中身は何も実行されない）」、上限値、アクセシビリティ（棒グラフを表として読み上げる）
- [#349569](https://github.com/microsoft/vscode/pull/349569)（既定オン）: 3つの設定を既定オンに。他のチャット画面は引き続きソース表示

この3本を読むと、「エージェントが書いたものを、どこまで信用して画面に出すか」を、かなり慎重に決めているのが分かります。HTML は動かさない、ネイティブ部品は VS Code が描く、という選び方は、そこから来ています。

### Issue から見える、まだ荒いところ

- [#347993](https://github.com/microsoft/vscode/issues/347993): 読み取り専用の HTML プレビューの右クリックに、Cut / Paste が出てしまう（Insiders 1.147 で報告。2026年12月5日の確認時点で Open）。私の環境でも出ました
- [#348676](https://github.com/microsoft/vscode/issues/348676): 「Screenshot App Window」でも、VS Code のウィンドウ撮影のように範囲を選べたら良い、という提案（Open）
- [#348214](https://github.com/microsoft/vscode/issues/348214)（テスト計画）のコメント: ホバー（ツールチップ）は撮影できない、「Screenshot Window」と「Screenshot App Window」の2つの項目の違いが最初は分かりにくい、という感想

Experimental の機能なので、こういう細かい引っかかりは、これから直っていく段階だと思います。

## ハマりそうなポイント

### Q: 返答がグラフにならず、コードブロックのままになる

次の順に確認します。

1. **Agents ウィンドウで使っているか**。エディター側のチャットビューなど、他の画面では、`html-preview` と `vscode-ui` は描画されずソースのままです（PR #349569 の説明）
2. **設定がオンか**。1.147 は既定オフです。1.148 以降は既定オンですが、`false` にしていないかを見ます
3. **（`vscode-ui` の場合）書式違反でないか**。違反するとソースと理由が出ます。`Bar` の `value` に単位を入れていないかが、特に怪しいです

### Q: `/html-preview` や `/vscode-ui` が、スラッシュの候補に出ない

組み込みスキルは、**設定がオンのときだけ**スラッシュコマンドとして出てきます（PR の説明）。1.147 で出ないなら、設定を確認します。なお、描画そのものはスキルを呼ぶことに依存しないので、エージェントが自分の判断でフェンスを書けば、スラッシュなしでも表示はされます。

### Q: HTML プレビューのボタンが押せない、スクリプトが動かない

仕様です。スクリプト・フォーム・ボタンは動きません。操作が要る UI は、プレビューではなく別のアプリとして作ります。折りたたみ（`details`）と文書内リンクだけは使えます。

### Q: Screenshot App Window... が Add Context に出ない

- `chat.appWindowScreenshots.enabled` がオンか（Stable は既定オフ）
- 画像に対応したモデルを選んでいるか
- macOS なら、画面収録の権限があるか

### Q: クラウド / リモートのセッションから、手元のブラウザを撮れる？

今回のデモは、リモートのワークスペース（`/workspaces/...`）のセッションでしたが、手元の Windows の Chrome のウィンドウを、一覧から選んで添付できました。撮影は VS Code を動かしている手元のマシン側で行われ、エージェントには画像として渡る、ということだと思います（仕組みまでは確認していません）。

### Q: HTML プレビューの右クリックに、Cut / Paste が出る

既知の不具合です（[#347993](https://github.com/microsoft/vscode/issues/347993)）。読み取り専用なので、どちらも使えません。Open Preview / Show Source / Save HTML... を使えば大丈夫です。

### Q: 画面を撮ったら、VS Code 自身が写ってしまう

ショートカットを **VS Code の中で押す**と、「直前に見ていたウィンドウ」が撮られます。ブラウザを前面にしてから押すか、Add Context の一覧から選んでください。

## まとめ

- VS Code 1.147 で、エージェントの返答に **HTML プレビュー（`/html-preview`）**と**ネイティブビジュアル（`/vscode-ui`）**が出せるようになった。どちらも Agents ウィンドウ専用。実機では、ビルド時間の比較が Metric と棒グラフ、キャッシュ方式の比較が表と SVG の図として、そのまま返答に出た
- 1.147 のリリースノートは「既定オフ」だが、**1.148 から両方とも既定オン**（PR #349569、タグのソースで確認）。海外の速報記事の「既定オフ」は、当時は正しかったが、いまは古い
- HTML プレビューは、**スクリプト・フォーム・外部リソースが動かない**。動くものが欲しいときは、プレビューではなくアプリとして作る
- `/vscode-ui` は、**書式が厳密**。`Bar` の `value` は数字だけ、違反するとソースと理由が出る
- 画面添付（`chat.appWindowScreenshots.enabled`）は Experimental で、**Stable は既定オフ**。`Ctrl+Alt+Shift+S`、画像対応モデル、macOS は画面収録の権限が要る
- Mark Up は、キャプチャだけでなく、貼り付けや添付した画像にも使える。実機では、赤く囲んだ画面を渡して「CSS を直して」と頼んだら、該当の1行を直して原因も1文で返ってきた
- 他アプリを撮るときは、映り込みを送信前に目で確認する
- 活用では、**資格の勉強**（分野別の正答率の棒グラフ、ブランチ戦略などの図での比較、折りたたみの暗記カード）に使いたい。ただし、AI の解説は公式ドキュメントで裏取りして、本番の試験問題は写さない

個人的には、`/vscode-ui` の「VS Code が描くから、テーマに馴染む」ところと、「数字は数字として扱う」割り切りが気に入りました。逆に、HTML プレビューは「動かないもの」の線引きを先に知っておくと、頼み方で迷わないと思います。次は、チームのビルド結果やテスト件数を、毎回 `/vscode-ui` で返してもらう運用を試してみるつもりです。

## 参考

**公式**

- [Visual Studio Code 1.147](https://code.visualstudio.com/updates/v1_147)
- [Visual Studio Code 1.148](https://code.visualstudio.com/updates/v1_148)
- [Visual Studio Code 1.149](https://code.visualstudio.com/updates/v1_149)
- [Use the Agents window（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/agents-window)

**GitHub（microsoft/vscode）**

- [#347388 sessions: add inline HTML response previews（PR・マージ済み）](https://github.com/microsoft/vscode/pull/347388)
- [#347821 sessions: render native visual components in chat responses（PR・マージ済み）](https://github.com/microsoft/vscode/pull/347821)
- [#349569 chat: enable inline attachments and HTML/native visuals by default（PR・2026/11/21 マージ）](https://github.com/microsoft/vscode/pull/349569)
- [#347643 screenshotTool: one screenshot tool for chat, the issue reporter and the integrated browser（PR・マージ済み）](https://github.com/microsoft/vscode/pull/347643)
- [#348124 screenshotTool: attach a screenshot of the app you're building to chat（PR・マージ済み）](https://github.com/microsoft/vscode/pull/348124)
- [#347498 Unify the screenshot tools, and attach a screenshot of the app you're working on to chat（クローズ）](https://github.com/microsoft/vscode/issues/347498)
- [#348214 Test: Screenshots and image markup in chat（クローズ）](https://github.com/microsoft/vscode/issues/348214)
- [#347993 Inline HTML preview's context menu offers Cut and Paste on a read-only preview（Open）](https://github.com/microsoft/vscode/issues/347993)
- [#348676 Consider making the same experience for screenshot app and vscode window（Open）](https://github.com/microsoft/vscode/issues/348676)
- 組み込みスキルの定義: `src/vs/sessions/skills/html-preview/SKILL.md`、`src/vs/sessions/skills/vscode-ui/SKILL.md`（[1.149.0 タグ](https://github.com/microsoft/vscode/tree/1.149.0/src/vs/sessions/skills)）

**海外の記事**

- [VS Code 1.147 Lets Agents Route Between Models, Schedule Requests and Drive Your Browser（Automater）](https://automater.ai/news/vscode-1-147-model-routers-send-later-browser-use-allowed-harnesses/)
- [VS Code 1.147: Send Later, Drafts, Model Routers, and Visual Chat Responses Explained（dev.to）](https://dev.to/hamidrazadev/vs-code-1147-send-later-drafts-model-routers-and-visual-chat-responses-explained-505a)
- [VS Code 1.147 Lets Your Coding Agent Drive Your Real Browser — Plus Model Routers and Send Later（dev.to）](https://dev.to/argumentmoney8117/vs-code-1147-lets-your-coding-agent-drive-your-real-browser-plus-model-routers-and-send-later-1p8o)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを2つ紹介させてください。どちらも参加無料です。

### 12/9(水) MS Tech Camp #26：GitHubを学ぼう

**学生・初学者向けの GitHub 勉強会**です（社会人の方も参加できます）。GitHub の基本と全体像、GH-900 とキャリアの話、学生目線の GH-900 ＆ GH-300 合格体験談、現場で活きる GitHub 活用術まで、約75分で一気に学べます。私も、オープニングと合格体験談で登壇します。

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

### GitHub Copilot User Group Japan（Gh-CUG）とは

私が運営に参加している **GitHub Copilot User Group Japan（Gh-CUG / ジーカグ）** は、「もっと世の中に GitHub Copilot を広げたい！」という思いから生まれたユーザーコミュニティです。

モットーは **「なんでもは知らない、しってることだけ」**。完璧な知見もすごい実績もいりません。「こんなんできた！」「ここでつまずいた！」を持ち寄って、みんなでゆるく楽しく学ぶ場です。学生・初心者・ノンデベロッパーの方も大歓迎です！

| シリーズ | スタイル | 雰囲気 |
| --- | --- | --- |
| 🌙 ゆるよな Gh-CUG | オンライン（夜） | ゆるふわ。ふらっと参加OK |
| 🔥 Gh-CUG Night | オンライン | 実践的な知見をがっつり |
| 🤝 Gh-CUG Meetup | オフライン | リアルでワイワイ交流 |

「返答をグラフで受け取ってみた」「画面を撮って直してもらったらこうなった」みたいな、出たばかりの機能を触った話は、コミュニティでも盛り上がります。ぜひ持ち寄ってください！

🔗 **Connpass グループページ：** [GitHub Copilot User Group Japan](https://gh-cug.connpass.com/)

公式ハッシュタグは **#GhCUG** です。
