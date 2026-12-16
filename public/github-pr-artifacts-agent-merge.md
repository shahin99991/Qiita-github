---
title: PR artifacts と Agent Merge：エージェントが作った PR を、証跡つきでレビューする
tags:
  - GitHub
  - GitHubCopilot
  - AIエージェント
  - GithubCLI
  - コードレビュー
private: false
updated_at: '2026-12-17T00:22:27+09:00'
id: 9e0bf9daed8d313f064d
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ１６日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の16日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

エージェントが PR を出してくれるのは、本当にありがたいです。ただ、そのあとが地味に大変なんですよね。差分は読めても、「これ、ちゃんと動いたの？」「どの画面が変わったの？」は、コードだけだと分かりません。コメント欄に貼ってもらったスクリーンショットも、会話が伸びるとすぐ埋もれます。

12月15日（GitHub Copilot Day の日）に、この悩みに近い更新が2つ出ました。

- **Pull request artifacts**（Public preview）：PR に **Artifacts タブ**ができて、スクリーンショット・動画・HTML レポートなどの「証跡」を置ける
- **Agent Merge in the cloud**：レビューの指摘や code scanning alert まで、Copilot が PR 上で直してくれる

この2つを並べて、**エージェントが作った PR を、証跡つきでレビューして、詰まりは Copilot に直させる**流れを整理しました。公式の changelog と Docs に加えて、GitHub Community のコメントや海外の解説記事も読んでいます。

:::note warn
changelog・Docs・公式サンプルリポジトリ・Community の読み取りに加えて、**private のデモリポジトリで、2026年12月16日に実際に動かしました**。PR artifacts は **Public preview** で、仕様は変わる可能性があります。

試したのは、`gh pr-artifact` での公開、エージェント（`gh` のスキル）での公開、Agent Merge の Actions 失敗とレビュー指摘への対応、各設定画面です。**GitHub MCP Server 経由の公開、マージ競合の解消、code scanning alert への対応、PR ポリシーの作成は、試していません**（Docs の記載だけで書いている部分は、そのとおりに書いています）。
:::

## TL;DR

![記事全体の流れを示す解説イメージ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/img-00-tldr-overview.png)

**何が出た？**
PR に「証跡の置き場」（Artifacts タブ）ができて、Copilot の **Agent Merge** が「Actions の失敗・マージ競合・人と Copilot のレビュー指摘・code scanning alert」を自動で直せるようになりました。前者は Public preview、後者は全有料プランで使えます。

**実際に試して分かったこと**

| 確認したこと | 結果 |
| ------------ | ---- |
| Markdown artifact を `gh pr-artifact` で公開 | ✅ before / after のスクリーンショットつきで Artifacts に出た。同名で再公開すると Version 2 になる |
| HTML artifact | ✅ 既定は Source 表示で、Preview は押して切り替える。**`<script>` のボタンは動かず、inline の `onclick` は動いた** |
| 新しいコミットを push したあとの artifact | ⚠️ 古いコミットに紐づいたまま。既定の `list` は空になり、Artifacts タブでは **Outdated**（1 commit behind）と出る |
| `edit --body-file` で紐づけ直す | ⚠️ 紐づけは移るが、**本文が置き換わって画像が壊れた**。`--commit` だけにするのが安全そう |
| エージェントに公開させる | ✅ `gh` のスキルで、42秒・14 credits。本文は実際の差分と合っていた |
| 公式サンプルの API を認証なしで呼ぶ | ⚠️ 401（public リポジトリでも読めなかった） |
| Agent Merge：人のレビュー指摘 | ✅ 自分のレビュー（Comment）に反応して、2分ほどで修正コミットを push |
| Agent Merge：直し方が一つの Actions 失敗 | ✅ タイプミスを、1分ほどで1行だけ直した（テストは触らず） |
| Agent Merge：直し方が決まらない Actions 失敗 | ⚠️ **直さずに「人の判断が必要」と報告**。それでも 15.8 AI credits を使い、merge box は「finished」と表示 |
| Copilot の push のあとの CI | ⚠️ 既定では **承認待ち**（Approve workflows to run を押すまで動かない） |

**対象**: github.com。PR artifacts は Feature Preview で自分のアカウントに有効化。Agent Merge は有料の Copilot プランと、リポジトリの **Enable automations** ポリシーが必要です。

## 2つの機能は、何を解決する？

先に役割を分けておきます。

| 機能 | 解決すること | 状態 |
| ---- | ------------ | ---- |
| PR artifacts | エージェントが「何を確かめたか」を、会話に埋もれさせず PR に残す | Public preview |
| Agent Merge | CI の失敗・競合・指摘で PR が止まったとき、Copilot が自動で直す | 改善（全有料プラン） |

artifacts は「見せる」側、Agent Merge は「進める」側です。どちらも、**人が最後にレビューする**前提で、手前の負担を減らす機能だと思います。

## PR artifacts を使う

### 有効化と、置けるもの

有効化は、アカウントごとの Feature Preview です。

1. 右上のプロフィール画像 → **Feature preview**

![プロフィール画像のメニューから Feature preview を開く](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-01-profile-menu-feature-preview.png)

2. 一覧の **Pull Request Artifacts** を選んで、スイッチを On にする

![Pull Request Artifacts は、最初は Off](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-02-feature-preview-off.png)

![On にすると「Changes saved! Please reload the page」と出る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-03-feature-preview-on.png)

On にしたら、ページを再読み込みします。これで PR に **Artifacts** タブが出ます。Overview のタイムラインの上にも、Artifacts の欄が出ました。何も公開していなければ「No artifacts yet」です。有効化しただけでレポートが自動で作られるわけではない、と Docs にも書かれています。

![公開前の PR の Overview。Artifacts の欄は「No artifacts yet」](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-04-artifacts-empty.png)

置けるのは、Markdown か HTML のドキュメントです。Markdown はスクリーンショットや動画を添付できて、HTML は見た目つきのレポートにできます。changelog が挙げている例は、こんな感じです。

- 変更前後のスクリーンショット（デスクトップとモバイルの並べ比較）
- 読み込み時間などの性能比較
- アーキテクチャ図
- コードツアー（変更の概要とレビューの注目点）
- Copilot code review の要約

![PR の Artifacts タブの全体像と、公開する3つの方法（GPT Image 2.5 で作成。コミットへの紐づけは例です）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/img-01-artifacts-tab-overview.png)

### 公開する方法は3つ

changelog と Docs では、次の3つが案内されています。

| 方法 | 向いている場面 |
| ---- | -------------- |
| REST API（`PUT /repos/{owner}/{repo}/pulls/{pr_number}/artifacts/{name}`） | Actions や他の CI から公開する |
| GitHub CLI 拡張（`gh pr-artifact`） | 手元のターミナルから、またはエージェントに実行させる |
| GitHub MCP Server（v2.3.0 以降） | エージェントが artifact を読み書きする |

REST の `PUT` は、同じ名前なら更新で、なければ新規作成です。

#### gh pr-artifact で公開する

まず拡張をインストールします。

```bash
gh extension install github/gh-pr-artifact
```

レポートを Markdown で書いて、PR の URL を指定して公開します。
スクリーンショットや動画は、Markdown から参照して、`--attach` で1ファイルずつ渡します。

```markdown
## Before

![Before the change](./screenshots/before.png)

## After

![After the change](./screenshots/after.png)
```

```bash
gh pr-artifact publish PULL-REQUEST-URL \
  --name ui-walkthrough --body-file report.md \
  --attach ./screenshots/before.png \
  --attach ./screenshots/after.png
```

![gh pr-artifact publish を実行した結果。「Created artifact 1 (ui-walkthrough)」と出る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-05-cli-publish.png)

公開すると、PR の Overview の Artifacts の欄に、名前つきで並びます。「Current commit」は、いまの head に紐づいているという意味です。

![Overview の Artifacts の欄に ui-walkthrough が出た](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-06-artifacts-list-overview.png)

Artifacts タブで開くと、Markdown の中の before / after の画像も、そのまま表示されました。

![Markdown artifact に before / after のスクリーンショットが載った](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-07-markdown-artifact.png)

同じ名前でもう一度 `publish` すると、新しい artifact は増えず、**Version 2** に更新されました。`gh pr-artifact view` で見ると、編集履歴も残っています。

![同名で再公開すると、Version 2 になる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-08-artifact-version2.png)

![gh pr-artifact view の Edit history。Version 1 と 2 が並ぶ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-09-cli-view-history.png)

HTML のレポートは、ファイルをそのまま渡します。名前は、ファイル名になります（`report-script.html`）。

```bash
gh pr-artifact publish PULL-REQUEST-URL report.html
```

HTML artifact は、開くとまず **Source（コード）** が出ます。「Previewing runs this code, which may send its contents to external sites.」という警告があって、目のアイコンを押すと Preview に切り替わります。他の人が付けた HTML は、Source を読んでから Preview にするのがよさそうです。

![HTML artifact は、最初は Source が表示される](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-10-html-source.png)

![目のアイコンで Preview に切り替える](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-11-html-preview.png)

Community で「`<script>` が動かない」という報告が出ていたので、同じ形の HTML を試しました。`<script>` の `addEventListener` で動くボタンと、インラインの `onclick` で動くボタンを、1つずつ置いています。押してみると、**文字が変わったのは inline の方だけ**でした。

![inline の onclick のボタンだけ「Clicked!」になる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-12-html-script-test.png)

拡張の README に載っている、知っておくと詰まりにくい点もメモしておきます。

- 名前は、文字・数字で始まって終わる。日本語も使える。**数字だけの名前は避ける**（`edit` / `delete` が artifact 番号と読むため）
- 同じ名前で `publish` すると、自分の artifact が更新される。他の人の同名 artifact は触らない
- 内容は空でない UTF-8 テキスト。バイナリは拒否される
- 添付（`--attach`）は Markdown だけ。HTML には使えない
- `delete` は取り消せない。更新の取り消しは `edit --restore-version`

#### コミットとの紐づけ

artifact は、特定のコミットに紐づけられます。`gh pr-artifact` は、何も指定しなければ **PR の現在の head コミット**に紐づけます。

```bash
gh pr-artifact publish PULL-REQUEST-URL \
  --name verification-report --body-file report.md \
  --commit <40桁のコミット OID>
```

`list` は、既定で「現在の head 向けのバージョン」と「コミットに紐づけていないもの」を出します。古いコミットのものまで見たいときは `--commit all` です。

```bash
gh pr-artifact list 123 -R OWNER/REPO --commit all
```

実際に、公開したあとで同じ PR に1コミット push してみました。head が `1601fbf` に変わったので、既定の `list` は **「no artifacts found」**（空）です。`--commit all` を付けると、古いコミット（`d66a065`）に紐づいたままの2件が出てきました。

![push のあと、既定の list は空。--commit all で古いコミットの artifact が出る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-13-cli-list-commit-all.png)

新しい head に紐づけ直したいときは、`edit --commit` が使えます。私は、次のコマンドで試しました。

```bash
gh pr-artifact edit "$PR_URL" ui-walkthrough --body-file report.md --commit "$(git rev-parse HEAD)"
```

![edit --commit で紐づけ直すと、既定の list にも出る（COMMIT が 1601fbf）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-14-cli-edit-commit.png)

紐づけは移りましたが、**この書き方は良くなかった**です。`--body-file` を付けると、本文が `report.md` で丸ごと置き換わります。`publish --attach` のときは、画像のパスが GitHub の添付 URL（`https://github.com/user-attachments/...`）に書き換わっていたのに、`edit` では `./screenshots/before.png` のままです。その結果、Version 3 では before / after の画像が表示されなくなりました（後の画面で見えます）。

紐づけだけを変えたいなら、**`--body-file` を付けずに `--commit` だけ**にするのが安全そうです。README には「`--commit` を指定したときだけ、紐づけが変わる」とあります。この形は、私は試していません。

```bash
gh pr-artifact edit "$PR_URL" ui-walkthrough --commit "$(git rev-parse HEAD)"
```

画面側にも印があります。古いコミットに紐づいたままの artifact は、Artifacts タブのサイドバーで **Outdated** と表示されます（あとで出てくる画面で見えます）。

Docs には、**「どのコミットを評価したレポートか、読む前に確認してください」**という注意があります。エージェントが push を重ねる PR だと、ここが効いてきます。あとで Agent Merge の話と合わせて触れます。

### エージェントに公開させる

GitHub MCP Server の `pull_request_artifacts` 機能は、**既定で off**（Insiders モードでも off）です。ローカルサーバーなら、起動オプションか環境変数で有効にします。

```bash
# どちらか一方
--features=pull_request_artifacts
GITHUB_FEATURES=pull_request_artifacts
```

有効にすると、`pull_request_artifact_read`（一覧）と `pull_request_artifact_write`（`upsert` / `delete`）が使えるようになります。read-only モードでは読むほうだけが出ます。

削除には安全装置があります。MCP サーバーの feature flags のドキュメントによると、`delete` の前には、リポジトリ・PR 番号・artifact 名を、**フォームでユーザーに確認する**ことが求められます（MCP プロトコル `2026-07-28` 以降のクライアントが必要）。エージェントが勝手に消せない作りです。

`gh` 側には、エージェント向けのスキルも用意されています。

```bash
gh skill install github/gh-pr-artifact
```

今回は MCP Server は使わず、この `gh` のスキル（`/gh-pr-artifact`）で試しました。VS Code のエージェントに、こう頼んでいます。

```text
この PR（https://github.com/OWNER/REPO/pull/1）の変更を確認して、Markdown の artifact を「review-notes」という名前で公開して。
変更内容の短い説明と、レビュアーが確認すべき点を入れて。
```

最初は、URL を入れ忘れて「`PR_URL`」という文字のまま頼んでしまいました。すると、エージェントが「どの PR ですか？」と選択肢（#1〜#3）を出して聞き返してきたので、#1 を選んでいます。置き換え忘れには気づいてくれるようです。

結果は、**9ステップ・42秒・14 credits**（Claude Sonnet 5.5）でした。`review-notes` が、PR #1 の Artifacts に増えています。

![エージェントが review-notes を公開した。9 steps、42秒、14 credits](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-15-agent-publish.png)

中身は、変更の要約（色の before / after の表）と、「確認してほしい点」でした。

![エージェントが書いた review-notes。サイドバーには、古いコミットの report-script.html に Outdated の印が出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-16-review-notes-artifact.png)

確認してほしい点には、私が前の手順で入れた `<!-- touch -->` を「消し忘れのコメントでは？」と指摘する項目が入っていました。ほかには、WCAG のコントラストの確認と、`prefers-color-scheme` に対応していない点、変更が `index.html` だけでテストに影響しない点です。実際に `gh pr diff` と `gh pr-artifact list` を実行してから書いていて、差分と食い違う内容はありませんでした。

ここで、画像右の **Outdated** に注目してください。この artifact は、公開した時点の head（`1601fbf`）に紐づいています。このあと Agent Merge が修正を push すると、同じことが起きます（後述します）。

Docs には、**「エージェントが実際に何を確認したか、どのコミットを評価したかを、自分で確かめてください」**とも書かれています。今回は差分と合っていましたが、毎回そうとは限らないので、中身を読むのは人の仕事です。

### Actions と Copilot Automations からも公開できる

changelog には、「GitHub Actions・Agentic Workflows・Copilot automations で、artifact を公開する自動化が作れる」とあります。

Actions から公開するときの形は、公式サンプルリポジトリ（`github/pr-artifacts-getting-started`）のワークフローが参考になります。権限は `pull-requests: write` で、トークンは `github.token` を渡しています。

```yaml
permissions:
  contents: read
  pull-requests: write

jobs:
  publish:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v6
      - name: Publish artifact
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          gh api --method PUT \
            "repos/$GITHUB_REPOSITORY/pulls/$PR_NUMBER/artifacts/verification-report" \
            -f type=generic -f commit_oid="$HEAD_SHA" -F body=@report.md
```

`PR_NUMBER` と `HEAD_SHA` は、ワークフロー側で用意する想定の変数です。`-f type=generic -f commit_oid=... -F body=@file` という呼び方は、サンプルの `recipes/github.mjs` で使われているものです。

Copilot Automations は、12/15 の更新で **Read PR artifacts / Write PR artifacts** のツールが追加されました。changelog の例では、PR が ready for review になったら Copilot がブラウザでテストして、動画つきの結果を artifact として添付する、という使い方が挙がっています。Automations の基本は、[Agents タブの記事](https://qiita.com/shahin0809/items/b25905863e050f1d93aa)で整理しているので、ここでは触れません。

### 公式サンプルを REST で読んでみた

公式の `github/pr-artifacts-getting-started` に、artifact つきのサンプル PR（#1）があります。ブラウザで見る前に、`gh api` で一覧を取ってみました（読み取りだけです）。

```bash
gh api repos/github/pr-artifacts-getting-started/pulls/1/artifacts
```

ブラウザで開くと、サイドバーに3件が並んでいます。`Assessment` は、変更の要約とレビューの注目点を書いた Markdown です。

![公式サンプル PR の Assessment（Markdown）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-17-sample-assessment.png)

`Visual Diff` は HTML で、変更前後を重ねて見られるスライダーつきです。Source と Preview を切り替えて見られます。

![公式サンプル PR の Visual Diff（HTML）。before / after をスライダーで比べられる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-18-sample-visual-diff.png)

2026年12月16日に取得したところ、3件ありました。

| name | type | 作成者 | コミットとの紐づけ |
| ---- | ---- | ------ | ------------------ |
| Copilot Code Review | `generic`（Markdown） | Copilot | なし（`commit_oid` が null） |
| Assessment | `generic`（Markdown） | 人のアカウント | あり（head コミット） |
| Visual Diff | `embedded_html` | `github-actions[bot]` | あり（head コミット） |

気づいた点が3つあります。

- **Copilot code review の要約は、artifact として入る**。changelog の「Copilot code review publishes its overview as an artifact」は、この `Copilot Code Review` のことのようです
- Visual Diff の本文は約 1 MB の HTML で、Actions のボットが公開していた。**人もエージェントも bot も、同じ仕組みで公開する**前提の作りです
- 同じ API を、認証なしの `curl` で呼ぶと **401**（`Requires authentication`）。public リポジトリでも、匿名では読めませんでした

![認証つきの gh api は一覧が返り、認証なしの curl は 401 になる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-19-api-auth-and-anonymous.png)

最後の点は、[Issue artifacts の記事](https://qiita.com/shahin0809/items/781347b543fa2fb70952)で確かめた挙動と違います。Issue artifacts は、public リポジトリなら認証なしでも本文つきで読めました。PR artifacts は Public preview なので、今後変わるかもしれません。

サンプルの `Assessment` は、レビューの「注目点」の書き方の見本になります。「Engineering + High で絞ると、この2件だけ出るはず」「Quick add を2回続けて、IDが重複しないこと」のように、**レビュアーが手を動かして確かめる手順**が書いてありました。画面のスクリーンショットだけでなく、「どこを見ればいいか」まで入れるのが、良い artifact なのかなと思います。

### 海外の Community で出ていた声

PR artifacts のアナウンスには、12/15〜12/16 の2日間で10件ほどコメントが付いていました。2026年12月16日時点で、実用上気になった点を拾います。

- **HTML の `<script>` が動かない**：`<script>` タグ内の JavaScript は実行されず、インラインの `onclick` は動く、という報告が複数ありました。**私の環境でも、同じ結果でした**（前に載せた画像のとおり、inline のボタンだけ動きました）。ネットワークリクエストもブロックされている（`connect-src 'none'`）とのことで、Vitest の単一 HTML カバレッジレポートが真っ白になる例が挙がっています。回避策を書いた人もいますが、仕様が固まるまでは、**HTML artifact は `<script>` なしで動く作りにするのが無難**だと思います
- **有効化が個人単位**：「組織やリポジトリ単位で有効にしたい」という要望が出ています。モノレポで、チーム全員に個別の opt-in をお願いするのは大変、という話です
- **セキュリティと可視性の質問**：private リポジトリで誰が見られるか、HTML のサンドボックスはどうなっているか、監査ログ・サイズ上限・削除はどうなるか、という質問が出ていました。私が確認した範囲では、Docs の Availability や Publishing の節に、この点の記載は見つかっていません
- **機能の要望**：Actions 専用のアクション、artifact の一部を選んでコメントする機能、PR Overview にプレビューを出す機能、など

ここは公式の返答待ちなので、チームで使うときは、**公開してよい内容かどうかを自分たちで線引きしておく**のがよさそうです。

## Agent Merge を使う

### 12/15 で何が増えた？

Agent Merge は、PR を Copilot に見張らせて、マージを止めているものを自動で直させる機能です。10月28日にクラウド（github.com）に入ったときは、直せるのは「Actions の失敗」と「マージ競合」の2つでした。12/15 の changelog で、次の3つが増えました。

- Copilot code review のレビュー指摘
- 人のレビュー指摘（書き込み権限のある人のもの）
- code scanning alert（GitHub Advanced Security）

![Agent Merge が直せる5種類の詰まりと、残る人の仕事（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/img-02-agent-merge-blockers.png)

### PR 単位で使う

PR の Conversation（Overview）を下までスクロールして、merge box を見ます。

1. **Copilot can watch this pull request** の欄の **Watch and fix** を押す（▼ から対象を選ぶ）
2. Copilot に直させたいものを選ぶ（**Automatic actions**）
   - Fix failed Actions workflows
   - Resolve merge conflicts
   - Address review feedback
   - Address Copilot code review feedback
   - Address code scanning alerts

私が開いたときは、「Fix failed Actions workflows」と「Address code scanning alerts」にチェックが入っていました。**人のレビュー指摘（Address review feedback）は、自分で On にする必要があります。**

![merge box の Watch and fix の▼で、直す対象（Automatic actions）を選ぶ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-20-watch-and-fix-menu.png)

有効にすると、merge box が「Copilot is watching this pull request」に変わります。選んだ対象が書かれていて、直す対象外のものは「disabled」と出ます。作業を探している間は「Copilot is checking for work」です。

![Watch and fix を有効にした直後の merge box。「Copilot is checking for work」](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-21-merge-box-checking.png)

選んだ詰まりが出ると、Copilot がクラウドの開発環境で修正を始めます。進み具合は、merge box の欄から **View session** で見られます。止めたいときは **Unassign Copilot** です。有効にした本人か、リポジトリの書き込み権限がある人が操作できます。

では、実際に3つの PR で動かした結果です。

### 試した①：直し方が決まらない失敗は、直されなかった

PR #2 は、`src/greeting.js` の挨拶を `Hello` から `Hi` に変えて、テストが落ちるようにしてあります。**Fix failed Actions workflows** だけを選んで、Watch and fix を押しました。

結果は、**Copilot は何も変更しませんでした**。セッションの報告は、こういう内容です（要約です）。

- 落ちているのは `test/greeting.test.js`（`Hello, Qiita!` を期待）。PR の変更で `Hi, Qiita!` が返る
- 直し方は2つある。**テストを `Hi` に合わせるか、挨拶を `Hello` に戻すか**
- PR のタイトルは「Change the greeting」で、本文は「わざとテストを壊している」と書いてあるので、どちらが正しいか決められない
- だから変更せず、**人の判断が必要**として報告する

![セッションの報告。「I made no changes」。どちらが正しいか、人の判断が必要だと書かれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-22-session-no-change.png)

気をつけたいのは、次の2点です。

- merge box には「**Copilot finished fixing Actions workflows**」と出ます。**「finished」でも、直ったとは限りません**。コミット数も1のままでした
- それでも、**このセッションは 15.8 AI credits、1分24秒**でした（モデルは Copilot Fusion）。直せなくても消費はします

![merge box は「finished fixing」と出るが、実際は変更なし](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-23-merge-box-finished.png)

私のデモが、「わざと壊した」と本文に書いたせいで、迷いやすくなっていたのは確かです。ただ、**PR のタイトルと本文が、意図を読むための根拠になる**ことは分かりました。Agent Merge に任せたいなら、PR の説明に「どうなってほしいか」を書いておくのが効きそうです。報告には、リポジトリのカスタム指示（テストを skip しない、など）のことは出てきませんでした。

### 試した②：直し方が一つなら、1分ほどで直った

じゃあ、直し方が一つしかない失敗なら、どうなるでしょうか。PR #4 では、挨拶の文字列を `Hello` から **`Helo`**（タイプミス）に変えて、テストが落ちるようにしました。PR の本文は「Small wording tweak」とだけ書いています。

この PR は、**Watch and fix を押していません**。先に、ユーザー設定で「Enable Agent Merge automatically for pull requests I create」を On にしていたので（後述します）、その設定で自動有効になったようです。PR のタイムラインには、こう並んでいます。

| イベント（タイムラインの表示） | 時刻（UTC） |
| ------------------------------ | ----------- |
| assigned Copilot | 15:05:31 |
| Copilot started work to fix failing Actions workflows on behalf of ... （View session ボタンつき） | 15:06:27 |
| Copilot finished work on behalf of ... | 15:07:29 |

「**failing Actions workflows を直すために作業を始めた**」と、始めた理由がタイムラインに書かれます。作業の開始から終了まで、1分ほどです。Copilot が push したのは、`src/greeting.js` の1行だけでした。

```diff
 export function greet(name) {
-  return `Helo, ${name}!`;
+  return `Hello, ${name}!`;
 }
```

コミットメッセージは `Fix greeting typo ("Helo" -> "Hello") that broke the test` で、Copilot との共作者の表示も付いています。**テストは書き換えていません**。PR #2 と違って、「どちらが正しいか」がテストから一意に決まるので、迷わなかったのだと思います。

![PR #4 のタイムライン。Copilot が作業を始めた理由と、終わったことが出る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-34-pr4-timeline.png)

![Copilot の修正コミット。Helo を Hello に直しただけ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-35-pr4-fix-commit.png)

**View session** を開くと、Copilot の作業ログと報告が読めます。所要時間は **1分29秒、17.2 AI credits**（Copilot Fusion）でした。報告の要点は、こうです。

- 原因：PR が `src/greeting.js` の挨拶を `Hello` から `Helo` に変えて、`test/greeting.test.js`（`Hello, Qiita!` を期待）が落ちた
- 直し方：`Hello` に戻した。`npm test` はローカルで通った（1/1）
- まだ分からないこと：**新しい head の CI はまだ動いていないので、検証できていない**
- 必須のチェックは設定されていない。`test` は、依頼された「直す対象」だった

![PR #4 のセッション。1分29秒、17.2 AI credits。報告に「CI はまだ動いていない」とある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-36-pr4-session.png)

PR #2 のときは、直さなかった理由が書かれていました。今回は、**直したことと、まだ確かめられていないこと**が、分けて書かれています。「ローカルで通った」と「CI で通った」を区別していて、読む側としては助かる書き方でした。

このあと、PR #1 のときと同じように、**新しい push の CI は承認待ち**（`action_required`）になっていました。**Approve workflows to run** を押すと CI が動いて、緑（success）になりました。直したあとの CI を回すには、人の承認がいります。

### 試した③：人のレビュー指摘は、2分ほどで直された

PR #1（ダーク配色の変更）を使いました。

まず、**Address review feedback** と **Address Copilot code review feedback** を On にします。最初は、merge box に「Review feedback fixes are disabled」と出ていたので、▼ から有効にしました。**Unassign Copilot の本体を押さない**ように注意してください。

![▼のメニューで、Address review feedback を On にする](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-25-review-feedback-menu.png)

次に、Files changed で、`.card` の `border` の行にコメントを付けます。

> .card の border の色が、背景と近くて見づらい。コントラストを上げてほしい

PR の作者（自分）は、Approve も Request changes も付けられないので、**Comment** でレビューを送ります。

![指摘のコメント（Pending）を付ける。あとで Submit review → Comment で送る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-26-pending-review-comment.png)

送ると、merge box が「**Copilot is addressing review comments**」に変わりました。

![レビューを送ると、Copilot が対応を始める](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-27-addressing-review.png)

2分ほどで、Copilot が修正コミットを push しました。`fix: raise .card border contrast (#30363d -> #8b949e)`、`index.html` の1行だけの変更です。**自分のレビューにも、ちゃんと反応しました**。

![Copilot が push した修正コミット。.card の border の色だけを変えている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-28-review-fix-commit.png)

指摘どおりの、ちょうどいい大きさの修正でした。`.github/workflows/` は触っていません。コミットには Copilot との共作者の表示も付いています。

### Copilot の push のあとは、CI が承認待ちになる

修正が push されたあと、merge box を見ると、**「1 workflow awaiting approval」** と出て、CI はまだ動いていません。Checks のタブも 0 のままです。

![Copilot の push のあと、ワークフローは承認待ち。「Approve workflows to run」](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-29-approve-workflows.png)

**Approve workflows to run** を押すと、CI が動いて、12秒で緑になりました。

![承認すると CI が動いて、All checks have passed](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-30-checks-passed.png)

これは、リポジトリの Settings → Copilot → Cloud の **Require approval for workflow runs** が、既定で **On** だからです。画面には、Off にすると「Copilot が書いた未レビューのコードが、書き込み権限や Actions のシークレットに触れる可能性がある」という警告が出ています。

![Settings → Copilot → Cloud の「Require approval for workflow runs」（既定は On）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-24-require-approval-setting.png)

つまり、既定のままだと、**「Copilot が直す → 人が承認して CI を回す → 緑を確認する」** までが1セットです。承認が、そのまま「Copilot の差分を読む」タイミングになります。

### 自分の PR すべてで使う

毎回クリックしたくないなら、ユーザー設定です。

1. プロフィール画像 → **Settings**
2. サイドバーの **Copilot** → **Cloud**
3. **Enable Agent Merge automatically for pull requests I create** を On にする
4. 直す対象のスイッチを選ぶ

私の画面では、親のスイッチを On にした状態で、**Fix failed Actions workflows だけ On**、ほかの4つは Off でした。On にしたあとに開いた PR は、Watch and fix を押さなくても、自動で Copilot が割り当てられます（前に見た PR #4 がそうです）。**検証が終わったら Off に戻す**のを忘れないようにしたいところです。

![ユーザー設定の Copilot → Cloud で Agent Merge を自動有効にする](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-31-user-settings-cloud.png)

### リポジトリ・組織に広げる（PR ポリシー）

12/15 の目玉はこちらだと思います。**pull request policies** で、リポジトリ管理者は全 PR に、組織オーナーは複数リポジトリに、Agent Merge を自動で有効にできます。

- リポジトリ：Settings → Pull requests → **Policies** → **New pull request policy**
- 組織：同じ画面で、対象リポジトリを「全部」「選択」「名前のパターン（`*-service` など）」「プロパティ（`props.team:infra` など）」から選ぶ。ルールセットと同じ指定方法です
- ポリシー側で **Automatically enroll pull requests in Copilot Agent Merge** を選び、最初に有効にする動作（Fix failing checks、Resolve merge conflicts、Respond to reviewers、Respond to Copilot code reviews、Address code scanning alerts）を1つ以上選ぶ

作成フォームを開いたところまで、確認しました（**ポリシーは作っていません**）。Policy status は Active で、「Include drafts」（下書き PR も対象にするか）のチェックもあります。Initial actions は「(required)」と表示されていて、最初は「No values have been added」です。

![PR ポリシーの作成フォーム。Initial actions は必須](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-32-pr-policy-form.png)

ポリシーを作るだけなら、Copilot ライセンスは要りません。作る人の権限は、リポジトリなら admin、組織ならオーナーです。

### 前提と制限

Docs と changelog から、つまずきそうな条件をまとめます。

| 条件 | 内容 |
| ---- | ---- |
| プラン | 有料の Copilot プラン（組織・企業の場合は、そのポリシーが許可していること） |
| リポジトリ | **Enable automations** の Copilot ポリシーが on |
| 対象外の PR | fork からの PR、stacked PR |
| ポリシーの自動対象外 | bot が開いた PR、Copilot in the cloud を使えないユーザーの PR |
| 実行環境 | クラウドサンドボックスではなく、**GitHub Actions ベースの開発環境** |

実行環境が Actions ベースなので、`.github/workflows/copilot-setup-steps.yml`、リポジトリのカスタム指示、エージェントスキルが、そのまま効きます。Copilot の cloud agent 向けに整えてあれば、Agent Merge も同じ設定を使います。

### 課金は「PR を開いた人」

12/15 の Docs では、Agent Merge が使う AI credits は **PR の author に請求される**とあります。誰かが代わりに Watch and fix を押しても、ポリシーで自動有効になっても、請求先は変わりません。

使った量は、今回の画面で見えた範囲で、こうでした（どちらも1回の目安です）。

| 動かしたもの | 結果 | 表示されていた量 |
| ------------ | ---- | ---------------- |
| Actions の失敗（PR #2）のセッション | 変更なし、人の判断が必要と報告 | 15.8 AI credits、1分24秒 |
| Actions の失敗（PR #4）のセッション | タイプミスを1行直した | 17.2 AI credits、1分29秒 |
| エージェントに artifact を公開させる | review-notes を公開 | 14 credits、42秒 |

**直せなかった PR #2 も、直せた PR #4 とほぼ同じ量**でした。環境の準備（Setting up environment）だけで6〜13秒かかっていて、ログと差分の読み取りも含めると、1回の起動で 15〜17 credits は、頭に入れておきたい数字です。

レビュー指摘に対する修正のセッション（PR #1）の量は、画面を撮っていないので、記録できていません。

ここは、海外の解説記事と食い違っていたので、メモしておきます。10月29日公開の Pondero と、12月3日公開の Start Debugging は、どちらも「有効にした人」に請求される、と書いていました。当時の Docs はそうだったようで、**12/15 時点の Docs と changelog では PR を開いた人**です。海外の記事は、直せるものも2種類（Actions と競合）の時点の内容なので、12/15 より前に書かれた情報として読むのがよさそうです。

### auto-merge とは別物

Docs が明記しているのは、**Agent Merge を有効にしても auto-merge は有効にならない**ことです。Agent Merge は詰まりを直す側、auto-merge は条件がそろったらマージする側で、両方組み合わせることもできます。

## 海外の解説記事から：auto-merge と組み合わせるときの落とし穴

Agent Merge の海外記事（Start Debugging、Pondero）が、そろって指摘していた点があります。どちらも12/15 より前の記事ですが、運用の注意としては今も通じると思います。

**① Copilot の push では、CI が自動で動かないことがある**
先ほど見たとおり、既定では **Approve workflows to run** を人が押すまで、ワークフローは動きません。2026年3月13日の changelog で、リポジトリ管理者がこの承認を外せるようになりました。承認を外すと、Copilot が書いた未レビューのコードで、ワークフローがシークレットに触れる可能性があります。外す場合は、ワークフローの権限を絞るなどの対策が前提です。私のデモでは、既定の On のまま使っています。

**② 古い承認が残ると、再レビューなしでマージされうる**
auto-merge まで有効にしていて、ブランチ保護の **Dismiss stale pull request approvals when new commits are pushed** が off だと、Copilot の push のあとも、以前の承認が残ったままマージされる可能性があります。Docs は「Agent Merge は人のレビューの必要性をなくさない」と書いていますが、設定しだいで穴が空きます。これは、私は試していません。

**③ 「テストを通す」の達成のしかた**
Start Debugging は、「失敗しているテストを skip して green にする」のも、技術的には"直した"ことになる、という指摘をしていました。カスタム指示に「失敗しているテストを削除・skip・弱体化しない」「ワークフローを編集しない」と書いておく例が載っています。Agent Merge はリポジトリのカスタム指示（`.github/copilot-instructions.md`）を使うので、試すときに入れておくと安心だと思います。私の PR #2 のケースでは、テストを書き換えずに止まっていました。ただ、止まった理由の報告に、カスタム指示への言及はなかったので、指示が効いたのかどうかは分かりません。

![組織に広げる前の4つの確認（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/img-03-rollout-checks.png)

## 2つを組み合わせる：直したあとの証跡

Agent Merge は、レビュー指摘や CI の失敗を直すたびに、**PR に新しいコミットを push します**。一方、`gh pr-artifact` は、既定で「公開した時点の head コミット」に artifact を紐づけます。すると、こうなります。

1. エージェントが PR を出して、検証レポートを artifact に公開する（コミット A に紐づく）
2. レビューで指摘が入り、Agent Merge が修正を push する（コミット B）
3. Artifacts のレポートは、まだコミット A の時点のものになる

これは、デモの PR #1 でそのまま起きました。`review-notes` と `ui-walkthrough` は、`1601fbf` に紐づいていました。そのあと Agent Merge が `dec08eb` を push した時点で、**既定の `gh pr-artifact list` は空になり**、`--commit all` で見ると3件とも古いコミット（`1601fbf` と `d66a065`）のままでした。

```bash
gh pr-artifact list 1 -R OWNER/REPO               # 何も出ない（現在の head にひもづくものがない）
gh pr-artifact list 1 -R OWNER/REPO --commit all  # 3件。COMMIT は 1601fbf / d66a065
```

Artifacts タブでも、サイドバーの3件すべてに **Outdated** が付きました。開くと、ヘッダーに「**Generated on `1601fbf`（1 commit behind）**」と出ます。何コミット遅れているかまで分かるのは、便利です。

![Agent Merge の修正コミットのあと、サイドバーの3件に Outdated が付く。ui-walkthrough は「1 commit behind」。Version 3 では画像が壊れている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-pr-artifacts-agent-merge/images/demo-33-artifacts-after-agent-merge.png)

この画面では、before / after の画像が `Before the change` という文字のリンクになっています。先ほどの `edit --body-file` で、画像のパスが壊れた Version 3 です。**Outdated の印とは別の話**ですが、紐づけ直しの失敗の跡として、そのまま載せました。

つまり、**直したあとの PR では、証跡が自動では新しくなりません**。「検証済み」と書いてあっても、それは修正前のコミットのことです。

公式サンプルの `assessment.mjs` と `visual-diff.mjs` は、「生成中に PR の head が変わったら、公開を拒否する」作りでした。**証跡が古いまま残る**のを避ける、という設計だと受け取っています。

運用するなら、次のような形が自然かなと思います。

- artifact に「どのコミットを評価したか」を、本文にも書く
- 修正が入ったら、`edit --commit` で新しい head に紐づけ直す。**`--body-file` は付けない**（付けると本文が置き換わって、画像が壊れました）。内容が変わったなら、`--attach` つきで同じ名前の `publish` をし直す（既定で現在の head に紐づくと、README にあります。こちらは私は試していません）
- 履歴が必要なら、`list --commit all` で過去のものも見られる
- 再公開を Actions（`pull_request` の `synchronize`）や Automations に任せる

Agent Merge が修正を push したあとの、Artifacts タブは、先ほどの画像のとおりです。

## 使う前の注意点

- PR artifacts は **Public preview**。操作や画面の文言は変わる前提で
- 有効化は**アカウント単位**。チームで使うなら、メンバーそれぞれが Feature Preview をオンにする必要がある
- **HTML artifact は `<script>` が動かない**（私の環境でも確認）。`<script>` なしで成り立つ HTML にする
- **古いコミットに紐づいた artifact は、既定の `list` に出ない**。Artifacts タブでは **Outdated**（「1 commit behind」）と表示される。push のあとは、紐づけ直すか再公開する
- **`edit --body-file` は本文を丸ごと置き換える**。`--attach` で付けた画像のパスが、元のパスに戻って、表示されなくなった
- private リポジトリでの可視性・サイズ上限・監査ログは、Docs に記載を確認できていない。**機密情報は載せない**
- artifact の `delete` は取り消せない
- Agent Merge は AI credits を消費する。**課金は PR を開いた人**。直せなかったセッションでも消費する（今回は 15.8 credits）
- **「finished」は「直った」ではない**。変更なしで終わることもある
- PR のタイトルと本文は、Copilot が意図を読む根拠になる。「どうなってほしいか」を書いておく
- 既定では、Copilot の push のあと CI は**承認待ち**。承認を外すなら、権限を絞るなどの対策を先に
- Agent Merge は fork と stacked PR に使えない。bot の PR は自動有効化の対象外
- 「Agent Merge でマージ可能になった」は「人が内容を確認した」ではない

## まとめ

- **PR artifacts** は、PR に「証跡の置き場」（Artifacts タブ）を作る機能。Markdown（画像・動画つき）と HTML を、REST API・`gh pr-artifact`・MCP Server から公開できる。今回は `gh pr-artifact` と、`gh` のスキルを使ったエージェントで、公開を確認した
- **Agent Merge** は、12/15 から、レビュー指摘と code scanning alert まで直せるようになった。人のレビュー指摘は2分ほど、タイプミスのような直し方が一つの失敗は1分ほどで直された。一方で、直し方が決まらない Actions の失敗は、**直さずに「人の判断が必要」と報告**された
- 2つを組み合わせるとき、**直したあとの PR では、証跡が古いコミットに紐づいたまま**になる。`edit --commit` で紐づけ直すか、再公開して、「どのコミットの証跡か」を揃えるのが大事
- 広げる前に見たいのは、課金（直せなくても消費する）、CI の承認、古い承認の扱い、対象外の PR の4つ

私は、今回の更新を**「エージェントの仕事に、レビューしやすい形が付いた」**更新だと感じました。これまでは、エージェントが PR を出しても、確かめるのは人が一から手を動かしていました。証跡が PR に残って、止まった理由の半分を Copilot が直してくれるなら、人は「この変更でいいか」を考える時間に集中できそうです。

ただ、正直なところ、Agent Merge は思ったより慎重でした。意図があいまいな失敗は、直さずに止まります。それを「頼りない」と取るか、「勝手にテストを書き換えないので安心」と取るかは、人によると思います。

まずは、小さなリポジトリで、自分の PR 1本に `gh pr-artifact publish` で Markdown を載せるところから試してみるのがおすすめです。Agent Merge は、まず「Address review feedback」だけを On にして、自分のレビューコメントで動きを見るのが、分かりやすいと思います。

## 参考

- [Pull request artifacts are now in public preview（GitHub Changelog, 2026-12-15）](https://blog.github.com/changelog/2026-12-15-pull-request-artifacts-public-preview/)
- [Agent Merge in the cloud adds review fixes and easier rollout（GitHub Changelog, 2026-12-15）](https://blog.github.com/changelog/2026-12-15-agent-merge-in-the-cloud-adds-review-fixes-and-easier-rollout-at-scale/)
- [Copilot Automations: easier sharing and new tools（GitHub Changelog, 2026-12-15）](https://blog.github.com/changelog/2026-12-15-copilot-automations-easier-sharing-and-new-tools/)
- [Pull request artifacts（GitHub Docs）](https://docs.github.com/en/pull-requests/reference/pull-request-artifacts)
- [Adding artifacts to a pull request（GitHub Docs）](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/adding-artifacts-to-a-pull-request)
- [Getting pull requests ready to merge with Agent Merge（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/watch-and-fix-pull-requests)
- [Enabling Agent Merge automatically with pull request policies（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/configure-agent-merge)
- [github/gh-pr-artifact（GitHub CLI 拡張の README）](https://github.com/github/gh-pr-artifact)
- [github/pr-artifacts-getting-started（公式サンプルリポジトリ）](https://github.com/github/pr-artifacts-getting-started)
- [github-mcp-server：feature flags（v2.3.0）](https://github.com/github/github-mcp-server/blob/v2.3.0/docs/feature-flags.md)
- [Pull request artifacts are now in public preview（GitHub Community Discussion #214960）](https://github.com/orgs/community/discussions/214960)
- [Optionally skip approval for Copilot coding agent Actions workflows（GitHub Changelog, 2026-03-13）](https://blog.github.com/changelog/2026-03-13-optionally-skip-approval-for-copilot-coding-agent-actions-workflows/)
- [How to Let Copilot Fix Failing Checks and Merge Conflicts on a PR with Agent Merge（Start Debugging, 2026-12-03）](https://startdebugging.net/2026/12/how-to-let-copilot-fix-failing-checks-and-merge-conflicts-with-agent-merge/)
- [GitHub Copilot Agent Merge: What It Does and How to Turn It On（Pondero, 2026-10-29）](https://pondero.ai/coding/guides/github-copilot-agent-merge-guide/)
- [Issue artifacts が GA！Issue に調査メモとモックを残す（姉妹記事）](https://qiita.com/shahin0809/items/781347b543fa2fb70952)
