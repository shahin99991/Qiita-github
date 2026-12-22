---
title: AI が書いたコード、何を根拠に信じる？ PDD Kit で送料バグを証明してみた
tags:
  - GitHubCopilot
  - CopilotCLI
  - 形式検証
  - TypeScript
  - lean
private: false
updated_at: '2026-12-23T04:16:25+09:00'
id: b04aaa2ec79974aa4eac
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ２２日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の 22 日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

「5,000円以上で送料無料」というルールを、こう書いたとします。

```ts
export function shippingFee(total: number): number {
  return total > 5000 ? 0 : 500;
}
```

4,999円のテストも、5,001円のテストも通ります。でも、**5,000円ちょうどのお客さんからは送料を取ってしまいます**。`>=` と書くべきところが `>` になっているからです。

こういう「テストは緑なのに仕様とズレている」バグを、**数学的な証明**で見つけようとするのが、GitHub Next と Microsoft Research の研究プロトタイプ **PDD Kit（Proof-Driven Development Kit）** です。公式 README の冒頭も、まさに送料無料の境界値の話から始まります。

この記事では、PDD Kit がどんな考え方の道具なのかを、テストや Spec Kit と比べながら整理します。そのうえで、GitHub Copilot CLI に PDD Kit を入れて、上の `>` バグを証明で捕まえてみます！

対象は、こんな人です。

- テストは書いているけど、境界値の抜けが怖い
- AI が書いたコードを、どこまで信じていいか迷っている
- 「形式検証」は聞いたことがあるけど、難しそうで触っていない

## 環境・前提条件

| 項目 | 内容 |
| ---- | ---- |
| OS | Windows 上の WSL2（Ubuntu 24.04、aarch64） |
| Node.js | 22.23.2（TypeScript をそのまま実行できる LTS） |
| GitHub Copilot CLI | 1.0.128 |
| PDD Kit | 0.0.17 |
| 使う検証バックエンド | LemmaScript 0.6.19 + Lean 4.34.0（TypeScript 用） |
| ディスクの空き | **5 GB 以上**（証明ツールだけで約 4.4 GB でした） |

:::note warn
この記事は 2026年12月23日時点の情報です。PDD Kit は研究プロトタイプで、README にも「リリース間で大きく変わる可能性がある」と書かれています。
:::

## PDD Kit とは

PDD Kit は、**コーディングエージェントに「形式検証」のやり方と道具を渡すキット**です。

形式検証は、「コードが仕様を満たすこと」を、すべての入力について数学的に確かめる方法です。テストが「選んだ例」を確かめるのに対して、証明は「仕様が対象にする全部の入力」を確かめます。

PDD Kit を入れると、エージェントは次のことをやってくれます。

- コードや会話から「こう動いてほしい」を読み取り、あいまいな所は質問する
- それを**仕様（spec）**という論理式に書き起こす
- コードが仕様を満たす**証明**を書き、**検証器**にかける
- 証明チェックを CI に組み込んで、あとの変更でも守られるようにする
- 何が証明済みで、何がテストだけで、何を信じているかをレポートする

![あなたが意図を伝え、エージェントが仕様と証明を書き、検証器が確かめて CI に組み込む PDD Kit の流れ（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/img-01-pdd-flow.png)

ここで大事なのは、**人間の仕事が「仕様が自分の意図どおりか確認すること」に寄る**点です。README にも "this is your **only** job with PDD Kit" と書かれています。証明はエージェントが書いて、正しいかどうかは検証器が判定します。

中身は、エージェント向けのスキル集と、`pdd-kit` というコマンドと、言語ごとの検証器の組み合わせです。

| コードの言語 | 使う検証器 |
| ---- | ---- |
| Lean | Lean |
| Rust | Verus |
| TypeScript | LemmaScript（Lean に変換して証明） |
| C / C# | Pulse |
| Go | Gobra |

通信プロトコルや状態遷移は TLA+ のモデルで確かめます。Python のように対応する検証器がない言語は、「証明していない信頼境界」としてテストで扱われます。

:::note
**名前が似た別物に注意**してください。`itai-gendler/pdd-kit` は「**Product**-Driven Development」のツールで、この記事の PDD Kit（`githubnext/pdd-kit`）とは別物です。「Prompt-Driven Development」を PDD と呼ぶこともあるので、検索するときは `githubnext` を付けると迷いません。
:::

## テストと何が違う？ 比べて考える

### 例を確かめるか、全部を確かめるか

![4,999円と5,001円はテストで確かめたが、5,000円ちょうどは誰も確かめていない。証明は仕様の全範囲を確かめる（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/img-02-test-vs-proof.png)

「じゃあ 5,000円のテストを書けばいいのでは？」と思いますよね。そのとおりです！境界値テストは今でもちゃんと効きます。

違いは、**確かめる値を人が選ぶかどうか**です。テストは値を選んで書きます。証明はルールを書けば、値を選ばなくても全部を確かめます。ただし「以上」なのか「超」なのかは、どちらの場合も人が決めます。

### プロパティベーステストなら見つかる？

ランダムな入力を大量に流す**プロパティベーステスト**（ここでは fast-check 4.11.1）でも試してみました。

```ts
fc.assert(
  fc.property(
    fc.integer({ min: 0, max: 1_000_000 }),
    (total) => shippingFee(total) === (total >= 5000 ? 0 : 500),
  ),
);
```

1回の実行はデフォルトの 100 ケースです。シードを 0〜999 に変えて 1,000 回実行し、バグに気づいた回数を数えました。

| 入力の範囲 | バグを見つけた実行 |
| ---- | ---- |
| `0`〜`1,000,000` | **0 / 1,000** |
| `0`〜`10,000` | **3 / 1,000** |

![fast-check を 1,000 回実行して、入力が 0〜1,000,000 なら 0回、0〜10,000 なら 3回だけバグを見つけた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-10-fast-check.png)

範囲を 1万円まで狭めても、ほとんど当たりませんでした。実行回数を増やす、境界の近くを重点的に生成する、`examples: [[5000]]` を足す、といった工夫で見つけやすくなります。ただ、後ろの 2つは「5,000 が怪しい」と知っている必要があります。

### まとめて比較

![テスト、プロパティテスト、AIレビュー、形式検証が、それぞれ何を確かめているかの比較（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/img-03-compare.png)

| 方法 | 確かめる範囲 | 5,000円バグを見つけるには | 弱いところ |
| ---- | ---- | ---- | ---- |
| 型チェック | 型が合うか | 見つからない（`>` も `>=` も型は同じ） | 値のルールは表せない |
| 単体テスト | 書いた例 | 5,000 の例を書く | 例の外は分からない |
| プロパティテスト | ランダムな例 | 運よく 5,000 を引く | 狭い一点は当たりにくい |
| AI コードレビュー | 読んで気づいた所 | レビュアーが気づく | 毎回同じ結果とは限らない |
| 形式検証（PDD Kit） | 仕様の全入力 | 仕様に「5,000以上は無料」を書く | 導入の手間、信じる前提がある、正しいコードでも証明に失敗することがある、仕様に書いていないことは守らない |

最後の行の「弱いところ」が、後半の本題です。

### Spec Kit（仕様駆動開発）との違い

「仕様から作る」と聞くと、[Spec Kit](https://github.com/github/spec-kit) を思い出す人もいるかもしれません。GitHub Next も、PDD Kit は**形式手法にとっての立ち位置が、仕様駆動開発にとっての Spec Kit とだいたい同じ**だと説明しています。

| | Spec Kit（SDD） | PDD Kit（PDD） |
| ---- | ---- | ---- |
| 仕様の書き方 | 自然言語の Markdown | 自然言語の意図 + `//@ ensures` などの論理式 |
| 仕様どおりかの確認 | 主にテストとレビュー | 検証器が証明をチェック |
| 向いている対象 | 機能まるごと | 金額・権限など、間違えられないロジック |

どちらかを選ぶというより、**SDD で作って、間違えられない部分だけ PDD で証明する**、という組み合わせが現実的だと感じました。

## Copilot CLI に PDD Kit を入れて `>=` バグを見つける

ここからは手を動かします！

### 1. バグ入りのプロジェクトを用意する

同じものを [pdd-kit-shipping-proof-demo](https://github.com/srohoman-bot/pdd-kit-shipping-proof-demo) に置いています。

```bash
git clone https://github.com/srohoman-bot/pdd-kit-shipping-proof-demo.git pdd-shipping-demo
```

中身はこの 3ファイルが中心です。

```text
pdd-shipping-demo/
├── package.json
└── src/
    ├── shipping.ts
    └── shipping.test.ts
```

```json:package.json
{
  "name": "shipping-demo",
  "private": true,
  "type": "module",
  "scripts": {
    "test": "node --test src/shipping.test.ts"
  }
}
```

```ts:src/shipping.ts
// 送料ルール: 送料は500円、5,000円で送料無料
export function shippingFee(total: number): number {
  return total > 5000 ? 0 : 500;
}
```

```ts:src/shipping.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { shippingFee } from "./shipping.ts";

test("4,999円は送料500円", () => {
  assert.equal(shippingFee(4999), 500);
});

test("5,001円は送料無料", () => {
  assert.equal(shippingFee(5001), 0);
});
```

`npm test` は、もちろん 2件とも通ります。

![バグがあるのに、npm test が 2件とも成功している画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-01-tests-pass.png)

### 2. PDD Kit をインストールする

まず `--dry-run` で、何が変わるかを確認します。インストーラーを手元に保存してから実行すると、中身も読めて安心です。

```bash
curl -fsSL https://raw.githubusercontent.com/githubnext/pdd-kit/main/scripts/install.sh -o /tmp/pdd-install.sh
bash /tmp/pdd-install.sh --agents copilot --dry-run
```

問題なければ本番です。`--agents copilot` を付けると、Copilot CLI にだけ入ります。

```bash
bash /tmp/pdd-install.sh --agents copilot
```

```text
PDD Kit 0.0.17 installed for Copilot CLI.

In your project folder, restart Copilot CLI.
Then ask your agent: “Verify my codebase.”
```

![インストーラーの dry-run と本番の実行結果](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-02-install.png)

入ったかどうかは、次の 3つで確認できます。

```bash
copilot plugin list
copilot skill list   # Plugin skills に pdd-plan や pdd-prove が並ぶ
copilot mcp list     # Plugin servers に pdd-kit と pldb が出る
```

![copilot plugin list と mcp list に pdd-kit が表示されている画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-03-plugin-list.png)

手元の Copilot CLI 1.0.128 では、`skill list` の最後に `pdd-status` と `pdd-graph` の `disable-model-invocation` が未対応だという警告が出ましたが、インストール自体はできています。

### 3. Copilot に検証を頼む

README のおすすめどおり、PDD Kit のツールを PATH に入れてから Copilot CLI を起動します。

```bash
eval "$(pdd-kit tool env)"
copilot
```

#### 1回目：あいまいに頼んだら、証明まで行かなかった

最初は、わざと少しあいまいに頼んでみました。

```text
src/shipping.ts の送料ルールを証明してください。送料は500円で、5,000円で送料無料にしたいです。
証明が失敗したら、コードを直す前に結果を見せてください。
```

Copilot はコードを実行して 5,000円の反例を見つけましたが、「証明ではなく、実例による反例です」と断ったうえで、次の手順を確認してきました。

![Copilot が実例の反例を示し、証明は未完了だと断って次の手順を確認している画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-05-question.png)

「はい」と答えると、`>=` に直して 5,000円のテストを足したところで止まりました。Lean がまだ入っていなくて、plan も承認されていなかったからです。テストと証明をきちんと区別して報告してくれるのは、好印象でした！

#### 2回目：「inline」と「lake build まで」を指定する

コードをバグ入りに戻して、新しいセッションで頼み直しました。あわせて、Lean などの証明ツールは `pdd-kit tool lemmascript install` で先に入れてあります。

```text
src/shipping.ts の送料ルールを、inline の quick check で検証してください。plan の作成と敵対的レビューは不要です。
ルール: 送料は500円。5,000円以上は送料無料（ちょうど5,000円も無料）。
LemmaScript の //@ 仕様と証明ファイルを書いて、lake build まで実行してください。
コードはまだ直さないでください。失敗したら、出力をそのまま見せてください。
```

![inline の quick check を頼み、Copilot がファイルを作りながら lake build を実行している画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-04-prompt.png)

今度は、仕様・証明ファイル・Lake の設定まで書いて、`lake build` を実行してくれました。途中で `shipping.types` を roots に入れ忘れたことにも自分で気づいて直しています。最後の報告はこうでした。

> `lake build` は失敗しました。`src/shipping.ts` の実装が、仕様の「ちょうど 5,000 円は無料」を満たしていません。コードはまだ直していません。
> grind の反例は `total := 5000` です。`shippingFee` は `total > 5000` で判定しているため、5,000 円ちょうどだと `500` を返します。

関数に足された仕様はこれです。

```ts
export function shippingFee(total: number): number {
  //@ type total int
  //@ requires total >= 0
  // Orders of 5,000 yen or more ship free, exactly 5,000 included.
  //@ ensures total >= 5000 ==> \result === 0
  // Orders under 5,000 yen pay the 500 yen fee.
  //@ ensures total < 5000 ==> \result === 500
  return total > 5000 ? 0 : 500;
}
```

- `type total int` は「`total` は整数として扱う」
- `requires` は「この条件の入力を前提にする」
- `ensures` は「戻り値 `\result` はこうなる」

どれもコメントなので、`tsc` や Node の実行には影響しません。

### 4. 証明が失敗して、反例が 5,000 になる

`lake build` は、`ensures_1`（5,000円以上は無料）で失敗しました。

```text
✖ [1044/1045] Building «shipping.proof» (1.9s)
error: src/shipping.proof.lean:5:174: `finish` failed
case ensures_1
...
    [assign] total := 5000
    [assign] Pure.shippingFee total := 3
```

![1回目の lake build が失敗し、反例として total := 5000 と送料 3 が表示されている画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-06a-first-failure.png)

境界の `5000` はぴったり出ています。でも、**送料 `3` 円はこのコードに存在しません**。Copilot の説明文は「500 を返します」でしたが、生の出力は `3` でした。

原因は、証明ファイルが関数 `Pure.shippingFee` の中身を展開していないことです。中身を知らないソルバーが、「0 ではない値」を仮に当てはめていました。このままでは、**`>=` に直しても同じエラーで失敗します**。

そこで、展開を指定してもらいます。

```text
反例の Pure.shippingFee total := 3 は実際の値ではありません。証明が関数の中身を展開していないためです。
src/shipping.proof.lean を velvet_vcgen [shippingFee] with finish [Pure.shippingFee] に直して、
コードはそのままで lake build をやり直してください。
```

Copilot はスキルの規定に合わせて `expose_names` を足し、`with (expose_names; finish [Pure.shippingFee])` にしてくれました。もう一度の `lake build` も失敗しますが、今度は中身が違います。

```text
✖ [1044/1045] Building «shipping.proof» (1.8s)
error: src/shipping.proof.lean:5:155: `finish` failed
case ensures_1.2
...
    [prop] Pure.shippingFee total = if -1 * total + 5001 ≤ 0 then 0 else 500
...
    [assign] total := 5000
    [assign] Pure.shippingFee total := 500
```

ソルバーが関数を「`total` が 5,001 以上なら 0、それ以外は 500」と読めているのが分かります。そして **`total = 5000` のとき、送料が `500` になる**。今度はコードの動きと一致する、本物の反例です。5,000 のテストを書いていないのに、ピンポイントで境界値が出てきました！正直、これはテンション上がりました。

![展開を指定すると、反例が total := 5000、送料 500 になった画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-06-proof-failed.png)

エージェントの要約だけでなく、**検証器の生の出力も読む**のが大事だと感じました。

### 5. `>=` に直すと証明が通る

```diff
-  return total > 5000 ? 0 : 500;
+  return total >= 5000 ? 0 : 500;
```

Copilot に「`>=` に直して、もう一度 `lake build` を実行してください」と頼むと、今度は成功しました！`npm test` の 2件も通っています。

```text
Build completed successfully (1045 jobs).
```

![>= に直して lake build が成功したと Copilot が報告している画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-07-proved.png)

このとき Copilot は「これは quick check の結果で、trust gate や mutate は実行していません」とも教えてくれました。そこで、PDD Kit の**信頼ゲート（trust gate）**は自分で通しておきます。`sorry`（証明の穴埋めサボり）や、勝手に追加した公理がないかまで確かめてくれます。

```bash
pdd-kit tool lemmascript trust src/shipping.ts
```

```text
proven     shippingFee  src/shipping.ts  «shipping.proof» proves shippingFee.spec, the generated shippingFee.spec_triple
trust account: justified
```

私の環境（linux-arm64）では、この前に `PddKitAudit ran through Lean's interpreter` という行も出ました。arm64 向けのネイティブ版がないので、インタプリタで実行したというお知らせで、結果には影響ありません。

![信頼ゲートが proven と justified を表示している画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-08-trust-gate.png)

では、コードだけを `>` に戻すとどうなるでしょうか。コピーしたフォルダで試すと、`UNPROVEN` が出て、終了コードは 1 になりました。

![コードを > に戻すと、信頼ゲートが UNPROVEN を表示して exit=1 で終わる画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-11-unproven.png)

`pdd-kit tool lemmascript trust-gate` で CI 用のチェックを作り、必須チェックにしておけば、こういう変更はマージ前に止まります。ただし `//@` の仕様ごと緩められると通るので、仕様の変更はレビューで見ます。

## 裏側を手で動かしてみる

エージェントがやっていることは、手でも追えます。同じ検証に必要なファイルは 3つだけです。

```text:lean-toolchain
leanprover/lean4:v4.34.0
```

```lean:lakefile.lean
import Lake
open Lake DSL
require LemmaScript from ".pdd-kit/vendor/LemmaScript"
package app where
  packagesDir := ".pdd-kit/vendor/LemmaScript/.lake/packages"
@[default_target]
lean_lib Src where
  srcDir := "src"
  roots := #[`«shipping.types», `«shipping.def», `«shipping.proof»]
```

```lean:src/shipping.proof.lean
import «shipping.def»

set_option velvet.semantics.termination "total"

prove_correct shippingFee by
  velvet_vcgen [shippingFee] with finish [Pure.shippingFee]
```

`shipping.ts` に `//@` の仕様を書いた状態で、次を実行します。

```bash
pdd-kit tool lemmascript install          # lsc・Lean・依存ライブラリ
eval "$(pdd-kit tool env)"                # インストール後に lsc を PATH に入れる
export PATH="$HOME/.pdd-kit/tools/lean/4.34.0/toolchains/leanprover--lean4---v4.34.0/bin:$PATH"

lsc gen --backend=lean src/shipping.ts    # TypeScript を Lean に変換
lake build +«shipping.def» +«shipping.proof»
```

`lsc` が TypeScript から `shipping.types.lean`（関数の中身）と `shipping.def.lean`（仕様）を作り、`shipping.proof.lean` がそれを証明する、という流れです。初回の `install` は数分かかりました。

### ハマったところ

**1. 反例の値がおかしいときは、展開の指定漏れを疑う。** 手順4の `Pure.shippingFee total := 3` がこれです。手で書いた証明ファイルでも、`with finish` だけだと、`>=` に直しても失敗しました。

**2. `unknown module prefix 'shipping.types'`。** `lakefile.lean` の `roots` に `«shipping.types»` を入れ忘れると出ます。Copilot も一度これに当たって、自分で直していました。

## 考え方：証明は「仕様に書いた分」しか守らない

仕様を、次のように**少しだけ**変えてみます。`>=` を `>` にしただけです。

```ts
//@ ensures total > 5000 ==> \result === 0
//@ ensures total < 5000 ==> \result === 500
```

この仕様は、5,000円ちょうどについて**何も言っていません**。そしてバグのある `>` のコードを検証すると……

```text
Build completed successfully (1044 jobs).
```

**通りました。** バグがあるのに、緑です。

![5,000円を言わない仕様では、バグのあるコードでも Build completed successfully になる画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/demo-09-spec-gap.png)

![5,000円ちょうどを仕様に書かないと、> のバグがあっても証明が通る（画像生成AIで作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/pdd-kit-shipping-proof/images/img-04-spec-gap.png)

証明は「仕様とコードが合っていること」を保証します。「仕様があなたの意図と合っていること」は保証してくれません。GitHub Next は、弱い仕様で証明が通る状態を **vibe verification** と呼んで、「間違った仕様に付く緑チェックは、チェックがないより悪い」と指摘しています。

だから PDD Kit には、仕様そのものを疑う工程があります。証明の前に、質問で意図を固め、仕様が厳しすぎないか緩すぎないかを例で試して、2つのレビュアーが確認します。証明のあとも、別の 2つのエージェントが反例を探します。README には、クーポン適用前の金額で送料を判定している穴を、反例探し役が見つける例も載っています。

今回の「inline の quick check」では、レビューの工程を省いています。本番のコードでは、plan を作る流れを使うのがよさそうです。

### 「何を信じているか」も読む

PDD Kit のレポートは、結果を次のように分けて書きます。

| ラベル | 意味 | 送料の例 |
| ---- | ---- | ---- |
| **Proven** | 仕様が対象にする全入力で、前提のもとで証明できた | 5,000円以上は無料 |
| **Tested** | 特定の例でテストした | 画面の送料表示 |
| **Trusted** | 確かめずに信じている前提 | クーポンサービスが正しい割引額を返す |
| **Not applicable** | この仕様の対象外 | ページの表示速度 |

今回の小さな例でも、信じている前提はあります。

- `lsc` が TypeScript を Lean に正しく変換していること（変換器自体は証明されていません）
- TypeScript の `number` を整数として扱っていること。小数の金額は、この証明の対象外です
- `requires total >= 0` なので、マイナスの金額は対象外

「証明済み」と聞いたら、**どの入力に、どの前提で**、を確認するクセをつけたいですね。

## どこから使うとよさそう？

全部のコードを証明する必要はないと思います。公式の説明と今回の小さな例から考えると、こんな分け方になりそうです。

- **向いている**: 金額計算、権限チェック、在庫や回数の上限、状態遷移。小さくて、間違えると困るロジック
- **工夫が必要**: DB や外部 API を呼ぶ処理。判断部分を純粋な関数に切り出して、そこを証明する
- **向いていない**: 画面の見た目
- **今は対応していない**: Python などの検証器がない言語。テストで守る

GitHub Next のおすすめも、まずアプリのいちばん繊細な部分から始めて、少しずつ広げる形です。

## 後片付け

試しただけなら、次のコマンドで削除できます。`--purge` を付けると、約 4.4 GB の証明ツールも一緒に消えます（付けないと `~/.pdd-kit/tools` は残ります）。消すものの一覧を確認して、`purge` と入力します。

```bash
pdd-kit uninstall --purge
```

## まとめ

- PDD Kit は、エージェントに**仕様を書かせて、検証器で証明させる**ためのキット
- テストは選んだ例、証明は**仕様の全入力**を確かめる。5,000円ちょうどの `>` バグは、証明なら反例として出てくる
- ただし、**仕様に穴があれば、バグがあっても証明は通る**。人間の仕事は、仕様が意図どおりかを確認すること
- まずは金額や権限など、小さくて間違えられないロジックから試すのがおすすめ

緑のチェックを見たら、まず仕様を読もうと思いました。まだプロトタイプですが、送料の関数 1つから試せるので、ぜひ触ってみてください！

## 参考

- [githubnext/pdd-kit（GitHub）](https://github.com/githubnext/pdd-kit)
- [PDD Kit（GitHub Next のプロジェクトページ）](https://githubnext.com/projects/pdd-kit/)
- [PDD Kit for Copilot CLI](https://github.com/githubnext/pdd-kit/blob/main/apps/copilot/README.md)
- [Install PDD Kit](https://github.com/githubnext/pdd-kit/blob/main/docs/getting-started/installation.md)
- [Proof backends](https://github.com/githubnext/pdd-kit/blob/main/packages/core/docs/proof-backends.md)
- [midspiral/lemmascript](https://github.com/midspiral/lemmascript)
- [fast-check](https://fast-check.dev/)
- [github/spec-kit](https://github.com/github/spec-kit)
