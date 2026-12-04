# Copilot code review 依存関係スキャン デモ手順と撮影メモ

記事 [article-qiita.md](./article-qiita.md) に入れた実機スクリーンショットの撮影手順です。
2026/12/4 に `demo-01` 〜 `demo-08` を撮影して、記事に反映済みです。再撮影するときは、`images/` に**同じファイル名**で上書きして push すれば、そのまま表示されます。

- 画像保存先: `./images/`
- 画像URL形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/<ファイル名>`
- 解説図（`img-00` 〜 `img-02`）は生成済み。実機スクリーンショットは `demo-01` 〜 `demo-08`（撮影済み）

> ⚠️ **公開前の注意**: 画像を GitHub に push するまで raw URL は 404 になります。記事公開前に必ず画像を先に push してください。

## 撮影後にやること（残り）

実機の結果は、記事の「試してみる」に反映済みです。公開前に、次を確認してください。

- [ ] `images/` を、記事より先に GitHub へ push する（raw URL が 404 のままになるため）
- [ ] **`node-forge@1.4.3` の PR を撮ったとき、License compliance は on / off のどちらだったか**を確認する。記事は、設定には触れず「ライセンスの指摘は付かなかった」とだけ書いています。**on のままだった場合**は、`(BSD-3-Clause OR GPL-2.0)` のデュアルライセンスは指摘されなかった、という1行を ③ に足せます
- [ ] `demo-06`（lockfile だけの PR）に、PR 作成者のアカウント名（`srohoman-bot`）が映っている。載せて問題なければそのまま、嫌ならトリミングする
- [ ] `demo-01`・`demo-02`・`demo-07` に、Organization / Enterprise 名の**ぼかし**が入っている。ぼかしが十分か、最終確認する
- [ ] AI クレジットの消費は `demo-08` で反映済み。スキャンだけの追加分は、この画面からは分からない
- [ ] 検証用の PR（#1〜#4）を、マージせずに閉じる

## 記事に使う画像

| ファイル名 | 内容 | 記事内の位置 | 元のスクショ（撮影時刻） |
| ---------- | ---- | ------------ | ------------------------ |
| `img-00-tldr-overview.png` | TL;DR の概要図（生成済み） | TL;DR | - |
| `img-01-vs-dependabot.png` | 3つのチェックの比較図（生成済み） | Dependabot との違い | - |
| `img-02-scope.png` | 見えるもの・見えないもの（生成済み） | 見えるもの・見えないもの | - |
| `demo-01-settings-security.png` | リポジトリの Settings → Copilot → Code review の Security 欄（License compliance / Dependency vulnerabilities が On） | 有効化の手順 | 19:33:55 |
| `demo-02-org-settings-security.png` | Organization の同じ設定（リポジトリ全体の既定値） | 有効化の手順 | 19:33:18 |
| `demo-03-vuln-comment.png` | `node-fetch@2.6.6` の PR（#1）。概要コメントと、`package.json` の行へのインラインコメント | ① 脆弱性 | 19:42:51（上部のごちゃついた部分をトリミング） |
| `demo-04-license-comment.png` | `ffmpeg-static` の PR（#2）。License Compliance AI Scan のコメント | ② ライセンス | 19:49:57 |
| `demo-05-low-no-comment.png` | `node-forge@1.4.3` の PR（#3）。Approval recommended / No open issues | ③ Low | 19:51:00 |
| `demo-06-lockfile-only.png` | lockfile だけの PR（#4）。「レビューできるファイルがない」というコメント | ④ lockfile | 19:52:55 |
| `demo-07-enterprise-policies.png` | Enterprise の Copilot Policies（プレビュー機能の許可、課金元が Default (Member) など） | 有効化の手順 / 費用と課金 | 19:32:23 |
| `demo-08-usage-credits.png` | 検証用リポジトリの Usage（Copilot AI Credits 114.38 credits / $1.14、Actions Linux 6 min） | 費用と課金 | 20:03:53 |

元のスクショ（日本語名のファイル）は、リポジトリには入れず、セッションの作業フォルダに退避してあります。

## まだ撮れていない画像（任意）

- PR の **Files changed** 画面（`package.json` に `node-fetch` を足した差分）: 記事では、インラインコメントの中に差分が写っているので、なくても成立します

## 撮影前のチェック

- [ ] 個人情報・API キー・トークン・**メールアドレス**が映り込んでいない
- [ ] **Organization 名（`YJK-Inc`）が画像に映る場合、記事に載せてよいか**を確認する。載せたくなければ、ぼかすかトリミングする（リポジトリ名 `Copilot-code-review-DEMO` は検証用なので問題なし）
- [ ] Copilot の契約が、Pro / Pro+ / Max / Business / Enterprise のいずれか（Free は対象外）。`YJK-Inc` は **Business** プランで、有料シートは 6 席（2026/12/4 時点）
- [ ] Organization オーナーが、**プレビュー機能を許可**している（Copilot の Policies で確認）。許可していないと、手順 2 の Security 欄が操作できない
- [ ] Copilot code review を使うと **AI クレジットを消費**する。上限や予算を確認してから撮る
- [ ] ブラウザは英語 UI（記事の設定名と合わせるため）。日本語 UI の場合は、画像と本文の表記がずれないか確認する

## 検証環境（作成済み）

Enterprise の Internal リポジトリに、検証用の環境を用意してあります。

- リポジトリ: https://github.com/YJK-Inc/Copilot-code-review-DEMO（Internal）
- `main` には、依存パッケージのない最小の Node.js プロジェクト（`package.json` / `package-lock.json` / `src/index.js` / `README.md`）だけが入っています
- デモ用ブランチは push 済みです。**PR はまだ作っていません**（設定を有効にしてから作る必要があるため、手順 2 のあとに作ります）
- ルールセットは無し、**GitHub Code Security は無効**です。そのため、ライセンススキャンが「ルールセットで必須の結果がある」ことで止まることはありません。Dependency review action は使えない環境なので、記事の「Copilot のスキャンだけが使える非公開リポジトリ」の説明と同じ条件です

| ブランチ | base（PR の向き先） | 変更内容 | 記事内の位置 |
| -------- | ------------------- | -------- | ------------ |
| `demo/vuln-node-fetch` | `main` | `node-fetch@2.6.6` を追加（`package.json` と `package-lock.json`） | ① 脆弱性 |
| `demo/license-ffmpeg-static` | `main` | `ffmpeg-static@5.3.0` を追加 | ② ライセンス |
| `demo/low-node-forge` | `main` | `node-forge@1.4.3` を追加 | ③ Low |
| `demo-base/with-node-fetch` | - | `node-fetch@2.7.0` を入れた状態。PR は作らず、`demo/lockfile-only` の base にだけ使う | ③（任意） |
| `demo/lockfile-only` | `demo-base/with-node-fetch` | `package-lock.json` だけを変更（`node-fetch` を 2.6.6 に） | ③（任意） |

## 手順

### 1. ローカルに取得する（ブラウザだけで撮るなら不要）

```bash
gh repo clone YJK-Inc/Copilot-code-review-DEMO
cd Copilot-code-review-DEMO
git branch -r
```

> 環境の作り直しが必要になったときは、リポジトリの README と、各ブランチのコミットを見れば再現できます。コマンドは、ページ末尾の「環境の作り方（再現用）」にまとめました。

### 2. スキャンを有効にする（→ `demo-01` / `demo-02` / `demo-07`）

1. リポジトリの **Settings** を開く
2. サイドバーの **Copilot** → **Code review**
3. **Security** で **Dependency vulnerabilities** と **License compliance** を on にする
4. 📸 **`demo-01`**: Security 欄全体が入るように撮る（Organization の設定は `demo-02`、Enterprise の Policies は `demo-07`）

> Organization の設定が既定値になります。リポジトリで上書きした値が優先されます。**既定は off** なので、必ず手順 3 より前にやってください。設定が見つからないときは、Organization オーナーがプレビュー機能を許可しているか確認してください。

### 3. ① 脆弱性：node-fetch@2.6.6（→ `demo-03`）

```bash
gh pr create --repo YJK-Inc/Copilot-code-review-DEMO --head demo/vuln-node-fetch --base main \
  --title "feat: add node-fetch 2.6.6" --body "Copilot code review の依存関係スキャンの検証用 PR"
```

（ブラウザなら、https://github.com/YJK-Inc/Copilot-code-review-DEMO/pull/new/demo/vuln-node-fetch から作れます）

1. PR の **Files changed** で `package.json` の差分を開く
2. （PR の **Files changed** 画面は、記事では使っていません。インラインコメントに差分が写るため）
3. PR の **Reviewers** から **Copilot** を選んでレビューを依頼する
4. レビューが終わるまで待つ（数分かかることがあります）
5. 📸 **`demo-03`**: `node-fetch` の行に付いたコメントを撮る。**アドバイザリ名・重大度・修正済みバージョン**が読めること
6. 概要コメントの下部に「Review effort: Balanced」が出る（`demo-03` に写っています）

確認ポイント:

- 重大度は high、修正済みバージョンは `2.6.7`、アドバイザリは GHSA-r683-j2x4-v87g（CVE-2022-0235）の想定
- コメントが `package.json` の行に付くか、lockfile 側にも付くか
- 自動でレビューされる設定（Automatic Copilot code review）にしている場合は、手動の依頼は不要

### 4. ② ライセンス：ffmpeg-static（→ `demo-04`）

```bash
gh pr create --repo YJK-Inc/Copilot-code-review-DEMO --head demo/license-ffmpeg-static --base main \
  --title "feat: add ffmpeg-static" --body "Copilot code review の依存関係スキャンの検証用 PR"
```

1. PR で Copilot にレビューを依頼する
2. 📸 **`demo-04`**: `ffmpeg-static` の行に付いたライセンスのコメントを撮る

確認ポイント:

- `ffmpeg-static@5.3.0` のライセンスは `GPL-3.0-or-later`（`npm view ffmpeg-static license` で確認済み）。GitHub のアドバイザリは無し
- コメントが付かない場合は、**License compliance が on か**を確認する（このリポジトリにはルールセットがないので、ルールセット起因では止まらない）
- `ffmpeg-static` は、間接依存も lockfile に入ります（`@derhuerst/http-basic`、`https-proxy-agent` など約 19 件。ライセンスは MIT / ISC / Apache-2.0 が中心）。本体以外に追加のコメントが付いたら、それも撮っておく
- 間接依存の `parse-cache-control@1.0.1` は、lockfile 上でライセンス情報が空です。ドキュメントどおりなら「ライセンス情報がないパッケージは指摘されない」ので、**このパッケージにコメントが付かないこと**も確認ポイントです（記事の「ライセンス情報がないパッケージは対象外」の裏取りに使えます）

### 5. ③ Low は黙っている：node-forge@1.4.3（→ `demo-05`）

`node-forge@1.4.3` は、アドバイザリが Low の1件（GHSA-w73w-hhm4-q25p）だけ該当するバージョンです。ライセンスは `(BSD-3-Clause OR GPL-2.0)` のデュアルライセンスなので、**License compliance を off にして**脆弱性スキャンだけを見る方法もあります（記事は、on / off のどちらかには触れていません）。

```bash
gh pr create --repo YJK-Inc/Copilot-code-review-DEMO --head demo/low-node-forge --base main \
  --title "feat: add node-forge 1.4.3" --body "Copilot code review の依存関係スキャンの検証用 PR"
```

1. （任意）Settings で **License compliance** を off にする
2. PR で Copilot にレビューを依頼する
3. 📸 **`demo-05`**: レビュー完了後の Conversation。依存関係のコメントが付いていない様子

確認ポイント:

- 概要コメントは「Approval recommended」「No open issues」だった（Low があっても出る）
- 撮り終わったら、License compliance を off にしていた場合は on に戻す

### 6. ④ lockfile だけの変更（→ `demo-06`）

`demo/lockfile-only` ブランチは、`node-fetch@2.7.0` を入れた状態の `demo-base/with-node-fetch` から作ってあります。`main` ではなく、**`demo-base/with-node-fetch` に向けて** PR を作ります。

```bash
gh pr create --repo YJK-Inc/Copilot-code-review-DEMO --head demo/lockfile-only --base demo-base/with-node-fetch \
  --title "chore: lockfile only" --body "lockfile だけの変更。依存関係スキャンの対象外になるかの検証用 PR"
```

- **Files changed** で、変更が `package-lock.json` だけになっていることを確認する
- Copilot にレビューを依頼する。実際は、依存関係のコメントが付かないだけでなく、「レビューできるファイルがない」というコメントが返ってくる
- 📸 **`demo-06`**: Conversation（「Copilot wasn't able to review any files in this pull request」のコメント）

> ドキュメントでは「lockfile だけの変更では、スキャンは動かない」とされています。実機では、スキャン以前に、レビュー自体が走りませんでした。

### 7.（任意）AI クレジットの消費（→ `demo-08`）

- Organization（`YJK-Inc`）の **Billing and licensing** → **Usage** などで、AI クレジットの使用量を確認する（Business プランなので、12/30 以降の課金元の既定は Organization になります。現在の課金元の設定も一緒に見ておくと、記事の「12/30 の変更」の話に使えます）
- 📸 **`demo-08`**: Copilot code review の消費が見える画面
- 「スキャンで何クレジット増えたか」は、公式には公表されていません。比較するなら、スキャンを on / off にした同規模の PR を2本用意して見比べる

## 撮影のコツ

- 赤枠をつけると、見てほしい場所が一目で分かる（`demo-03` `demo-04` の、コメントの該当部分）
- コメントが長いときは、**アドバイザリ名・重大度・修正済みバージョン**が入るように、拡大して撮る
- 画像の幅は 1200px 前後に揃えると、Qiita で見やすい
- ファイル名は半角英数と `-` のみ。日本語のファイル名は raw URL で崩れることがある

## 後片付け

- [ ] 撮影が終わったら、開いた PR を閉じる（`gh pr close <番号> --repo YJK-Inc/Copilot-code-review-DEMO`）。マージはしない
- [ ] Copilot code review のレビューは、AI クレジットを消費し続けないように、**Automatic Copilot code review** を on にしていないか確認する
- [ ] 検証用リポジトリで変えた設定（Dependency vulnerabilities / License compliance）を、不要なら off に戻す。Organization 側の既定は変えていないか確認する
- [ ] 再撮影したいときは、PR を閉じて `gh pr create` をやり直せば、レビューを新しく依頼できる

## 環境の作り方（再現用）

作り直すときは、空のリポジトリで次のとおりに実行します（Node.js 22 / npm 10 で確認済み）。

```bash
# main: 依存なしの最小プロジェクト
npm init -y            # name / private / license(UNLICENSED) / scripts.start を整える
npm install --package-lock-only
git add -A && git commit -m "chore: initial demo repository" && git push -u origin main

# ① 脆弱性
git switch -c demo/vuln-node-fetch main
npm install --save-exact --package-lock-only node-fetch@2.6.6
git add -A && git commit -m "feat: add node-fetch 2.6.6" && git push -u origin demo/vuln-node-fetch

# ② ライセンス
git switch -c demo/license-ffmpeg-static main
npm install --save-exact --package-lock-only ffmpeg-static@5.3.0
git add -A && git commit -m "feat: add ffmpeg-static" && git push -u origin demo/license-ffmpeg-static

# ③ Low
git switch -c demo/low-node-forge main
npm install --save-exact --package-lock-only node-forge@1.4.3
git add -A && git commit -m "feat: add node-forge 1.4.3" && git push -u origin demo/low-node-forge

# ③（任意）lockfile だけの変更
git switch -c demo-base/with-node-fetch main
npm install --save-exact --package-lock-only node-fetch@2.7.0
git add -A && git commit -m "chore: add node-fetch 2.7.0" && git push -u origin demo-base/with-node-fetch
git switch -c demo/lockfile-only demo-base/with-node-fetch
npm install --package-lock-only node-fetch@2.6.6
git checkout package.json        # package.json を戻して、lockfile だけの変更にする
git add -A && git commit -m "chore: lockfile only" && git push -u origin demo/lockfile-only
```
