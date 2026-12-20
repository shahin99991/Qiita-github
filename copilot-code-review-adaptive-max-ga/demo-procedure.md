# デモ手順書：Copilot code review の Adaptive / Max GA（2026-12-15 の changelog）

記事 [article-qiita.md](./article-qiita.md) に入れるスクリーンショットを撮って、記事の文言を実機で裏取りするための手順書です。
**2026-12-21 に撮影を終えて、記事に反映済みです**（結果は「撮影結果と確認項目」）。パート 2〜6 の手順は、撮り直すときの参考として残してあります。

- 所要時間の目安（撮り直す場合）: **約40分**（準備10分、設定画面の撮影10分、レビューの実行と撮影20分）
- 画像の保存先: `./images/`（記事の画像パスは、すでに合わせてあります。**同じファイル名で上書きすれば、そのまま表示されます**）
- 元のスクリーンショット（日本語名のファイル）は、`./images/_original/` に退避してあります。記事に使ったのは、そのうち8枚です
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/<ファイル名>`
- 生成済みの図解（撮影不要）: `img-01-schedule.png` / `img-02-effort-levels.png` / `img-03-priority.png`（GPT Image 2.5 で作成。`images/` に入っています）
- 記事の frontmatter は `ignorePublish: true` にしてあります。**画像を push して、下の「公開前チェック」を終えてから `false` にします**

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで raw URL は 404 です。記事を公開する前に、必ず画像を先に push してください
> - **このレビューは AI クレジットを消費します**。目安は、Lite が 1 回 $0.25、Balanced が $1.50、Max が $10（平均）です。この手順は、実際にレビューを走らせる回数を絞ってあります（後述の「費用の見積もり」）
> - 個人情報・API キー・トークン・**メールアドレス**が映り込まないようにする。Organization / Enterprise 名が映る場合は、載せてよいかを確認して、ぼかすかトリミングする
> - 公式の画像（changelog のヘッダー画像など）は転載しない

## 記事に使う画像

| ファイル名 | 内容 | 記事内の位置 | 元のスクショ（撮影時刻、`_original/`） |
| ---------- | ---- | ------------ | -------------------------------------- |
| `img-01-schedule.png` | 12/15 〜 1/14 のスケジュール（生成済み） | 何がいつ変わるのか | - |
| `img-02-effort-levels.png` | 強度の4種類と費用の目安（生成済み） | 強度は4種類、Adaptive は3つから選ぶ | - |
| `img-03-priority.png` | 強度が決まる優先順位（生成済み） | 1/14 に、既定の強度が Adaptive に変わる | - |
| `demo-01-personal-review-effort.png` | 個人設定の Code review。Review effort level が `Default (Balanced)`、下に「Starting January 14, 2027, Default uses Adaptive instead of Balanced.」 | 1/14 に、既定の強度が Adaptive に変わる | 02:56:42 |
| `demo-02-repo-code-review-settings.png` | リポジトリの Code review 設定（Review effort level / Maximum review effort / Filter comments by severity の3項目） | 設定の場所 | 02:57:42 |
| `demo-03-reviewers-effort-menu.png` | PR の Reviewers で、Copilot の強度を選ぶメニュー（Adaptive / Lite / Balanced / Max） | PR ごとに強度を選ぶ | 02:59:11 |
| `demo-04-overview-effort-used.png` | Adaptive で依頼したレビューの overview コメント（`Review effort: Balanced (adaptive)`） | PR ごとに強度を選ぶ | 03:05:12 |
| `demo-05-holiday-discount-note.png` | 自動レビューが走った PR #6 の Conversation（割引の一行が、コメントの末尾に出ている） | 30% オフの条件 | 03:25:25 |
| `demo-06-severity-filter-menu.png` | Filter comments by severity のメニューを開いた画面 | 重大度フィルター | 03:08:58 |
| `demo-07-severity-labels-show-all.png` | Lite（Show all comments）で2回目にレビューした overview。Medium 2件、Low 1件 | 重大度フィルター | 03:13:10 |
| `demo-08-severity-high-only-rereview.png` | Show high only に変えて再レビューした overview。前のレビューの3件が残っている | 重大度フィルター | 03:17:30 |

記事に使わなかったスクショ（`_original/` に残してあります）: 個人設定のメニュー（02:56:56）、リポジトリの Review effort level のメニュー（02:57:52、03:01:22）、Maximum review effort のメニュー（03:01:12）、Reviewers で Adaptive / Lite を選んだ状態（03:02:15、03:10:06、03:14:03）、Show high only の設定画面（03:13:37）、ルールセットの作成画面と一覧（03:20:37、03:20:49、03:21:17）。**03:08:24 の「Commits」の設定画面は、このテーマと関係がないので、使っていません**。

## 撮影結果と確認項目

| ID | 確かめること | 結果（2026-12-21） | 記事の場所 |
| -- | ------------ | ------------------ | ---------- |
| V1 | 何も選んでいないときの表示 | ✅ `Default (Balanced)`。リポジトリ設定も同じ。**どちらも、すぐ下に「Starting January 14, 2027, Default uses Adaptive instead of Balanced.」と出る** | 1/14 に、既定の強度が Adaptive に変わる |
| V2 | 個人設定のメニューの項目と順番 | ✅ Default (Balanced) / **Adaptive** / Lite / Balanced / Max の順（Adaptive が2番目）。各項目に一言の説明が付く | 設定の場所 |
| V3 | リポジトリ設定の3項目 | ✅ 同じページに並ぶ。Maximum review effort は No limit / Lite / Balanced / Max。「Organization and enterprise limits still apply」の注記つき | 設定の場所 |
| V4 | Reviewers の強度メニュー | ✅ Copilot の名前の横に、いま効いている強度が出る。▾ で Adaptive / Lite / Balanced / Max。下に「Applies to this pull request for everyone.」。**Max が選べないケース（上限が低いとき）は、未確認** | PR ごとに強度を選ぶ |
| V5 | overview コメントの強度の文言 | ✅ 末尾に小さく `Review effort: Balanced (adaptive)`。手動で Lite を選ぶと `Review effort: Lite` | PR ごとに強度を選ぶ |
| V6 | 重大度のラベルの出方 | ✅ overview の issue 一覧に、Medium / Low / High のバッジが付く。インラインコメントの本文には、重大度の表記がない | 重大度フィルター |
| V7 | Show high only の効果 | ⚠️ **PR #5 の再レビューで、新しいインラインコメントは0件。ただし、新しい指摘がそもそも出なかっただけの可能性があり、フィルターの効果とは断定できない**。overview には、前のレビューの3件が残る | 重大度フィルター |
| V8 | 30% オフの表示 | ✅ 自動レビュー（PR #6）のコメントの末尾に「This automatic Adaptive review was 30% off for the holidays, through Dec 31. Terms」。**手動のレビュー3回には出ない**（API の本文でも、割引のマーカーは PR #6 にだけ） | 30% オフの条件 |

そのほかに、確かめられたこと:

- PR #5（Adaptive、手動、上限 Balanced）と PR #6（Adaptive、自動、上限 Balanced）の**どちらも、Adaptive は Balanced を選んだ**
- SQL インジェクションの指摘が **Medium**（Lite の要約文では「critical」と書かれているのに）。ループの境界のバグ（PR #6）は **High**
- 自動レビューは、PR #6 の作成から約2分で完了（Actions の「Running Copilot Code Review」が 1m39s）

**きれいに確かめ直す場合（V7）**: フィルターを先に **Show high only** にして、新しい PR を作り、High 以外の指摘が付くコードで、Medium / Low のコメントが**投稿されない**ことを見ます。ルールセットが有効なままだと、PR を作るだけでレビューが走って、AI クレジットを消費します。

## 費用の見積もり

| 何をする | 回数 | 強度 | 目安 |
| -------- | ---- | ---- | ---- |
| パート 5：Adaptive の動きを撮る | 1 | Adaptive（上限を Balanced にしておく） | 最大でも Balanced の $1.50 前後 |
| パート 6：重大度フィルターの比較 | 2 | **Lite を指定** | $0.25 × 2 |

メニューを開くだけの `demo-01` 〜 `demo-03` は、レビューを走らせないので、消費しません。**Max のレビューは、実際には走らせません**（Max は平均 $10 なので、メニューの撮影だけにします）。

## 撮影前のチェック

- [ ] Copilot の契約が、Pro / Pro+ / Max / Business / Enterprise のいずれか（個人設定の Code review 画面は、これらのプランが対象）
- [ ] 検証用リポジトリの **admin 権限**がある（Settings → Copilot → Code review を開けること）
- [ ] Organization のリポジトリを使うなら、オーナーが **Copilot code review を有効**にしている。Enterprise 側の **Maximum review effort** が **No limit か Max** になっている（Max を選べる状態にしないと、`demo-03` で Max が選べない可能性がある）
- [ ] ブラウザは英語 UI（記事の設定名と合わせるため）
- [ ] **元の設定を、先にメモする**（後片付けで戻すため）
  - 個人設定の Review effort level: ______（未選択なら `Default (Balanced)`）
  - リポジトリの Review effort level: ______ / Maximum review effort: ______ / Filter comments by severity: ______
  - Organization の Default review effort level / Maximum review effort: ______
- [ ] 12/31 23:59 PT（**日本時間では 2027/1/1 16:59**）までに撮れる。割引の対象にしたいなら、パート 5 は、自動レビュー + Adaptive で走らせる（パート 7 の任意手順）

## 検証環境

前作の記事で使った環境を、そのまま再利用できます。

- リポジトリ: https://github.com/YJK-Inc/Copilot-code-review-DEMO（Internal、Business プランの Organization 配下）
- `main` は、依存パッケージのない最小の Node.js プロジェクト。ルールセットは無し
- 新しく作るなら、private のリポジトリを1つ用意すれば足ります

## 手順

### 1. サンプルの PR を作る（重大度が混ざるコード）【作成済み】

重大度フィルターの比較（`demo-06` 〜 `demo-08`）には、**High / Medium / Low が混ざるレビュー結果**が必要です。次のコードを、`src/user-search.js` として追加した PR を、**2026-12-21 に作成済み**です。

- PR: https://github.com/YJK-Inc/Copilot-code-review-DEMO/pull/5（`demo/severity-mix` → `main`、タイトル `feat: add user search`）
- 変更ファイル: `src/user-search.js`（新規）と `src/db.js`（スタブ）の2つ
- 作成直後の状態: **Copilot のレビュー依頼・レビュー・コメントは、まだ0件**（約1分待っても、Actions の実行もなし）。**AI クレジットは、まだ消費していません**
- 以降の手順の「パート 1 の PR」は、この **PR #5** のことです

コードは、次のとおりです。狙いの重大度は、期待であって保証ではありません。**意図を書いたコメントは、スクリーンショットに写って不自然になり、Copilot の指摘も誘導してしまう**ので、コード中には入れていません。

| 関数 | 狙い |
| ---- | ---- |
| `findUser` | **High**：文字列連結の SQL（SQL インジェクション） |
| `loadProfile` | **Medium**：`catch` でエラーを握りつぶしている |
| `calc` | **Low**：未使用の変数 `unused`、`var` と大文字始まりの `Result` |

```js
const db = require("./db");

function findUser(name) {
  return db.query("SELECT * FROM users WHERE name = '" + name + "'");
}

async function loadProfile(id) {
  try {
    return await db.query("SELECT * FROM profiles WHERE id = ?", [id]);
  } catch (e) {}
}

function calc(a, b) {
  const unused = 1;
  var Result = a + b;
  return Result;
}

module.exports = { findUser, loadProfile, calc };
```

作り直すときは、次のコマンドです（`src/db.js` は `module.exports = { query: async () => [] };` のスタブ）。

```bash
gh repo clone YJK-Inc/Copilot-code-review-DEMO
cd Copilot-code-review-DEMO
git switch -c demo/severity-mix
mkdir -p src   # 上のコードを src/user-search.js に、スタブを src/db.js に保存する
git add -A && git commit -m "feat: add user search"
git push -u origin demo/severity-mix
gh pr create --base main --head demo/severity-mix \
  --title "feat: add user search" \
  --body "Copilot code review の重大度フィルター検証用 PR。マージしない"
```

> Copilot の指摘は、毎回同じとは限りません。High / Medium / Low が混ざらなかったら、コードを足して再レビューします。**PR はマージしません**。
>
> **PR #5 は、レビューを依頼するまで AI クレジットを消費しません**。自動レビューは走っていません（このリポジトリにルールセットは無く、PR 作成後も依頼は0件でした）。ただし、あなたの**個人設定で Automatic Copilot code review を on にしていると、新しく作る PR で自動レビューが走る**ことがあります。次に PR を作り直すときは、先にパート 2 で個人設定を確認してください。

### 2. 個人設定の Review effort level（→ `demo-01`）

1. 右上のプロフィール画像 → **Copilot settings** を開く
2. サイドバーの **Copilot** の下の **Code review** を開く
3. **Review effort level** のメニューを開く
4. 📸 **`demo-01`**: **何も選ぶ前**の画面全体を撮る（Review effort level が `Default (Balanced)` で、すぐ下に 1/14 の注記が出ている状態。選ぶと保存されて、`Default (Balanced)` の表示が消えるため）。メニューを開いた画面は、記事には使っていないが `_original/` に残してある

確認ポイント:

- **V1**: 何も選んでいないときの表示は、`Default (Balanced)` か（記事は、この表記で書いている）
- **V2**: メニューの項目名と並び順は、記事の書き方（Default (Balanced) / Adaptive / Lite / Balanced / Max）と合っているか
- メニューを閉じるときは、**選択しないで閉じる**（Esc など）。うっかり選んだら、メニュー先頭の **Default** を選ぶと、組み込みの既定に戻る

### 3. リポジトリの Code review 設定（→ `demo-02`）

1. 検証用リポジトリの **Settings** を開く
2. サイドバーの **Copilot** → **Code review**
3. **Review effort level**、**Maximum review effort**、**Filter comments by severity** が、同じ画面に入る位置までスクロールする
4. 📸 **`demo-02`**: この3項目が1枚に入るように撮る。縦に収まらなければ、ブラウザの表示倍率を 67% 前後に下げる（それでも収まらなければ、2枚に分けて、記事に2枚貼る）

確認ポイント:

- **V3**: 3項目の**実際のラベル名と選択肢**は、記事（Review effort level / Maximum review effort / Filter comments by severity、Show all comments / Show medium and high / Show high only）と合っているか。3項目が、本当に同じページにあるか
- Maximum review effort の選択肢が、**No limit / Lite / Balanced / Max** になっているか
- この時点では、**Maximum review effort は、いじらない**（次のパート 4 で、Max が選べる状態にしておくため）

### 4. PR の Reviewers で強度を選ぶメニュー（→ `demo-03`）

1. パート 1 の PR を開く
2. 右サイドバーの **Reviewers** で、**Copilot** の強度を選ぶ UI を開く
3. 📸 **`demo-03`**: メニューを開いた状態で、**Adaptive と Max が見える**ように撮る。**レビューは、まだ依頼しない**

確認ポイント:

- **V4**: 強度を選ぶ場所は、Reviewers の Copilot の横か（changelog は「Reviewers bar」と書いている）。Adaptive と Max が選べるか。Maximum review effort を下げたときに、Max が選べなくなるか（グレーアウトなど）は、パート 5 の前に一度確かめておくと、記事の説明に使える

### 5. Adaptive の動きと、overview コメントの強度（→ `demo-04`）

> ✅ **撮影済みです**。`demo-04` は、PR #5 に手動で Adaptive のレビューを依頼した結果（2026-12-21 03:05）で、末尾は `Review effort: Balanced (adaptive)` でした（V5）。PR #6（自動レビュー）でも、同じ文言でした。

撮り直すときだけ、次の手順にします。費用を抑えるため、**ここで Maximum review effort を Balanced に下げます**。

1. リポジトリの Settings → Copilot → Code review で、**Maximum review effort** を **Balanced** にする。**Review effort level** は **Adaptive** にする（現在は、この設定になっています）
2. 対象の PR の Reviewers で、Copilot の強度に **Adaptive** を選んで、レビューを依頼する
3. レビューが終わるまで待つ（PR #6 の自動レビューは、約1分40秒でした）
4. overview コメントを開いて、**使われた強度**が出ている箇所を探す
5. 📸 **`demo-04`**: overview コメントのうち、強度が出ている部分が読める範囲を撮る

確認ポイント:

- **V5**: ✅ **実測済み（PR #6、2026-12-21）**。overview コメントの末尾に、小さな文字（`<sub>`）で **`Review effort: Balanced (adaptive)`** と出る。Adaptive が選んだ強度に、**`(adaptive)` が付く**書き方です。記事の「Adaptive が選んだ強度が分かる」と矛盾しません。ブラウザの表示も、同じ文言か確認する：______
- Maximum review effort を Balanced にしているので、**Max は選ばれないはず**（上限を超えないことの裏取り）。PR #6 は **Balanced** でした（上限と同じ強度）。**Lite が選ばれるかは、PR の中身しだい**で、Adaptive の基準は公開されていません
- 前作の記事では、overview コメントの下部に `Review effort: Balanced` が出ていた（`(adaptive)` は付いていなかった）

### 6. 重大度フィルターの比較（→ `demo-06` 〜 `demo-08`）

> ✅ **撮影済みです**（PR #5 で3回レビュー。結果は「撮影結果と確認項目」の V6・V7）。撮り直すときだけ、次の手順にします。`demo-06` は、フィルターのメニューを開いた画面、`demo-07` は Show all comments のレビュー結果、`demo-08` は Show high only に変えた再レビューの結果です。**元の計画だった「A と B を左右に並べた1枚」は、作っていません**。B で新しいコメントが付かなかった理由を、フィルターの効果と断定できなかったためです。

費用を抑えるため、**この2回のレビューは Lite を指定**します（Reviewers で強度に Lite を選んで依頼）。

**A. Show all comments（既定）**

1. リポジトリの設定で、**Filter comments by severity** を **Show all comments** にする
2. パート 1 の PR で、強度を **Lite** にして、Copilot にレビューを依頼する
3. レビューが終わったら、コメントに付いた **High / Medium / Low** のラベルを確認する
4. 📸 **`demo-07`**: High / Medium / Low のバッジが並んでいる overview コメント

**B. Show high only**

1. 設定で、**Filter comments by severity** を **Show high only** にする
2. 同じ PR で、Reviewers の Copilot の横にある再レビューのボタン（🔄）を押して、**強度は Lite** で再レビューを依頼する
3. 📸 **`demo-08`**: 再レビューの overview コメントと、新しいインラインコメントが付かなかった様子

確認ポイント:

- **V6**: 重大度のラベル（High / Medium / Low）は、コメントのどこに、どう表示されるか
- **V7**: **Show high only** で、Medium / Low のコメントが**投稿されない**か（過去のレビューのコメントが残っているだけで、新しい投稿ではないことを区別する）。**Show medium and high** で、Low だけが消えることも、時間があれば確かめる（費用は Lite で $0.25）
- Docs の注意: 再レビューでは、解決済みのコメントが、もう一度付くことがある

### 7.（任意）AI クレジットの消費と、30% オフ【自動レビューまで実施済み】

記事の 30% オフの計算は、「平均の目安の単純計算」です。画面で確かめたいときだけ、やります。

> ✅ **実施済み（2026-12-21 03:22〜03:24）**
> - ルールセット `copilot-auto-review-demo`（id 30060645）を作成済み。対象は既定ブランチ、**Automatically request Copilot code review**・**Review new pushes**・**Review draft pull requests** が on
> - **PR #6**（`demo/auto-review-adaptive`、タイトル `feat: add order total calculation`。`src/order-total.js` に、ループの境界が1つ多い `<=` のバグを入れた）を作成。**作成から約2分で、自動レビューが完了**（Actions の「Running Copilot Code Review」が 1m39s、`copilot-pull-request-reviewer` が COMMENTED）
> - 設定は、**Review effort level = Adaptive、Maximum review effort = Balanced**。Adaptive は **Balanced** を選んだ
> - 指摘は **High が1件**（`<=` の境界）。overview コメントは「🟡 Changes recommended」で、High の件数がバッジ画像（alt は `High severity`）で出る。インラインコメントの本文には、重大度のラベルは入っていなかった
> - コメントの末尾に、「This automatic Adaptive review was 30% off for the holidays, through Dec 31. Terms」の一行が表示された（→ `demo-05`、V8）。本文には、割引のマーカー（`ccr-holiday-discount-percent-off:30` など、HTML コメントの形）も入っている。手動の3回のレビューには、どちらも出なかった
> - ⚠️ **ルールセットは有効なままです**。PR を作る・push するたびに、AI クレジットを消費します。撮影が終わったら、無効にしてください（後片付け）

1. **12/31 23:59 PT（日本時間 2027/1/1 16:59）まで**に、自動レビューを有効にする。リポジトリの **Settings → Rules → Rulesets** で、**Automatically request Copilot code review** を有効にしたルールセットを作る（✅ 済）
2. 強度は **Adaptive**、Maximum review effort は **Balanced** のまま、検証用の PR を1本作って、自動レビューを走らせる（✅ PR #6）
3. **Billing and licensing → Usage** で、Copilot の AI クレジットの消費を開く
4. 📸 **`demo-09`（任意。記事には、まだ入れていない。Usage の画面は、未撮影）**: 自動レビューの消費が見える画面

確認ポイント:

- **V8**: コメント末尾の割引の一行は、✅ 確認済み（`demo-05`）。残りは、**Usage の画面に 30% オフがどう出るか**（割引として別に出る / 金額に反映されるだけ / 見えない）で、**未確認**。見えなければ、記事は「目安の単純計算」のままにする
- 使う場合は、記事の「30% オフの条件」の末尾に、次の3行を足す（alt は、実際の画面に合わせる）

```markdown
<!-- 📸 demo-09: Usage の AI クレジット（差し替え先: copilot-code-review-adaptive-max-ga/images/demo-09-usage-credits.png） -->
![Billing and licensing の Usage。Copilot の AI クレジットに、自動レビューの消費が出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-09-usage-credits.png)
```

### 8.（任意）2027/1/14 以降の追撮

- 1/14 以降に、**強度を一度も保存していないアカウント**（または、個人設定を **Default** に戻したアカウント）で、個人設定の Review effort level の表示が **Default (Adaptive)** になっているかを確認する
- 変わっていたら、記事の「1/14 に、既定の強度が Adaptive に変わる」に1行足して、`updated_at` を更新する。**これは、1/14 を過ぎないと確かめられません**

## 撮影のコツ

- 見てほしい場所に、赤枠をつける（`demo-02` の3項目、`demo-04` の強度の行）
- 画像の幅は、1200px 前後に揃える（Qiita で見やすい）
- ファイル名は、半角英数と `-` のみ。日本語のファイル名は、raw URL で崩れることがある
- メニューを開いた状態の撮影は、マウスのカーソルを、項目の上に置かない（ハイライトが邪魔になる）

## 公開前チェック

- [x] `images/` に、`demo-01` 〜 `demo-08` を置いた（ファイル名は、記事と同じ）
- [x] 記事の画像の **alt テキスト**を、実際の画面に合わせて直した
- [x] 記事の `<!-- 📸 ... -->` のコメントを、すべて消した
- [x] V1〜V8 の結果に合わせて、記事の文言を直した（V1・V2・V3・V4・V5・V6・V8。V7 は断定を避けた書き方にした）
- [ ] 画像を、**記事より先に GitHub へ push** する（`images/` の `demo-01` 〜 `demo-08` と `img-01` 〜 `img-03`。push するまで raw URL は 404 です）。`images/_original/` を、リポジトリに入れるかどうかも決める
- [ ] 画像に、個人情報・メールアドレス・トークンが映っていないか、最終確認する（ユーザー名と Organization 名には、ぼかしが入っている。個人設定の画面には、表示名の `Shahin-sub` が映っている）
- [ ] **宣伝セクションのイベント**（12/21 のランチタイム勉強会、12/25 の Azureわいがや会）が、**開催済みになっていないか**を確認する（公開が 12/21 の 12:00 を過ぎる場合は、12/21 のイベントを、直近の別のイベントに差し替える）
- [ ] frontmatter の `ignorePublish: true` を `false` にする
- [x] 「関連する自分の記事」に、前作（4日目）の Qiita URL が入っている

## 後片付け

- [ ] 検証用の PR を、**マージせずに閉じる**（今回作った PR #5 と #6 は `gh pr close 5 --repo YJK-Inc/Copilot-code-review-DEMO` と `gh pr close 6 --repo YJK-Inc/Copilot-code-review-DEMO`。ブランチ `demo/severity-mix` と `demo/auto-review-adaptive` も、不要なら削除する）
- [ ] **自動レビューのルールセット `copilot-auto-review-demo`（id 30060645）を、無効にするか削除する**。有効のままだと、PR を作る・push するたびに AI クレジットを消費し続ける。**PR #5 に push すると、Review new pushes で自動レビューが走る**ので、パート 6 の前に、ルールセットを無効にしておくと安全（パート 6 は、手動で Lite を指定するため）
- [ ] 変えた設定を、**最初にメモした値に戻す**
  - リポジトリの Review effort level / Maximum review effort / Filter comments by severity
  - 個人設定の Review effort level（うっかり選んだ場合は、メニュー先頭の **Default** を選ぶ）
- [ ] Organization や Enterprise の設定は、変えていないことを確認する
