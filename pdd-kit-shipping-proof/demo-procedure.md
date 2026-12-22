# デモ手順書：PDD Kit で送料ルールの `>=` バグを証明で見つける

記事 [article-qiita.md](./article-qiita.md) の検証と、スクリーンショット撮影のための手順書です。
**上から順にやれば、記事の `demo-XX` 画像が全部そろいます。**

> ✅ **記事は公開済みです（2026-12-23）**: https://qiita.com/shahin0809/items/b04aaa2ec79974aa4eac
>
> ✅ **撮影と記事への反映は完了しました（2026-12-23）。** 切り抜き済みの画像は `images/demo-01〜11` に、未加工の元画像は `images/_original/` にあります（`.gitignore` 済み）。任意の `demo-12` は撮っていません。以降は、撮り直しのために残しています。

- 所要時間の目安: **約 20〜30 分**（初回の証明ツールのダウンロードに数分かかります）
- 作業場所: **WSL（Ubuntu 24.04）のターミナル**
- デモ用リポジトリ: [srohoman-bot/pdd-kit-shipping-proof-demo](https://github.com/srohoman-bot/pdd-kit-shipping-proof-demo)（public。`main` はバグ入りの初期状態）
- デモ用の作業フォルダ: `~/pdd-shipping-demo`（上のリポジトリを clone 済み）
- 画像の保存先: `~/Qiita-github/pdd-kit-shipping-proof/images/`
- 生成済みの図解（撮影不要）: `img-01-pdd-flow.png` / `img-02-test-vs-proof.png` / `img-03-compare.png` / `img-04-spec-gap.png`

> ⚠️ **注意**
> - 記事を直して再公開するときは、`article-qiita.md` を `public/pdd-kit-shipping-proof.md` に反映してから `npx qiita publish pdd-kit-shipping-proof` を実行します
> - 画像を差し替えるときは、**先に画像を push** してから再公開します
> - この手順は、**普段の Copilot CLI に PDD Kit を入れます**。試し終わったら[後片付け](#後片付け)で外せます

## 事前に確認済みのこと

手順書を作るときに、作業用の HOME で次を実行して確認しています（PDD Kit 0.0.17、Copilot CLI 1.0.128、aarch64）。

| 確認したこと | 結果 |
| ---- | ---- |
| `install.sh --agents copilot` | 成功。`copilot plugin list` に `pdd-kit@pdd-kit` |
| `copilot skill list` / `mcp list` | Plugin skills と、Plugin servers の `pdd-kit` / `pldb` が表示された |
| バグ版（`>`）の証明 | 失敗。反例は `total := 5000`、送料 `500` |
| 修正版（`>=`）の証明 | `Build completed successfully` |
| 信頼ゲート | 修正版は `justified`、バグ版は `UNPROVEN`（exit 1） |
| 仕様の穴（`total > 5000 ==>`） | バグ版でも証明が通った |
| デモ用リポジトリの `npm test` | 2 件とも成功（バグ入りのまま） |

**確認していないのは、Copilot CLI との会話（パート 3〜4）です。** エージェントの応答は毎回変わるので、撮った内容に合わせて本文を直してください（[記事の文言を確認する箇所](#記事の文言を確認する箇所)）。

## スクリーンショットの撮り方

- フォントは大きめ（14pt 以上）。コマンドと出力の両方が入るようにする
- 保存名は下の表のとおり（記事の URL がこの名前を参照しています）
- メールアドレス、トークン、`~/.copilot/` の設定ファイルの中身は写さない

---

## パート 0：事前確認

```bash
node -v            # 22.18 以上（TypeScript をそのまま実行できる版）
copilot --version
df -h ~            # 5 GB 以上の空き
which pdd-kit; ls -d ~/.pdd-kit 2>/dev/null   # 何も出なければ未導入
copilot plugin list
copilot plugin marketplace list               # pdd-kit がなければ OK
```

⚠️ PDD Kit がすでに入っている場合は、`pdd-kit uninstall` で外してから始めると、インストールの画面が撮れます（`--purge` なしなら、ダウンロード済みの証明ツールは残ります）。

## パート 1：バグ入りのプロジェクトを確認する

`~/pdd-shipping-demo` は用意済みです。別の端末でやる場合は、先に clone します。

```bash
[ -d ~/pdd-shipping-demo ] || git clone https://github.com/srohoman-bot/pdd-kit-shipping-proof-demo.git ~/pdd-shipping-demo
cd ~/pdd-shipping-demo
git status --short   # 何も出なければ初期状態
```

```bash
clear
cat src/shipping.ts
npm test
```

📸 **`demo-01-tests-pass.png`**: `>` のコードと、`pass 2 / fail 0` が同じ画面に入った状態

### 撮り直すとき（初期状態に戻す）

⚠️ このフォルダの**コミットしていない変更と追加ファイルはすべて消えます**。Copilot が作った `plans/` なども消えるので、残したい場合は先に[結果を残す](#結果を残す任意)を実行します。

```bash
cd ~/pdd-shipping-demo
git switch main
git fetch origin
git reset --hard origin/main
git clean -fdx
```

## パート 2：PDD Kit をインストールする

```bash
curl -fsSL https://raw.githubusercontent.com/githubnext/pdd-kit/main/scripts/install.sh -o /tmp/pdd-install.sh
clear
bash /tmp/pdd-install.sh --agents copilot --dry-run
bash /tmp/pdd-install.sh --agents copilot
```

📸 **`demo-02-install.png`**: `Dry run: nothing changed.` と `PDD Kit 0.0.17 installed for Copilot CLI.` が入った画面

⚠️ `~/.local/bin` が PATH にないと、インストーラーが追加する行を表示します。その行を実行してから進めます。

```bash
clear
copilot plugin list
copilot mcp list
```

📸 **`demo-03-plugin-list.png`**: `pdd-kit@pdd-kit (v0.0.17) (enabled)` と、Plugin servers の `pdd-kit` / `pldb`

📝 記録表 #1: バージョン番号

## パート 3：Copilot に証明を頼む

任意ですが、画面下に進み具合を出したい場合は `pdd-kit setup --agents copilot --status-line yes` を先に実行します。

```bash
cd ~/pdd-shipping-demo
eval "$(pdd-kit tool env)"
copilot
```

起動時にフォルダを信頼するか聞かれたら、許可します。起動したら、次を貼ります。

```text
src/shipping.ts の送料ルールを、inline の quick check で検証してください。plan の作成と敵対的レビューは不要です。
ルール: 送料は500円。5,000円以上は送料無料（ちょうど5,000円も無料）。
LemmaScript の //@ 仕様と証明ファイルを書いて、lake build まで実行してください。
コードはまだ直さないでください。失敗したら、出力をそのまま見せてください。
```

📸 **`demo-04-prompt.png`**: プロンプトを送った直後。`pdd-kit-manual` などのスキルが読み込まれる表示が入るとなお良い

📸 **`demo-05-question.png`**: 最初の撮影で、エージェントが実例の反例を示して「この順で進めてよいか」と聞いてきた画面を使います

> 最初の撮影（あいまいな頼み方、Lean 未導入）では、Copilot はコードを実行して反例を出し、「証明ではない」と断ったうえで進め方を聞いてきました。続けて「はい」と答えると、証明せずに `>=` へ直してテストを足しました。`plan` や敵対的レビューなしで証明まで進めるには、上のように **inline** と **lake build まで** を指定します。

📝 記録表 #2: 聞かれた質問と、書かれた仕様（`ensures`）の内容

> コマンドの実行やツールのインストールの許可を求められたら、内容を読んで許可します。
> `plan` を作ろうとしたら「plan は作らず inline のまま進めてください」と伝えます。
> 進み具合は `/pdd-kit:pdd-status` で確認できます。

## パート 4：証明の失敗と修正

エージェントが検証器を実行して、失敗を報告するまで待ちます。

**1. 貼った直後から失敗の報告まで**を撮ります（`demo-04-prompt.png`。パート 3 の📸と同じ画像で構いません）。

**2. 失敗**: 出力に `Pure.shippingFee total := 3` と出た場合は、証明が関数の中身を展開していません。このまま `>=` に直しても同じエラーになります。

📸 **`demo-06a-first-failure.png`**: `finish failed` と `total := 5000`、`Pure.shippingFee total := 3` が見える画面

次を送ります。

```text
反例の Pure.shippingFee total := 3 は実際の値ではありません。証明が関数の中身を展開していないためです。
src/shipping.proof.lean を velvet_vcgen [shippingFee] with finish [Pure.shippingFee] に直して、
コードはそのままで lake build をやり直してください。
```

📸 **`demo-06-proof-failed.png`**: `total := 5000` と `Pure.shippingFee total := 500` が見える画面（Copilot は `expose_names` を足すので、`✝` は付きません）

⚠️ `lake build` が走らずに終わった場合は「lake build を実行して、出力をそのまま見せてください」と伝えます。それでもだめなら[パート 7](#パート-7手で検証する予備) で撮ります。

失敗を撮ったら、直してもらいます。

```text
>= に直して、もう一度 lake build を実行してください。
```

📸 **`demo-07-proved.png`**: diff（`>` → `>=`）と、証明成功の表示

📝 記録表 #3: 失敗時と成功時の表示、`plans/` が作られたかどうか

## パート 5：信頼ゲート

Copilot を `/exit` してから実行します。

```bash
cd ~/pdd-shipping-demo
eval "$(pdd-kit tool env)"
clear
pdd-kit tool lemmascript trust src/shipping.ts
```

📸 **`demo-08-trust-gate.png`**: `proven shippingFee ...` と `trust account: justified`

⚠️ エージェントがファイル名や構成を変えた場合は、`git status` で確認して、そのファイルを指定します。

📝 記録表 #4: 出力

## パート 6：仕様に穴があると通ってしまう

**コピーした場所**で試します（本番のデモは壊しません）。

```bash
rm -rf /tmp/pdd-gap && cp -r ~/pdd-shipping-demo /tmp/pdd-gap && cd /tmp/pdd-gap
sed -i '/\/\/ Orders /d; s/total >= 5000 ? 0 : 500/total > 5000 ? 0 : 500/; s/total >= 5000 ==>/total > 5000 ==>/' src/shipping.ts
pdd-kit tool lemmascript install
eval "$(pdd-kit tool env)"
export PATH="$HOME/.pdd-kit/tools/lean/4.34.0/toolchains/leanprover--lean4---v4.34.0/bin:$PATH"
rm -rf .lake/build
clear
cat src/shipping.ts
lsc gen --backend=lean src/shipping.ts
lake build +«shipping.def» +«shipping.proof» 2>&1 | tail -4
```

📸 **`demo-09-spec-gap.png`**: `>` のコード、`ensures total > 5000` の仕様、`Build completed successfully` が同じ画面

⚠️ 次の場合は、[パート 7](#パート-7手で検証する予備) のファイルを使います。
- `ensures` の書き方がエージェントと違って `sed` が効かない（`cat` で確認する）
- `lake build` が `unknown module` で失敗する

📝 記録表 #5

## パート 7：手で検証する（予備）

会話がうまくいかなかったときも、ここのコマンドで `demo-06` 〜 `demo-09` を撮れます（記事の「裏側を手で動かしてみる」と同じ内容で、確認済みです）。

```bash
rm -rf ~/pdd-shipping-manual && mkdir -p ~/pdd-shipping-manual/src && cd ~/pdd-shipping-manual
cp ~/pdd-shipping-demo/package.json .
cp ~/pdd-shipping-demo/src/shipping.test.ts src/

cat > src/shipping.ts <<'EOF'
// 送料ルール: 送料は500円、5,000円で送料無料
export function shippingFee(total: number): number {
  //@ requires total >= 0
  //@ ensures total >= 5000 ==> \result === 0
  //@ ensures total < 5000 ==> \result === 500
  return total > 5000 ? 0 : 500;
}
EOF

cat > lean-toolchain <<'EOF'
leanprover/lean4:v4.34.0
EOF

cat > lakefile.lean <<'EOF'
import Lake
open Lake DSL
require LemmaScript from ".pdd-kit/vendor/LemmaScript"
package app where
  packagesDir := ".pdd-kit/vendor/LemmaScript/.lake/packages"
@[default_target]
lean_lib Src where
  srcDir := "src"
  roots := #[`«shipping.types», `«shipping.def», `«shipping.proof»]
EOF

cat > src/shipping.proof.lean <<'EOF'
import «shipping.def»

set_option velvet.semantics.termination "total"

prove_correct shippingFee by
  velvet_vcgen [shippingFee] with finish [Pure.shippingFee]
EOF

git init -q
pdd-kit tool lemmascript install
eval "$(pdd-kit tool env)"
export PATH="$HOME/.pdd-kit/tools/lean/4.34.0/toolchains/leanprover--lean4---v4.34.0/bin:$PATH"
```

失敗（`demo-06`）:

```bash
clear
lsc gen --backend=lean src/shipping.ts
lake build +«shipping.def» +«shipping.proof» 2>&1 | grep -E "✖|error:|case |assign"
```

修正して成功（`demo-07`）と信頼ゲート（`demo-08`）:

```bash
sed -i 's/total > 5000 ?/total >= 5000 ?/' src/shipping.ts
clear
git diff --no-index ~/pdd-shipping-demo/src/shipping.ts src/shipping.ts
lsc gen --backend=lean src/shipping.ts
lake build +«shipping.def» +«shipping.proof»
pdd-kit tool lemmascript trust src/shipping.ts
```

仕様の穴（`demo-09`）:

```bash
sed -i 's/total >= 5000 ? 0/total > 5000 ? 0/; s/total >= 5000 ==>/total > 5000 ==>/' src/shipping.ts
rm -rf .lake/build
clear
cat src/shipping.ts
lsc gen --backend=lean src/shipping.ts
lake build +«shipping.def» +«shipping.proof»
```

---

## パート 8：追加で撮る（任意）

記事の本文にはあるけれど、スクショがない 3 つです。**8-3 は PDD Kit を消すので、最後にやります。**

### 8-1. fast-check（0/1000 と 3/1000）

デモ用リポジトリは依存ゼロのままにしたいので、別のフォルダで試します。PDD Kit は使いません。

```bash
mkdir -p /tmp/pdd-pbt && cd /tmp/pdd-pbt
npm init -y >/dev/null && npm install fast-check@4.11.1

cat > pbt.mjs <<'EOF'
import fc from "fast-check";

const shippingFee = (total) => (total > 5000 ? 0 : 500); // バグ入り
const expected = (total) => (total >= 5000 ? 0 : 500);

for (const max of [1_000_000, 10_000]) {
  let found = 0;
  for (let seed = 0; seed < 1000; seed++) {
    const result = fc.check(
      fc.property(fc.integer({ min: 0, max }), (total) => shippingFee(total) === expected(total)),
      { seed, numRuns: 100 },
    );
    if (result.failed) found++;
  }
  console.log(`入力 0〜${max}: バグを見つけた実行 ${found} / 1000`);
}
EOF

clear
cat pbt.mjs
node pbt.mjs
```

📸 **`demo-10-fast-check.png`**: コードと、`0 / 1000`・`3 / 1000` の 2 行。シードを固定しているので、何度実行しても同じ結果になります

### 8-2. `>` のままだと信頼ゲートが `UNPROVEN`

証明が通った状態のコピーで、コードだけを `>` に戻します。

```bash
rm -rf /tmp/pdd-unproven && cp -r ~/pdd-shipping-demo /tmp/pdd-unproven && cd /tmp/pdd-unproven
sed -i 's/return total >= 5000/return total > 5000/' src/shipping.ts
pdd-kit tool lemmascript install
eval "$(pdd-kit tool env)"
lsc gen --backend=lean src/shipping.ts
clear
grep -nE "ensures|return" src/shipping.ts
pdd-kit tool lemmascript trust src/shipping.ts 2>&1 | grep -E "^(PROBLEM|proven|UNPROVEN|trust account)"; echo "exit=${PIPESTATUS[0]}"
```

📸 **`demo-11-unproven.png`**: `ensures total >= 5000` と `return total > 5000`、`UNPROVEN`、`exit=1`

### 8-3. `uninstall --purge`

まず `--dry-run` で、何が消えるかを撮ります。**この時点では何も消えません。**

```bash
clear
pdd-kit uninstall --purge --dry-run
```

📸 **`demo-12-uninstall-dry-run.png`**: 消すものとサイズの一覧、`Dry run: nothing changed.`

本当に消すのは、すべての撮影が終わってからです。消すと、撮り直しには再インストールと約 4.4 GB のダウンロードが必要になります。

```bash
pdd-kit uninstall --purge   # 一覧を確認して purge と入力
copilot plugin list         # pdd-kit がなくなっていれば OK
```

---

## 結果を残す（任意）

撮り終わった結果は、`main` を汚さないように別ブランチへ push します。

```bash
cd ~/pdd-shipping-demo
git switch -c verified
git add -A
git status --short   # .lake/ と .pdd-kit/ が含まれていないことを確認
git commit -m "docs: add PDD Kit verification result"
git push -u origin verified
```

⚠️ push するのは、撮影が全部終わってからにします。仕様や証明の入ったブランチがあると、撮り直しのときに Copilot が履歴から読んでしまう可能性があります。リポジトリは public なので、`plans/` などに個人情報がないかも確認します。

---

## 後片付け

```bash
pdd-kit uninstall --purge   # 8-3 で実行していなければ。一覧を確認して purge と入力（約 4.4 GB の証明ツールも消える）
rm -rf ~/pdd-shipping-demo ~/pdd-shipping-manual /tmp/pdd-gap /tmp/pdd-pbt /tmp/pdd-unproven /tmp/pdd-install.sh
```

## 撮影する画像の一覧

| ファイル名 | タイミング | 写すもの |
| ---- | ---- | ---- |
| `demo-01-tests-pass.png` | パート 1 | `>` のコードと `npm test` の成功 |
| `demo-02-install.png` | パート 2 | dry-run とインストール結果 |
| `demo-03-plugin-list.png` | パート 2 | `plugin list` と `mcp list` |
| `demo-04-prompt.png` | パート 3〜4 | 依頼と、失敗の報告まで |
| `demo-05-question.png` | 1回目の撮影 | 実例の反例と進め方の確認 |
| `demo-06a-first-failure.png` | パート 4 | 反例の値が `3` の失敗 |
| `demo-06-proof-failed.png` | パート 4 | 展開を指定したあとの反例 `500` |
| `demo-07-proved.png` | パート 4 | `>=` への修正と成功 |
| `demo-08-trust-gate.png` | パート 5 | `trust account: justified` |
| `demo-09-spec-gap.png` | パート 6 | 仕様の穴で通る様子 |
| `demo-10-fast-check.png` | パート 8（任意） | fast-check の 0/1000 と 3/1000 |
| `demo-11-unproven.png` | パート 8（任意） | `UNPROVEN` と `exit=1` |
| `demo-12-uninstall-dry-run.png` | パート 8（任意） | 削除対象の一覧 |

## 記録表

| # | 項目 | 結果 |
| ---- | ---- | ---- |
| 1 | インストールされたバージョン | |
| 2 | 境界の質問の有無、書かれた `ensures` | |
| 3 | 失敗・成功時の表示、`plans/` の有無 | |
| 4 | 信頼ゲートの出力 | |
| 5 | 仕様の穴の実験結果 | |

## 記事の文言を確認する箇所

- 「3. Copilot に証明を頼む」の HTML コメント付近: 質問の有無と内容を、実際の応答に合わせる
- 「Copilot はおおよそ次のような仕様を…」: 実際の `ensures` に差し替える
- 「4. 証明が失敗して…」の出力と感想: エージェントの表示に差し替える（今の出力は手で `lake build` した結果）
- 環境の表: バージョンが変わっていれば直す

## 公開前チェックリスト

- [ ] `demo-01` 〜 `demo-09` と `img-01` 〜 `img-04` が `images/` にある
- [ ] 画像に個人情報・トークンが写っていない
- [ ] 画像を GitHub に push して、raw URL が開ける
- [ ] 本文の HTML コメントを消した
- [ ] `ignorePublish: false` に変更
