---
title: >-
  【期限あり】年末年始までに確認したい GitHub の変更 12 件：pull_request_target・code review
  課金・モデルルール廃止ほか
tags:
  - GitHub
  - GitHubActions
  - GitHubCopilot
  - Security
  - devops
private: false
updated_at: '2026-12-06T20:08:12+09:00'
id: 5a80b542d256cc2f0bae
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ６日目のロホマン シャヒンです！
この記事は、[VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)の６日目です。

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

12月2日、GitHub Actions で `pull_request_target` が公開リポジトリで既定ブロックになりました。その翌日から、GitHub の Issue 検索に「CI が全部落ちた」という報告が並びはじめています。

> GitHub has introduced changes to Actions that is currently failing all CI runs in this repo.
>
> （出典: [publicsuffix/list#3736](https://github.com/publicsuffix/list/issues/3736)）

この変更は 11/2 に予告が出ていて、11/9 と 11/16 には 2 時間ずつの brownout（予行演習）もありました。それでも、12/3 以降に報告が相次いでいます。期限つきの変更って、気づいたときにはもう遅いことが多いんですよね。

そこで、11/20〜12/4 の GitHub Changelog と関連ドキュメントを読み直して、**年末年始から 2 月までに期限が来る変更**を 12 件にまとめました。個人の公開リポジトリ、Copilot Business / Enterprise の管理、GitHub App の開発、VS Code のどれかに関わっている方なら、1 件は当てはまると思います。

この記事で分かること:

- 12 件の期限と、自分に関係あるかどうかの見分け方
- 特に急ぎの 3 件（`pull_request_target`、12/30 の code review 課金、1/12 のモデルルール廃止）の確認手順
- 手元で試せるコマンドと、設定画面の場所

:::note warn
情報は 2026年12月6日時点の GitHub Changelog・Docs が元です。日付や仕様は変わる可能性があるので、実際に設定を変える前に、各セクションの出典リンクで最新の内容を確認してください。`pull_request_target` と code review 課金は管理者権限（または Organization owner の協力）が必要です。
:::

## TL;DR

![年末年始までの GitHub の期限つき変更を、時系列に並べたカレンダー図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/img-00-tldr-overview.png)

**何が起きた？**
12/2 から 2027年2月にかけて、GitHub と Copilot まわりで期限つきの変更が続きます。すでに施行された `pull_request_target` のブロックを皮切りに、12/30 には Copilot code review の課金の既定が変わります。

**12 件の一覧**

| 期限 | 変更 | 関係する人 |
| ---- | ---- | ---------- |
| **12/2（施行済み）** | `pull_request_target` が公開リポジトリで既定ブロック | 公開リポジトリの管理者 |
| 12/8 | 1 年間動きのないリポジトリで Dependabot alerts が自動オフ | 古いリポジトリの持ち主 |
| 12/8 | Actions のホステッドランナーで ARM32 のジョブ実行が終了 | ARM32 を使っている人 |
| 12/14 | Copilot のモデル 6 種を廃止 | Copilot の利用者・管理者 |
| 12/18 | MAI-Code-1.1-Flash（クラウド版）を廃止 | 同上 |
| **12/30** | Copilot code review の課金の既定が Organization に | Business / Enterprise の管理者 |
| 2027/1/1 | Billing usage report API が過去 24 か月分だけに | 請求データを API で取っている人 |
| 1/5 | Organization / Enterprise のプラットフォーム上限を導入 | 大規模な組織の管理者 |
| 1/5 | 新規の GitHub Apps / OAuth apps は期限つきトークンのみ | App を新しく作る開発者 |
| **1/12** | Targeted organization model rules が終了 | Business / Enterprise の管理者 |
| 2/1 | OAuth の redirect URI に fragment があると拒否 | OAuth / GitHub App の開発者 |
| 2月 | VS Code の Local harness を削除 | VS Code で Copilot を使う人 |

**急ぎの 3 件**: ① `pull_request_target` のブロック状況を Policies 画面で確認する ② 12/30 までに code review の課金元を明示する ③ 1/12 までに Targeted model rules を自分で移行する

**対象**: 項目ごとに異なります（Free / Team / Enterprise Cloud、Copilot Business / Enterprise など）。各セクションの冒頭に書いています。

## ① 12/2 施行済み：`pull_request_target` が公開リポジトリで既定ブロック

**対象**: GitHub Free / Team / Enterprise Cloud の公開リポジトリ。private / internal と GitHub Enterprise Server は対象外です。

出典: [pull_request_target enforcement begins December 2（GitHub Changelog, 2026/12/2）](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)

### 何が変わったのか

`pull_request_target` で動くワークフローは、**ベースリポジトリの文脈**で動いて、シークレットと書き込み権限のあるトークンを使えます。この性質のせいで、フォークからの PR のコードをうっかり実行すると、シークレットが盗まれたり、ビルドが乗っ取られたりします。これが "pwn request" と呼ばれる攻撃パターンです。

12/2 から、公開リポジトリでは、Actions の **event policy** で明示的に許可していない限り、`pull_request_target` がブロックされます。すでに設定済みの event policy があれば、それがそのまま優先されます。

![pull_request と pull_request_target の違いを、動くコード・トークン・シークレットで比較した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/img-01-prt-vs-pr.png)

ちなみに、告知の文言に少し揺れがあります。11/2 の告知は「すべての公開リポジトリ」、12/2 の再通知は「影響を受ける公開リポジトリ」で、Docs には「GA 前にデフォルトポリシーが適用されていたリポジトリが対象」とあります。文言だけでは、自分のリポジトリが対象かどうか分かりにくいですよね。そこで、検証用に作ったばかりの公開リポジトリで試してみました。結果は次のセクションにあります。

### 実際に何が起きているのか（OSS の現場）

Issue 検索で `pull_request_target` を引くと、12/3 以降の報告がいくつも出てきます。たとえば [ethereum/ERCs#2288](https://github.com/ethereum/ERCs/issues/2288) では、レビュー用のボットとラベル用のボットが、ジョブが始まる前に **Startup failure** で止まっていました。ログのメッセージはこうです。

> GitHub restricts `pull_request_target` on public repositories by default. To allow the event trigger, configure an Actions policy.
>
> （出典: [ethereum/ERCs#2288](https://github.com/ethereum/ERCs/issues/2288)）

私が読んでいて面白かったのは、publicsuffix/list の対応です（[#3736](https://github.com/publicsuffix/list/issues/3736)）。メンテナーは「`pull_request` に変えれば済む」とはせず、`pull_request_target` を残す判断をしていました。理由は、`pull_request` だと PR 側がワークフローファイルそのものを書き換えられるので、**検証の仕組みを PR 自身が差し替えられてしまう**から。そこで、event policy で `pull_request_target` を許可するワークフローを、2 ファイルだけに絞っていました。

「ブロックされたから `pull_request` に書き換える」が常に正解とは限らない、という好例だと思います。

### 手元でも再現してみた

検証用に、**個人アカウントで公開リポジトリを新しく作りました**（[srohoman-bot/github-2026-deadline-checklist-demo](https://github.com/srohoman-bot/github-2026-deadline-checklist-demo)）。ワークフローは 2 本だけです。

| ワークフロー | トリガー | 内容 |
| ------------ | -------- | ---- |
| `label-demo.yml` | `pull_request_target` | `echo` するだけ。PR のコードは checkout しない |
| `pr-control.yml` | `pull_request` | 比較用。同じく `echo` するだけ |

この状態で PR を 1 本作ると、同時に両方が起動します。結果は、`pull_request` の `pr-control` が成功して、`pull_request_target` の `label-demo` だけが **Startup failure** でした。

![同じ PR で起動した 2 つのワークフロー。pr-control は成功し、label-demo だけが Startup failure になっている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-01b-runs-list.png)

`label-demo` の実行を開くと、ジョブは 1 つも動かず、Annotations に ethereum/ERCs の Issue と**同じメッセージ**が出ていました。末尾には Docs へのリンクも付いています。

![label-demo の実行詳細。Status が Startup failure で、Annotations に「GitHub restricts pull_request_target on public repositories by default」というエラーが出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-01-startup-failure.png)

ここで意外だったのが、**このリポジトリには、ユーザーが作った policy が 1 件もない**ことです。後で出てくる Policies 画面は「You haven't created any policies」でした。それでもブロックされています。Docs の「GA 前からデフォルトポリシーが適用されていたリポジトリ」という書き方からは、新規の公開リポジトリは対象外かも、と読めます。ただ、私の環境では、作ったばかりのリポジトリでもブロックされました。「自分は新しいリポジトリだから大丈夫」とは、考えないほうがよさそうです。

### 背景：2 段構えの対策だった

今回のブロックは、夏に入った対策の**2 層目**です。

| 日付 | 内容 |
| ---- | ---- |
| 6/18 | `actions/checkout` v7 が GA。フォークの PR の head / merge コミットの checkout を、`pull_request_target` と `workflow_run` で拒否する |
| 7/20 | 同じ拒否を、サポート中の各メジャーのタグ（v1 を除く）にバックポート。**SHA・マイナー・パッチで固定している場合は対象外** |
| 11/9・11/16 | brownout（16:00〜18:00 UTC） |
| 12/2 | `pull_request_target` イベントそのものを、公開リポジトリで既定ブロック |

出典: [Safer pull_request_target defaults for GitHub Actions checkout（GitHub Changelog, 2026/6/18）](https://github.blog/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/)

6 月の changelog には、**カバーできていない経路**もはっきり書かれています。`run:` の中で `git` や `gh` を使って PR の head を取ってきて実行する、`issue_comment` など `pull_request_target` 以外のイベントで同じことをする、といった書き方は、checkout の拒否では止まりません。イベントごと止める 12/2 の対策は、その穴を埋める位置づけです。

### 自分のリポジトリを確認する

まず、手元のリポジトリで `pull_request_target` を使っているワークフローを探します。

```bash
# 1 リポジトリの中で
grep -rln "pull_request_target" .github/workflows

# 危ない形（フォークの head を取ってくる書き方）の目印
grep -rnE "pull_request\.head\.(sha|ref|repo)|refs/pull/|gh pr checkout|git fetch" .github/workflows
```

Organization やアカウント全体を調べるなら、`gh` のコード検索が手軽です（デフォルトブランチが対象です）。

```bash
gh search code "pull_request_target" --owner YOUR_ORG --extension yml \
  --json repository,path --jq '.[] | "\(.repository.nameWithOwner)  \(.path)"'
```

次に、Actions の policy の画面を開きます。リポジトリ・Organization・Enterprise の **Settings → Actions → Policies** です。

policy が 1 件もないリポジトリでも、画面の上部に「GitHub restricts `pull_request_target` on public repositories by default. To allow the event trigger, configure an Actions policy.」というバナーが出ていました。ブロックの対象になっているかどうかは、まずこのバナーで分かります。

![リポジトリの Settings → Actions → Policies。policy は 0 件で、上部に pull_request_target が既定で制限されているというバナーが出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-02-actions-policies.png)

左のサイドバーには、Policies の下に **Policy insights** もあります。ブロックされた実行（Evaluate 中の policy なら、ブロックされる予定の実行）は、ここで確認できます。

policy を 1 件も作っていない状態の `label-demo #1` を、Policy insights で見てみました。**Workflow run** として、`pull_request_target` の実行が **Blocked** で記録されています。右の「…」を開くと、「Actions policies → Restrict events → Push blocked」の順に、ブロックの理由が出ました。メッセージは Annotations と同じです。

![Policy insights。pull_request_target の Workflow run が Blocked として記録され、詳細に Actions policies の Restrict events で Push blocked と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-02b-policy-insights.png)

自分で policy を作っていなくても、**既定ルールによるブロックは Policy insights に残る**ので、「うちのリポジトリは影響を受けているか」の確認は、ここを見るのが確実です。

### 直し方は 3 通り

![ブロックされたときの 3 つの直し方を示したフローチャート](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/img-02-prt-three-fixes.png)

1. **`pull_request` に変える**: シークレットが要らない処理ならこれが最短です。フォークの PR は読み取り専用のトークンで動くので、安全側に倒れます
2. **ワークフローを分ける**: フォークのコードを扱う検証は `pull_request` で動かして、結果を artifact に保存します。書き込みが必要な後処理は、`workflow_run` で受けます。GitHub Security Lab の [Preventing pwn requests](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/) が、この形の元ネタです
3. **event policy で許可する**: どうしても `pull_request_target` が要るときの選択肢です。**ワークフローのファイル単位で絞れる**ので、必要なものだけ許可します

3 番目の手順は、Docs ([Governing execution of GitHub Actions workflows](https://docs.github.com/en/actions/how-tos/administer/control-workflow-execution)) だとこうなります。

1. **Settings → Actions → Policies** を開き、**New policy** から新しい policy を作る
2. 名前を付けて、**Enforcement status** を選ぶ。初期値は **Disabled** なので、**Active** にする（**Evaluate** なら、ブロックはせず Policy insights で影響だけ見られる）
3. **Target workflows** で、対象のワークフローを絞る
4. **Restrict events** にチェックを入れて、許可するイベントを選ぶ

![Settings → Actions → Policies で、New policy のメニューを開いたところ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-03a-new-policy-menu.png)

手順 3 では、**Add target** から **Include by pattern** を選び、**Workflow path pattern** にファイルパスを入れます。今回は `.github/workflows/label-demo.yml` だけにしました。`.github/workflows/release-*.yml` や `.github/workflows/**` のような fnmatch のパターンも書けます。

![Include by pattern のダイアログ。Workflow path pattern に .github/workflows/label-demo.yml を入力している](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-03b-include-pattern.png)

手順 4 は、気をつけたい点があります。**Restrict events は許可リスト**です。チェックを入れた直後は、最初から多くのイベントが選ばれた状態になっていたので、**Deselect all** で全部外してから、**Add values** で `pull_request_target` だけを足しました。`pull_request_target` の行には、「書き込み権限とシークレットを持ち、フォークから動かされても同じ。注意して使うこと」という警告アイコンも付いています。

![event policy の作成画面。Enforcement status は Active、Target workflows は label-demo.yml だけ、Allowed events は pull_request_target だけになっている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-03-event-policy.png)

この policy を作ってから、PR を閉じて開き直してみました。`label-demo` が再実行されて、今度は**成功**です（`label-demo #2`）。許可リストに入れたワークフローだけが動く、という動きを確認できました。

![policy を作ったあとの実行一覧。開き直した PR で、label-demo #2 と pr-control #2 がどちらも成功している。最初の label-demo #1 は Startup failure のまま残っている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-03c-allowed-success.png)

:::note warn
許可するのは、**そのワークフローがフォークの PR のコードを、シークレットや特権トークンつきで実行しない**と確認してからにしてください。公式 Docs の「危ない形」の例は、`ref` に PR の head を指定して checkout し、次のステップで `make test` を走らせるものです。checkout だけでは何も実行されませんが、次のステップで PR 側の `Makefile` が動くので、シークレットとトークンが丸ごと渡ります。
:::

```yaml
# 危ない形（公式 Docs の例）。コピーしないこと
on:
  pull_request_target:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - name: Test
        run: make test
```

## ② 12/30：Copilot code review の課金の既定が Organization になる

**対象**: Copilot Business / Copilot Enterprise の組織・Enterprise。

出典: [Copilot code review billing will default to the organization（GitHub Changelog, 2026/11/25）](https://github.blog/changelog/2026-11-25-copilot-code-review-billing-will-default-to-the-organization/)

### 何が変わるのか

今は、課金元を保存していないと、有料の Copilot ライセンスを持つメンバーのレビューは**メンバー本人の Copilot の枠**を使います。12/30 からは、課金元が未設定だと、そのリポジトリを持つ **Organization に課金**されます。

- すでに **Member** か **Organization** を選んでいる場合は、そのまま維持される
- AI Credits の従量課金が有効でない、billing lock がある、課金できる顧客がない、のいずれかなら、自動で **Member** になる
- ライセンスを持たないメンバー向けの別設定は変わらない

![Copilot code review の課金元を Member と Organization で比較した図。Lite / Balanced / Max の平均コストも載せている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/img-03-code-review-billing.png)

### どれくらい増えそうか

公式 Docs には、1 回のレビューにかかる AI Credits の目安が載っています（Actions の分数は含まない推定値です）。

| レビューの強度 | よくある範囲 | 平均の目安 |
| -------------- | ------------ | ---------- |
| Lite | $0.05〜$1 | $0.25 |
| Balanced | $0.25〜$5 | $1.50 |
| Max | $1.50〜$25 | $10 |

組み込みの既定は Balanced です。たとえば月に 200 本の PR をすべて Balanced でレビューすると、平均 $1.50 × 200 = **月 $300 前後**が目安になります（あくまで平均値での計算で、PR が大きいほど増えます）。

海外メディアの [i10X News](https://i10x.ai/news/copilot-code-review-dependency-scans-vulnerability-license-cost) も、同じ Docs の数字を引いて「レビュー 1 回ごとに AI Credits が増える」点を強調していました。12/3 に出た依存関係スキャン（脆弱性・ライセンス）も、**レビューで使う AI Credits を増やす**ので、課金元の設定とセットで見ておきたいところです。私の別記事にまとめています。

- [Copilot code review が PR 上で依存関係の脆弱性とライセンスを指摘してくれる：Dependabot との違いと注意点](https://qiita.com/shahin0809/items/d1a3fba8476a46d1d013)

### 設定の場所

選べるのは、次の項目です（Enterprise の画面の説明文は、そのまま引用します）。

| 選択肢 | 画面の説明 | 意味 |
| ------ | ---------- | ---- |
| **Default (Member)** | Inherit the GitHub default. | 未設定の状態。12/30 に Organization に変わる |
| **Let organizations decide** | Organizations can set their own policy. | Enterprise では決めず、各 Organization に任せる（Enterprise のみ） |
| **Member** | Use the member's Copilot entitlement. | メンバーの Copilot の枠を使う。枠を使い切ると、**レビューは失敗する**（Docs の記述） |
| **Organization** | Use the repository's owning organization's shared Copilot entitlement. | Organization に課金する。**AI Credits の従量課金が有効**であることが前提（予算の設定は任意） |

Organization の場合は、**Settings → Copilot → Code review** の **Choose how members with a Copilot license are billed** で選びます。ただし、Enterprise が課金元を管理している場合は、Organization 側では上書きできません。私の環境がそうで、Organization 側の Code review 画面には、この項目が見当たりませんでした。

その場合は、Enterprise の owner が、Enterprise の **AI controls → Copilot** を開いて選びます。画面の下のほうにある **Features & clients** の **Configure features & clients** が入口です。

![Enterprise の AI Controls → Copilot の画面。Models の下に Features & clients があり、Configure features & clients が赤枠で囲まれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-04a-enterprise-ai-controls.png)

**Features & clients** 画面の **Copilot code review** の配下に、**Choose how members with a Copilot license are billed** があります。未設定のときは **Default (Member)** と表示されて、その下に「The default will soon change to Organization. Choose Member to keep billing unchanged.」という変更予告が出ます。ドロップダウンを開くと、上の 4 つの選択肢が出てきます。

![Enterprise の Features & clients 画面。課金元のドロップダウンを開いたところ。Default (Member) にチェックが付き、Member が赤枠で囲まれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-04-billing-default.png)

「今のままで困らない」なら、**期限前に Member を明示的に選ぶ**だけです。この選択は、既定が変わったあとも維持されます。選ぶと、変更予告の注意書きは消えました。

![課金元に Member を選んだ状態。変更予告の注意書きが消えている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-05-billing-member.png)

:::note warn
Enterprise 全体の設定なので、配下のすべての Organization に効きます。Organization を選ぶと、請求が変わります。変更の前に、Enterprise の管理者や請求の担当者と確認してください。
:::

迷いどころは、次のとおりです。

| 選び方 | 向いているケース | 気をつける点 |
| ------ | ---------------- | ------------ |
| Member | 今の請求を変えたくない。レビュー量が少ない | 枠を使い切るとレビューが失敗する |
| Organization | レビューを止めたくない。費用を組織でまとめて管理したい | 従量課金で支出が増える。予算の上限を設定しておくと安心 |

## ③ 1/12：Targeted organization model rules が終了

**対象**: github.com と GHE.com の Copilot Business / Copilot Enterprise。

出典: [Targeted organization model rules are closing down（GitHub Changelog, 2026/12/1）](https://github.blog/changelog/2026-12-01-deprecation-of-org-model-targeting-rules-preview/)

特定の Organization にだけモデルを有効にする「Targeted model rules」（プレビュー）が、**2027/1/12 で終了**します。12/1 から、まだ使っていない Enterprise は新規に使い始められません。

1/12 に、GitHub が残っているルールを次のように自動で移行して、機能を削除します。

![Targeted model rules が 1/12 にどう自動移行されるかを、Before/After で示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/img-04-model-rules-migration.png)

- モデルを有効にするルールごとに、**ルールで名指しされた各 Organization で、そのモデルを Enabled にする**
- Enterprise でそのモデルが無効なら、Enterprise の設定を **Let organizations decide** にして、**ほかの Organization では Disabled** にする
- 「任意（optional）」にするルールも含めて、**ルールはすべて削除される**

ユーザーが使えるモデルが変わらないように設計された移行です。ただ、「自動でこうなる」を知らないまま 1/12 を迎えると、意図しない Organization でモデルが Disabled になっているかもしれません。自分で移行するなら、各 Organization の **Settings → Copilot → Models** でモデルの設定を直してから、ルールを削除します。Enterprise 側のモデルの設定は、先ほどの AI controls → Copilot の画面にある **Models** セクションです。私の環境では、**Enterprise teams mode** が Off で、**Configure models** は 12 モデルが有効でした。

Enterprise teams mode のプレビューを使っている場合は、ルールが今は効いていないので、対応は要りません。ただし、既存のルールを自分で移行したいなら、1/12 までに Enterprise teams mode をオフにする必要があります。

:::note
12/14 には、Copilot のモデル 6 種（Claude Fable 5、Claude Haiku 4.5、Gemini 3.8 Flash、Gemini 4 Argon、Grok 4.6、Kimi K3）の廃止も控えています。モデルの設定を見直すなら、この機会にまとめて確認すると二度手間になりません。Claude Haiku 4.5 は、年額プランの個人契約者には引き続き提供されます。
:::

## ④ 1/5：プラットフォーム上限と、新規 App の期限つきトークン

### Organization / Enterprise のプラットフォーム上限

**対象**: github.com の Free / Team / Enterprise Cloud と、データレジデンシーの ghe.com。GitHub Enterprise Server は対象外。

出典: [Upcoming GitHub platform limits protect the customer experience（GitHub Changelog, 2026/12/1）](https://github.blog/changelog/2026-12-01-upcoming-github-platform-updates-to-protect-the-customer-experience/)

| 項目 | ソフト上限 | ハード上限 |
| ---- | ---------- | ---------- |
| Organization あたりのユーザー数 | 25,000 | 50,000 |
| Organization あたりのチーム数 | 25,000 | 50,000 |
| Enterprise あたりの Organization 数 | 500 | 1,000 |
| Enterprise あたりのユーザー数 | 50,000 | 100,000 |

ソフト上限が近づくと、管理者にバナーとメールで通知されます。ハード上限に達しても、既存のリソースは削除されません。**メンバーの追加や Organization の作成といった「増やす操作」がブロックされる**ことがあります。すでに上限を超えている場合は、GitHub が現状に合わせたカスタム上限を割り当てる場合があります。多くの組織には無関係ですが、大規模な Enterprise の管理者は、いまの使用量だけ確認しておきましょう。

### 新規の GitHub Apps / OAuth apps は、期限つきユーザートークンのみ

**対象**: GitHub.com と GHE.com で新しく登録する App。**すでに発行済みのトークンは対象外**です。

出典: [New GitHub Apps and OAuth apps require expiring user tokens（GitHub Changelog, 2026/12/4）](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)

これまでも新規 App は期限つきトークンが既定でしたが、登録時にオプトアウトできました。1/5 からは、そのオプトアウトの設定が**なくなります**。

- ユーザーのアクセストークンは **8 時間**で失効する
- 一緒に受け取るリフレッシュトークン（**6 か月**有効）で、ユーザーに再ログインしてもらわず新しいトークンを取得する
- リフレッシュに使うと、**古いリフレッシュトークンと古いアクセストークンは使えなくなる**。新しいリフレッシュトークンを、保存し直す実装が必要

新しく App を作る予定があるなら、使っている SDK や認証ライブラリがリフレッシュトークンのフローに対応しているか、登録の前に確認しておきたいところです。既存の App で試すなら、GitHub Apps の Docs ([Refreshing user access tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/refreshing-user-access-tokens)) にあるとおり、`offline_access` スコープを要求すると、ユーザー単位で期限つきトークンを先に試せます。

設定の場所は、Docs によると、**Developer settings → GitHub Apps → 対象の App の Edit → Optional Features** にある **User-to-server token expiration** です。今回は検証用の App を作っていないので、画面は載せていません。

:::note
ちなみに、検証用リポジトリの Actions 画面には、「Upcoming change to GitHub App installation token format」というバナーが出ていました。こちらは**インストールトークン**（`ghs_`）の話で、ユーザートークンとは別です。形式は約 520 文字の `ghs_APPID_JWT` になっていて、長さを 40 文字と決め打ちしたり、短いカラムに保存したりしている実装は壊れます。移行用の一時的なヘッダーは 11/30 に廃止済みなので、App を作っている方は、あわせて確認してください（[Stateless GitHub App installation tokens rolled out](https://github.blog/changelog/2026-10-02-stateless-github-app-installation-tokens-rolled-out/)）。
:::

OAuth の開発者は、**2/1 の redirect URI の fragment 拒否**も合わせて見ておくと、まとめて片づきます。⑥ の表にあるとおり、コールバック URL に `#` が入っていると、2/1 から OAuth の認可リクエストが拒否されます。それまでは、アプリの設定画面に警告が出て、ログインするユーザーにも注意が表示されます。

## ⑤ 2月：VS Code の Local harness を削除

VS Code 1.146 で Local harness が非推奨になり、**2027年2月に削除**されます。Copilot harness は 1.143 から新規セッションの既定ですが、`.vscode/mcp.json` や `.prompt.md` などの古いカスタマイズは自動では移りません。移行の手順とつまずきポイントは、前に書いた記事にまとめています。

- [VS Code の Local harness は2027年2月に削除：Copilot harness へ移行する手順とつまずきポイント](https://qiita.com/shahin0809/items/ccb8a8ddf11d6cb4113d)

出典: [VS Code retires the Local harness in February 2027（GitHub Changelog, 2026/11/16）](https://github.blog/changelog/2026-11-16-vs-code-retires-the-local-harness-in-february-2027/)

## ⑥ 小さめの期限メモ

ここからは、短く済む 5 件です。

| 期限 | 内容 | やること |
| ---- | ---- | -------- |
| 12/8 | 1 年間動きのないリポジトリで、**Dependabot alerts が自動オフ**になる。既存のアラートは削除されずアーカイブされる | 動きのないリポジトリで、アラートを残したいものがないか確認する |
| 12/8 | Actions のホステッドランナーで、**ARM32（Linux / Windows）のジョブ実行が終了**する | ARM32 向けのジョブがないか確認する |
| 12/18 | MAI-Code-1.1-Flash の**クラウド版を廃止**。ローカル版は引き続き使える | 後継の MAI Code Flash に切り替える。Enterprise は、モデルのポリシーも確認する |
| 1/1 | **Billing usage report API** が、過去 24 か月分だけを返すようになる | 24 か月より古い請求データが要るなら、1/1 より前にエクスポートする |
| 2/1 | OAuth の認可リクエストで、**redirect URI に URL の fragment（`#`）があると拒否**される | コールバック URL に `#` がないか確認する |

出典: [Dependabot alerts will pause on inactive repositories](https://github.blog/changelog/2026-11-10-dependabot-alerts-will-pause-on-inactive-repositories/) / [Actions for ARM32 Linux & Windows retirement](https://github.blog/changelog/2026-11-12-actions-for-arm32-linux-windows-retirement/) / [Upcoming deprecation of MAI-Code-1.1-Flash in December](https://github.blog/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/) / [Billing usage report API limited to the past 24 months](https://github.blog/changelog/2026-12-02-billing-usage-report-api-limited-to-the-past-24-months/) / [Deprecating redirect URI fragments for OAuth and GitHub Apps](https://github.blog/changelog/2026-11-30-deprecating-redirect-uri-fragments-for-oauth-and-github-apps/)

Dependabot alerts は、1 年以内に動きがあったかどうかで決まります。GitHub が「動き」として数えるのは、**どれかのブランチかタグへの push、リポジトリの作成、Dependabot alerts を有効にした操作**です。1 年以上 push がないリポジトリは、こんなコマンドで洗い出せます（`2025-12-08` は 12/8 の 1 年前です）。

```bash
gh repo list YOUR_ORG --limit 200 --json name,pushedAt \
  --jq '.[] | select(.pushedAt < "2025-12-08") | .name'
```

push するとアラートは自動で戻って、1 年のカウントもリセットされます。手動で有効にする場合は、リポジトリの **Settings → Advanced Security** を開いて、**Dependabot alerts** をオンにします。なお、Enforced な security configuration で Dependabot alerts を有効にしているリポジトリは、対象外です。

![リポジトリの Settings → Advanced Security。Dependency Scanning の下の Dependabot で、Dependabot alerts が Off になっている（赤枠）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-08-dependabot-alerts.png)

Dependabot alerts が Off の、**1 年以上 push していないリポジトリ**で、実際にオンにしてみました。切り替えると、「Dependabot alerts needs the dependency graph to be enabled, so we'll turn that on too.」という確認が出て、**Dependency graph も一緒にオン**になります。

![Dependabot alerts をオンにした直後の画面。「Repository settings saved.」と表示され、Dependency graph と Dependabot alerts が On になっている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-2026-deadline-checklist/images/demo-08b-dependabot-enabled.png)

## 立場別チェックリスト

自分に関係あるところだけ、コピーして使ってください。

**公開リポジトリのオーナー・メンテナー**

- [ ] `pull_request_target` を使うワークフローを洗い出した
- [ ] Actions の Policies 画面と Policy insights で、ブロックされた実行がないか確認した
- [ ] `pull_request` への変更、ワークフロー分割、event policy での許可のどれかに決めた
- [ ] 1 年以上動きのないリポジトリの Dependabot alerts を、残すか決めた（12/8）

**Copilot Business / Enterprise の管理者**

- [ ] code review の課金元を、12/30 までに Member か Organization で明示した
- [ ] Organization 課金なら、AI Credits の従量課金と予算を確認した
- [ ] Targeted model rules の有無を確認し、1/12 までに自分で移行する／自動移行を受け入れるを決めた
- [ ] 12/14（6 モデル）と 12/18（MAI-Code-1.1-Flash）の廃止に合わせて、モデルのポリシーを見直した

**大規模な組織・請求を扱う管理者**

- [ ] Organization / Enterprise のユーザー数・チーム数・Organization 数が、ソフト上限（1/5 から）に近くないか確認した
- [ ] Billing usage report API で取っているデータが、24 か月を超えていないか確認した（1/1）

**GitHub App / OAuth app の開発者**

- [ ] 使っている SDK がリフレッシュトークンのフローに対応しているか確認した（1/5）
- [ ] コールバック URL に `#` がないか確認した（2/1）

**VS Code で Copilot を使っている人**

- [ ] Local harness から Copilot harness に移行した（2月）

## まとめ

- 年末年始から 2 月にかけて、GitHub と Copilot まわりには**期限つきの変更が 12 件**ある
- すでに施行された `pull_request_target` の既定ブロックでは、OSS の現場でも CI が **Startup failure** で止まる報告が出ている。私の検証でも、**作ったばかりの公開リポジトリで、policy が 0 件のままブロックされた**。Actions の Policies 画面と Policy insights で影響を確認して、`pull_request` への変更・ワークフロー分割・event policy での許可から選ぶ
- **12/30** には、Copilot code review の課金の既定が **Organization** に変わる。今のままなら、期限前に **Member** を明示的に選ぶ
- **1/12** に Targeted model rules が終了する。自動移行の中身を知ったうえで、自分で移行するか決める
- 新規 App のトークン期限（1/5）、redirect URI の fragment 拒否（2/1）、Local harness の削除（2月）は、開発者側の確認が要る

正直なところ、期限つきの変更は「一度全部書き出す」だけで、ずいぶん気が楽になりました。この記事のチェックリストが、年末の確認作業の足しになればうれしいです！期限が過ぎたり、公式の記述が変わったりしたら、この記事も更新していきます。

## 参考

- [pull_request_target enforcement begins December 2（GitHub Changelog, 2026/12/2）](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)
- [pull_request_target blocked by default December 2（GitHub Changelog, 2026/11/2）](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/)
- [Safer pull_request_target defaults for GitHub Actions checkout（GitHub Changelog, 2026/6/18）](https://github.blog/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/)
- [Securely using pull_request_target（GitHub Docs）](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)
- [Governing execution of GitHub Actions workflows（GitHub Docs）](https://docs.github.com/en/actions/how-tos/administer/control-workflow-execution)
- [Preventing pwn requests（GitHub Security Lab）](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/)
- [ethereum/ERCs#2288](https://github.com/ethereum/ERCs/issues/2288) / [publicsuffix/list#3736](https://github.com/publicsuffix/list/issues/3736)（OSS 側の対応事例）
- [Copilot code review billing will default to the organization（GitHub Changelog, 2026/11/25）](https://github.blog/changelog/2026-11-25-copilot-code-review-billing-will-default-to-the-organization/)
- [Configuring code review by GitHub Copilot（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/configure-code-review)
- [GitHub Copilot code review（GitHub Docs）](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review)
- [Copilot Code Review Dependency Scans: What They Catch, Miss and Cost（i10X News, 2026/12/4）](https://i10x.ai/news/copilot-code-review-dependency-scans-vulnerability-license-cost)
- [Targeted organization model rules are closing down（GitHub Changelog, 2026/12/1）](https://github.blog/changelog/2026-12-01-deprecation-of-org-model-targeting-rules-preview/)
- [Upcoming deprecation of selected GitHub Copilot models in December（GitHub Changelog, 2026/11/13）](https://github.blog/changelog/2026-11-13-upcoming-deprecation-of-selected-github-copilot-models-in-december/)
- [Upcoming GitHub platform limits protect the customer experience（GitHub Changelog, 2026/12/1）](https://github.blog/changelog/2026-12-01-upcoming-github-platform-updates-to-protect-the-customer-experience/)
- [New GitHub Apps and OAuth apps require expiring user tokens（GitHub Changelog, 2026/12/4）](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)
- [Refreshing user access tokens（GitHub Docs）](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/refreshing-user-access-tokens)
- [Deprecating redirect URI fragments for OAuth and GitHub Apps（GitHub Changelog, 2026/11/30）](https://github.blog/changelog/2026-11-30-deprecating-redirect-uri-fragments-for-oauth-and-github-apps/)
- [VS Code retires the Local harness in February 2027（GitHub Changelog, 2026/11/16）](https://github.blog/changelog/2026-11-16-vs-code-retires-the-local-harness-in-february-2027/)

## 📣 Microsoft Student Ambassadorsよりイベントのお知らせ

### 12/9(水) MS Tech Camp #26：GitHubを学ぼう

**学生・初学者向けの GitHub 勉強会**です（社会人の方も参加できます）。GitHub の基本と全体像、GH-900 とキャリアの話、学生目線の GH-900 ＆ GH-300 合格体験談、現場で活きる GitHub 活用術まで、約75分で一気に学べます。私も、オープニングと合格体験談で登壇します。

- 日時: 2026年12月9日(水) 21:00〜22:15
- 形式: オンライン（Microsoft Teams）、参加費無料
- 参加方法: カメラ OFF・ミュートでOK。質問は Teams のチャットで受け付けます
- 🔗 [MS Tech Camp #26 GitHubを学ぼう（connpass）](https://mspjp.connpass.com/event/412037/)

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot のモデル選びやコスパ、Metrics Viewer の進化、サポート業務での使い方など、10分 LT 2本と、25分のセッション2本をお届けします。12/14 のモデル廃止を踏まえた「どこでモデルを選ぶか」の話もあります。初参加の方も、聞くだけの方も大歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

※ 内容やタイムテーブルは、変更になる場合があります。最新の情報は、各 connpass のページを確認してください。
