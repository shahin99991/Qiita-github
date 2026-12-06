# 年末年始の期限つき変更チェックリスト デモ手順と撮影メモ

記事 [article-qiita.md](./article-qiita.md) に入れた実機スクリーンショットの撮影手順と、撮影の記録です。
**2026/12/6 に `demo-01` 〜 `demo-08b` を撮影して、記事に反映済みです。** 解説図（`img-00` 〜 `img-04`）は GPT Image で生成済みです。再撮影するときは、`images/` に**同じファイル名**で上書きして push すれば、そのまま表示されます。

- 画像保存先: `./images/`
- 画像URL形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/<ファイル名>`
- ファイル名は半角英数と `-` のみ（日本語名は raw URL で崩れることがある）

> ⚠️ **公開前の注意**: 画像を GitHub に push するまで raw URL は 404 になります。記事公開前に、必ず**画像を先に push**してください。

## 記事に使う画像

| ファイル名 | 内容 | 記事内の位置 | 撮影時刻 |
| ---------- | ---- | ------------ | -------- |
| `img-00` 〜 `img-04` | 解説図 5 枚（期限カレンダー、`pull_request` との違い、3 つの直し方、課金元、モデルルール移行） | TL;DR / ① / ② / ③ | 生成済み |
| `demo-01b-runs-list.png` | 同じ PR で `pr-control` は成功、`label-demo` だけ Startup failure | ① 手元でも再現してみた | 17:38 の実行を 19:27 に撮影 |
| `demo-01-startup-failure.png` | `label-demo` の実行詳細。Annotations に既定ブロックのメッセージ | ① 手元でも再現してみた | 18:04 |
| `demo-02-actions-policies.png` | Settings → Actions → Policies。policy 0 件でもバナーが出ている | ① 自分のリポジトリを確認する | 18:06 |
| `demo-02b-policy-insights.png` | Policy insights。policy 0 件の状態の `label-demo #1` が Blocked（Restrict events / Push blocked） | ① 自分のリポジトリを確認する | 20:02 |
| `demo-03a-new-policy-menu.png` | New policy のメニュー | ① 直し方は 3 通り | 18:07 |
| `demo-03b-include-pattern.png` | Include by pattern ダイアログ（`.github/workflows/label-demo.yml`） | ① 直し方は 3 通り | 18:08 |
| `demo-03-event-policy.png` | Active / 対象 1 ファイル / 許可イベントは `pull_request_target` だけ | ① 直し方は 3 通り | 18:11 |
| `demo-03c-allowed-success.png` | policy 作成後、PR を開き直すと `label-demo #2` が成功 | ① 直し方は 3 通り | 19:29 |
| `demo-04a-enterprise-ai-controls.png` | Enterprise の AI Controls → Copilot。Configure features & clients の入口 | ② 設定の場所 | 19:37 |
| `demo-04-billing-default.png` | 課金元のドロップダウン（Default (Member) の注意書きつき） | ② 設定の場所 | 19:38 |
| `demo-05-billing-member.png` | Member を選んだ状態（注意書きが消えている） | ② 設定の場所 | 19:39 |
| `demo-08-dependabot-alerts.png` | Settings → Advanced Security。Dependabot alerts が Off | ⑥ | 19:49 |
| `demo-08b-dependabot-enabled.png` | オンにした直後（Dependency graph も On、保存済み） | ⑥ | 19:50 |

**撮ったが、記事には使っていない画像**（セッションの作業フォルダに退避）:

- 新規 policy の空フォーム（`180732`）: 入力済みの `demo-03-event-policy.png` で足りる
- ターミナルで `gh pr close` / `reopen` を実行した画面（`193000`）: **Windows のユーザー名と PC 名がパスに映っている**ため、不使用。成功の裏取りは `demo-03c` で足りる
- Security overview の Dependabot alerts が Disabled の画面（`194917`）と、有効化の確認ダイアログ（`195002`）: 本文には確認ダイアログの文言だけ書いた

## 撮れていない画像（記事から外した）

- **Organization の Settings → Copilot → Models**（旧 `demo-06`）: 撮っていないので外した。Enterprise の AI Controls 画面（`demo-04a`）に Models セクションが写っているので、本文はそれを参照している
- **GitHub App の User-to-server token expiration**（旧 `demo-07`）: 検証用の App を作っていないので外した。本文に「画面は載せていない」と明記した

## 撮影前のチェック

- [ ] 個人情報・API キー・トークン・**メールアドレス**が映り込んでいない
- [ ] Organization 名・Enterprise 名・社内リポジトリ名が映る場合は、**ぼかすかトリミング**する（`YJK-Inc` など。依存関係スキャンの記事と同じ扱い）
- [ ] ブラウザは**英語 UI**（記事の設定名と合わせるため）。日本語 UI の場合は、本文の表記とずれないか確認する
- [ ] ダークテーマ / ライトテーマはどちらかに統一する
- [ ] 撮影前に、各ページの**最新の画面**で、記事の説明（設定名・メニューの順番）が合っているか見直す

## デモ A：`pull_request_target` のブロックを再現する（→ `demo-01` / `demo-02` / `demo-03`）

**使うもの**: 構築済みの検証用リポジトリ **[srohoman-bot/github-2026-deadline-checklist-demo](https://github.com/srohoman-bot/github-2026-deadline-checklist-demo)**（個人アカウントの**公開**リポジトリ。Internal / private では 12/2 のブロックが再現できません）。

### A-1. 構築済みの環境（2026/12/6 17:40 に構築・再現確認済み）

| 項目 | 内容 |
| ---- | ---- |
| `main` | `README.md` と、ワークフロー 2 本 |
| `.github/workflows/label-demo.yml` | `pull_request_target` で動く最小例（**PR のコードは checkout しない**、シークレットも使わない） |
| `.github/workflows/pr-control.yml` | 比較用の対照群。`pull_request` で動く |
| ブランチ `demo/trigger-prt` | `README.md` に 1 行足しただけの変更 |
| PR [#1](https://github.com/srohoman-bot/github-2026-deadline-checklist-demo/pull/1) | `demo/trigger-prt` → `main`。この PR で両方のワークフローが起動する |

**再現結果（作成直後に確認）**

| ワークフロー | イベント | 結果 |
| ------------ | -------- | ---- |
| `label-demo` | `pull_request_target` | ❌ **`startup_failure`**（実行 ID `47628900600`） |
| `pr-control` | `pull_request` | ✅ `success` |

- **作り立ての公開リポジトリでもブロックされました**。「GA 前からデフォルトポリシーが適用されていたリポジトリだけが対象」という Docs の読み方（記事で触れた文言の揺れ）より広く、新規の公開リポジトリでも効いています。記事の「自分のリポジトリが対象かどうかは Policy insights で見るのが確実」という書き方は、このままで問題ありません
- `GET /repos/{owner}/{repo}/actions/policies` は `total_count: 0`（policy が 1 件もない）でした。**ユーザーが作った policy が無くても、既定ルールでブロックされる**ことになります。Policy insights に既定ルール由来の実行が出るかは、A-3 で画面を確認してください
- `gh run view` では「This run likely failed because of a workflow file issue.」としか出ません。ブロックのメッセージは Web の実行画面で確認します

### A-2. Startup failure を確認する（→ `demo-01`）

すでに失敗した実行があるので、**そのまま撮れます**。

1. https://github.com/srohoman-bot/github-2026-deadline-checklist-demo/actions を開く
2. `label-demo` の実行（イベントが `pull_request_target`、赤い ❌）を開く
3. 📸 **`demo-01`**: 実行の一覧（**Startup failure**）か、実行の詳細に出る次のメッセージが入るように撮る（両方が 1 枚に入らなければ、詳細を優先する）
   > GitHub restricts `pull_request_target` on public repositories by default. To allow the event trigger, configure an Actions policy.

確認ポイント:

- 画面に出るメッセージの文言が、記事で引用している ethereum/ERCs の Issue のものと同じか。違えば、記事の引用は他人の事例のままで問題ないが、手元の文言を本文に足せる
- `pr-control`（`pull_request`）が成功している様子も、同じ一覧に写っていると、「`pull_request` は影響を受けない」という説明の裏取りになる
- アカウント名 `srohoman-bot` が映る。載せて問題ないか確認する（嫌ならトリミング）

> 手元で再現できなくなったとき（GitHub 側の挙動が変わったときなど）は、A-4 の手順で `pull_request_target` を許可しない event policy を**自分で**作って（Enforcement: Active）再現できます。その場合は、本文かキャプションに「自分の policy で再現した」と書き足してください。

### A-3. Policies 画面を見る（→ `demo-02`）

1. リポジトリの **Settings → Actions → Policies** を開く
2. 📸 **`demo-02`（撮影済み）**: policy が 0 件（「You haven't created any policies」）でも、上部に「GitHub restricts `pull_request_target` on public repositories by default」のバナーが出ている画面
3. 📸 **`demo-02b`（撮影済み）**: 同じサイドバーの **Policy insights**。policy 0 件でも、既定ルールによる Blocked が記録されていた

### A-4. event policy で許可する（→ `demo-03`）

1. **Settings → Actions → Policies** で新しい policy を作る
2. 名前を付ける（例: `Allow pull_request_target for label-demo`）
3. Enforcement status は、まず **Evaluate** で作り、動作を確認してから **Active** にする
4. 対象のワークフローを **`label-demo.yml` だけ**に絞る（ワークフローのファイル単位で絞れることが、記事の主張なので、この画面を必ず入れる）
5. **Restrict events** で `pull_request_target` を許可する
6. 📸 **`demo-03`**: policy の作成画面（対象ワークフローの絞り込みと、許可するイベントが両方見える状態）
7. PR を閉じて開き直すと、`label-demo` が再実行されます。**成功する**ことを確認する（記事には画像を入れないが、本文の「許可すれば動く」の裏取りになる）

```bash
gh pr close 1 --repo srohoman-bot/github-2026-deadline-checklist-demo
gh pr reopen 1 --repo srohoman-bot/github-2026-deadline-checklist-demo
gh run list --repo srohoman-bot/github-2026-deadline-checklist-demo --workflow label-demo.yml --limit 3
```

> ⚠️ **撮る順番**: `demo-01` と `demo-02` は、**policy を作る前**に撮ってください。許可 policy を作ったあとは、新しい実行がブロックされなくなります。先に撮った失敗した実行は、そのまま残ります。
> policy を作る前に Policy insights を確認し、**policy が無くても、既定ルールによるブロックが一覧に出るか**も見てください（出ない場合は、A-3 の撮影対象を、実行の一覧画面に切り替える）。

**後片付け**: 検証が終わったら、policy を削除して PR を閉じます。リポジトリは、記事の公開後も裏取りに使えるので、残しておくのがおすすめです。公開リポジトリのままで問題ないか（アカウント名が見える点）は、最終的に判断してください。

```bash
gh pr close 1 --repo srohoman-bot/github-2026-deadline-checklist-demo
```

## デモ B：code review の課金元を確認する（→ `demo-04` / `demo-05`）

**撮影済み**: 課金元は **Enterprise が管理**していて、Organization の Code review 画面には項目が出ませんでした。そのため、Enterprise の owner 画面（**AI controls → Copilot → Configure features & clients → Features & clients**）で撮っています（`demo-04a` / `demo-04` / `demo-05`）。以下は、再撮影するときの手順です。

**使うもの**: Copilot Business（または Enterprise）の Organization の owner アカウント。Enterprise が管理している場合は、Enterprise の owner アカウント。

> ⚠️ **実際の請求に関わる設定です**。`Member` を選ぶのは、「今のままの請求」を明示するだけなので安全ですが、**一度保存すると Default に戻せない可能性があります**。必ず `demo-04`（Default の状態）を**先に**撮ってから、`demo-05` に進んでください。Organization 課金（Organization を選ぶ）は**選ばないでください**。
> Enterprise が課金元を管理している場合、Organization 側では変更できません（その場合は、`demo-05` を Enterprise の owner の画面で撮るか、Organization の画面は「変更不可」の表示で代用します）。

1. Organization の **Settings → Copilot → Code review** を開く（Enterprise が管理している場合は、Enterprise の AI controls → Copilot → Configure features & clients）
2. **Choose how members with a Copilot license are billed** の項目までスクロールする
3. 📸 **`demo-04`**: 未設定の状態で **Default (Member)** と表示され、**12/30 の変更を知らせる通知**が出ている画面。項目名・選択肢・通知の文言が読めること
4. **Member** を選んで保存する
5. 📸 **`demo-05`**: **Member** が選択された状態の画面

確認ポイント:

- 通知の文言（12/30 に Organization 課金になる、という内容）が、記事の説明と合っているか
- 「Default」という選択肢がまだ選べるかどうか（Docs では、Default は「保存した選択がないときに表示される」とある）
- 画面上の表記が **Member / Organization / Default (Member)** のとおりか（Enterprise の場合は Let organizations decide も出る）
- Organization の名前が映る場合は、ぼかす

## デモ C：モデルの設定画面（未撮影・記事から外した）

Organization の **Settings → Copilot → Models** の画面は撮っていません。記事は、Enterprise の AI controls 画面（`demo-04a`）に写っている **Models** セクションを参照しています。追加で撮るなら、次のとおりです。

1. Organization の **Settings → Copilot → Models** を開く
2. 📸 モデルの一覧と、ポリシー（Enabled / Disabled など）の列が見える画面
3. 12/14 に廃止されるモデル（Claude Fable 5、Claude Haiku 4.5、Gemini 3.8 Flash、Gemini 4 Argon、Grok 4.6、Kimi K3）の行を赤枠で囲むと、本文の注記とつながる

## デモ D：GitHub App のトークン期限の設定（未実施・記事から外した）

検証用の GitHub App を作っていないため、画面は撮っていません。記事は、Docs の手順だけを書いています（画面は載せていない旨も明記）。撮るなら、次のとおりです。

1. **Settings → Developer settings → GitHub Apps** で、検証用の App を作る（または既存の App の **Edit** を開く）
2. サイドバーの **Optional Features** を開く
3. 📸 **User-to-server token expiration** の項目（Opt-in / Opt-out の状態が分かるもの）。App 名・App ID・Client ID・Client secret が映らないようにする
4. 任意: 認可 URL に `scope=offline_access` を付けて、返ってくる JSON に `expires_in`（8 時間 = 28800）と `refresh_token`（6 か月）が入るか確認する。取れたら本文に「実際に試すと…」と一言足せる

## デモ E：Dependabot alerts の設定（→ `demo-08` / `demo-08b`）

1. 1 年以上 push のないリポジトリを探す（本文のコマンド）

   ```bash
   gh repo list YOUR_USER --limit 200 --json name,pushedAt \
     --jq '.[] | select(.pushedAt < "2025-12-08") | .name'
   ```

2. 出てきたリポジトリの **Settings** で、Dependabot alerts の設定を開く（メニュー名は変わっている可能性があるので、実際の表示に合わせる）
3. 📸 **`demo-08`**: Dependabot alerts が有効になっている（または有効にできる）画面

確認ポイント:

- 実際の画面は **Settings → Advanced Security**。オンにすると「needs the dependency graph to be enabled, so we'll turn that on too」という確認が出て、Dependency graph も一緒にオンになる（本文に反映済み）
- 撮影したリポジトリは、**1 年以上 push していないもの**（本文もそう書いている）。GitHub による自動オフ（12/8 以降）の結果かどうかは確認していない
- 上のコマンドで何件ヒットしたかは、本文に書いていない。書くなら「私のアカウントでは N 件ありました」と一言足せる

## 撮影のコツ

- 赤枠をつけると、見てほしい場所が一目で分かる（`demo-02` のブロックされた実行、`demo-04` の通知文言、`demo-03` の対象ワークフローの絞り込み）
- コメントや通知が長いときは、**設定名・日付・選択肢**が入るように、拡大して撮る
- 撮影日時が分かるようにしておく（Changelog の記述が更新されたときに、どの画面がいつのものか辿れる）

## 公開前にやること

- [x] `demo-01` 〜 `demo-08b` を `images/` に保存し、記事に反映した（`ignorePublish: false` にした）
- [ ] **`images/` を、記事より先に GitHub へ push する**（raw URL が 404 のままになるため）
- [ ] `demo-03c` で、検証用 PR の実行が成功したあとの policy（`Allow pull_request_target for label-demo`）を、検証用リポジトリから削除するか決める
- [ ] 検証用リポジトリ（`srohoman-bot/github-2026-deadline-checklist-demo`）は、公開のまま残すか決める（画面にアカウント名 `srohoman-bot` が映っている）
- [ ] `demo-04a` / `demo-04` / `demo-05` は **Enterprise 全体の設定**の画面。`demo-05` で Member を保存済みなので、**課金元が Member に固定された**。意図どおりか、Enterprise の管理者と確認する
- [ ] すべての画像で、メールアドレス・Organization 名・App ID が映っていないか最終確認した
- [ ] **公開日が 12/8 以降になる場合**は、12/8 の 2 件（Dependabot alerts・ARM32）と、冒頭の「12/2 の翌日から…」の書き方を、過去形に直す。**12/9 以降なら**、宣伝セクションの 12/9 のイベントも外して、直近の 2 件に差し替える
- [ ] 宣伝セクションの connpass の日時・内容が、公開直前の情報と合っているか確認した（12/6 時点の内容を反映済み）
- [ ] 公開後、期限が過ぎた項目（12/30・1/5・1/12 など）を、記事に追記する（更新日を `updated_at` に残す）

## 解説図の再生成メモ

解説図は GPT Image で生成しました。文字を一字一句指定して描画させる方式で、生成後に誤字がないか目視で確認しています。内容を直したいときは、記事側の数字（日付・金額）と合わせて、同じファイル名で上書きしてください。

| ファイル | 描画している主なテキスト |
| -------- | ------------------------ |
| `img-00` | 年末年始までの GitHub 期限カレンダー（12/2・12/8・12/14・12/30・1/5・1/12・2/1・2月） |
| `img-01` | `pull_request` と `pull_request_target` の違い（動くコード・トークン・シークレット） |
| `img-02` | ブロックされたら：3 つの直し方 |
| `img-03` | Copilot code review の課金（Member / Organization、Lite $0.25・Balanced $1.50・Max $10） |
| `img-04` | Targeted model rules の 1/12 自動移行（Before/After） |

> 金額（`img-03`）は、GitHub Docs の「Estimated consumption」（2026/12/6 時点）の平均値です。Docs が更新されたら、図も作り直してください。
