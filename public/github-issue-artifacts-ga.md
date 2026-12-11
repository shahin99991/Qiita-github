---
title: >-
  Issue artifacts が GA！Issue に調査メモとモックを残す：エージェント運用の新しい定番 【GA翌日に検証】AI が作った計画も
  HTML モックも、Issue に残せる！ Issue artifacts を Copilot app と gh CLI で試した
tags:
  - GitHub
  - GitHubCopilot
  - AIエージェント
  - GithubCLI
  - issue
private: false
updated_at: '2026-12-11T22:43:42+09:00'
id: 781347b543fa2fb70952
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ１１日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の11日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

2026年12月9日の [MS Tech Camp #26 GitHubを学ぼう](https://mspjp.connpass.com/event/412037/) で、Maki Nagase さんが「現場で活きるGitHub活用術」の中で、**Issue Artifacts** を紹介していました。私もこのイベントで登壇していて、そのセッションを聞いていました。

> Issue Artifactsで AIと決定したPlanを共有　個人に閉じてしまうAI Codingの中間成果物「Plan」の結果を共有することで、どんな意思決定でコードを生成したかを共有可能になる
>
> （出典: [現場で活きるGitHub活用術 & コミュニティの歩き方（Maki Nagase さん, ドクセル）](https://www.docswell.com/s/yuma/ZX28RR-2026-12-09-mstechcampjp) 10ページ）

エージェントに計画を作らせても、チャットを閉じたら見失う。コメントに貼っても、長くて埋もれる。それを Issue に残せるのは、すごく良さそうだな、と思っていました。

そう思っていたところ、**その翌日の2026年12月10日に、Issue artifacts が GA になりました。** これは試すしかない、ということで、公式ドキュメントを読んで、さっそく検証しました！

> Issue artifacts are now generally available, giving you a place to attach agent-generated outputs and other important context directly to an issue.
>
> （出典: [Issue artifacts are now generally available（GitHub Changelog）](https://github.blog/changelog/2026-12-10-issue-artifacts-ga/)）

Issue に、Markdown・実装計画（Plan）・HTML・リンクを「名前つきの成果物」として添付できる機能です。GitHub.com、GitHub Copilot app、`gh issue artifact` の3つで、実際に試しました。

![Copilot app で計画を作り、人が Issue 上で確認し、別のセッションが gh issue artifact download で計画を読んで実装する流れ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/img-01-plan-handoff-flow.png)

**対象**: GitHub.com の Free / Team / Enterprise Cloud。GHES は 3.25 で対応予定、データレジデンシーは2027年初頭の予定です。

:::note warn
`gh issue artifact` のマニュアルには、この機能が **preview で、予告なく変わる可能性がある**と書かれています。GA の changelog は12/10付ですが、Docs の「Using artifacts with issues」には、12/11時点でまだ「public preview」の表記が残っていました。オプションや画面の文言は、変わる前提で読んでください。
:::

## Issue artifacts は何を置ける？

docs では、次の4種類が挙げられています。

| 種類 | `type` の値 | 使いどころ |
| ---- | ----------- | ---------- |
| Markdown ドキュメント | `generic` | 調査メモ、設計メモ、原因分析など |
| Plan | `plan` | Markdown の実装計画 |
| リンク | `link` | Slack / Teams のスレッド、プロトタイプなど |
| HTML | `embedded_html` | 操作できるプロトタイプ、図、フローチャート |

`gh issue artifact create` のマニュアルには、「A plan currently behaves the same as a generic document」とあります。挙動は同じですが、**Issue の Artifacts 一覧では、Plan だけ別のアイコンで表示されました**。

preview（10/28）から GA で増えたのは、次の3つです。

- 全画面表示
- Copilot app での HTML artifact の作成・編集・表示
- Slack スレッドを artifact として添付（Teams は「近日対応」）

## GitHub.com で作る

Issue の **Artifacts** セクションの `+` を押すと、**Add link / Create artifact / Create HTML artifact** の3つが出ます。

![Issue の Artifacts セクションの + を押して出たメニュー](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-01-add-artifact-menu.png)

**Create artifact** で、名前と Markdown の本文を入れて保存すると、Issue の右側にサイドパネルで開きます。

![Markdown の artifact をサイドパネルで開いた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-02-markdown-artifact-panel.png)

パネル右上の **Expand artifact**（四角いアイコン）で、GA の新機能の全画面表示になります。リンクアイコンでは、共有用の URL をコピーできます。

![全画面表示にした Markdown の artifact](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-03-markdown-fullscreen.png)

### HTML artifact は、まず Source で開く

地味に大事だと思ったのが、HTML artifact の扱いです。**Create HTML artifact** で作ったものは、最初は **Source**（コード）表示で開きます。目のアイコン（Preview）にカーソルを合わせると、「Previewing runs this code, which may send its contents to external sites.」と警告が出ました。

![HTML artifact を Source で開いた画面。Preview のボタンに警告が出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-04-html-source-warning.png)

Preview を押すと、HTML が描画されます。docs によると、描画は制限つきのサンドボックスの中です。

![HTML artifact の Preview。ログイン画面のモックが表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-05-html-preview.png)

エージェントが作った HTML を開く側も、「中身を見てから実行する」習慣は必要そうです。なお、リンク（**Add link**）の artifact は、`example.com` のような外部サイトだと、カーソルを合わせたときに「Preview unavailable」と出ました。

### 編集履歴と削除

artifact は、編集するたびにバージョンが残ります。`…` メニューの **Edit history** から、バージョンごとの時刻と作成者が見られます。

![Edit history を開いた画面。2つのバージョンが並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-07-version-history.png)

削除すると、**履歴ごと消えて、元に戻せません**。確認ダイアログにも、そう書かれていました。

![Delete artifact の確認ダイアログ。「Deleting this artifact cannot be undone.」と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-08-delete-dialog.png)

## Copilot app に計画を作らせる

次は、エージェントに作らせる使い方です。GitHub Copilot app で、Issue 一覧から Issue を選んで **Actions > New session** を押すと、その Issue を前提にしたセッションが始まります。モードは **Plan**（Plan first, execute when ready）にして、こう頼みました。

```text
この Issue の実装計画を、plan という名前の artifact として作って。
変更するファイル、手順、確認方法を分けて書いて。
```

![Copilot app で Issue を選び、Plan モードで依頼を入力した画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-09-copilot-app-request.png)

返事には、「Issue #2 に、`plan` という名前の plan artifact（#1）を添付しました」と出て、末尾に「実装はまだ始めていません」とありました。

![Copilot app の返答。plan artifact を添付したと出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-10-copilot-app-result.png)

GitHub.com で Issue を開くと、Artifacts に `plan` が入っていて、中身が読めます。手動で添付する手間はありませんでした。

![Issue の Artifacts に plan が添付され、サイドパネルに計画が表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-11-plan-attached.png)

### HTML のモックも頼める

同じセッションで「ログイン画面のモックを、HTML の artifact として作って」と頼むと、`create_issue_artifact`（type: `embedded_html`）が呼ばれて、`mock` という名前で Issue に添付されました。これは、GA の新機能です。

![HTML のモックを依頼した画面。create_issue_artifact が呼ばれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-12-copilot-app-html-request.png)

![Issue に添付された mock。ログイン画面のモックが Preview で表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-13-html-mock-attached.png)

ちなみに、返答には「ブラウザでの動作確認はしていません」とありました。エージェントが作った HTML は、自分でも動かしてみたほうが安心です。

## gh issue artifact で、作る・取り出す・戻す

CLI は `gh issue artifact` です。docs には、**GitHub CLI 2.103.0 以降が必要**とあります。古い `gh` だと、こうなります。

```text
unknown command "artifact" for "gh issue"
```

![古い gh で gh issue artifact を実行したときのエラー](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-14-gh-old-version-error.png)

私の Windows の `gh` が古くて、最初にこのエラーが出ました。今回は、2.107.0 を入れた WSL で試しています。

サブコマンドは、`create` / `list` / `view` / `edit` / `download` / `delete` の6つです。まず、ファイルから作ってみます。

```bash
# 名前は # のあとに書く。--type plan で Plan にする
gh issue artifact create 3 'demo-assets/plan.md#implementation-plan' --type plan

# .html は HTML の artifact になる
gh issue artifact create 3 demo-assets/mock.html

# 名前に括弧が入ったファイル
gh issue artifact create 3 'demo-assets/notes (draft).md'
```

![gh issue artifact create を3回実行した出力](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-15-gh-create.png)

3つ目のファイル名の `notes (draft).md` は、`notes draft.md` と、**括弧が取り除かれた名前**になりました。`create` のマニュアルに、名前に括弧などは使えないとあるとおりです。

![gh で3つの artifact を作った Issue。Plan だけアイコンが違う](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-16-issue3-artifacts.png)

### 一覧と取り出し

```bash
gh issue artifact list 3
gh issue artifact list 3 --json number,name,type
gh issue artifact list 3 --type plan
gh issue artifact view 3 1 --json body --jq .body   # 本文だけ
gh issue artifact download 3 --dir .agent-context   # まとめて保存
```

![gh issue artifact list の出力。表、JSON、--type plan での絞り込み](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-17-gh-list.png)

`download` は、`<番号>-<名前>` のファイルで保存します。名前の空白は `-` になりました（`3-notes-draft.md`）。

![gh issue artifact download の出力。.agent-context に3つのファイルができた](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-18-gh-download.png)

:::note info
`.agent-context/` は、`.gitignore` に入れておくのがおすすめです。計画が、うっかりコミットされるのを防げます。
:::

### 編集して、過去のバージョンに戻す

Web 画面の履歴には、バージョンを戻す操作は見当たりませんでした（docs にも、Web では戻せないと書かれています）。戻すときは CLI の `--restore-version` を使います。

```bash
gh issue artifact edit 3 1 --body-file /tmp/plan-v2.md
gh issue artifact view 3 1 --json versions --jq '.versions | length'   # 2
gh issue artifact edit 3 1 --restore-version 1
gh issue artifact view 3 1 --json versions --jq '.versions | length'   # 3
```

![edit と --restore-version を実行した出力。バージョン数が 2 から 3 になった](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-19-gh-edit-restore.png)

戻したあとのバージョン数は、**3**でした。過去のバージョンを上書きするのではなく、戻した内容が新しいバージョンとして増えます。

![Web の履歴に Version 3 が増えている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-20-restore-history.png)

`--attach` で画像を付けることもできました。

```bash
gh issue artifact create 3 demo-assets/plan.md --attach './demo-assets/flow.png#flow-alt' --name attach-test
```

![画像つきで作った artifact。本文の下に画像が表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-21-attach-result.png)

## 別のエージェントに読ませる

計画を Issue に残す目的は、あとで別のセッションに引き継ぐことです。そこで、2つ試しました。

**① 新しい Copilot app のセッションに読ませる**

別セッションを開いて「この Issue に添付されている plan という artifact を読んで、手順を要約して」と頼みました。API で artifact を取得して、要約が返ってきました。同じ Issue の `mock`（埋め込み HTML）にも気づいていました。

![別の Copilot app セッションが plan artifact を読んで要約した画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-22-agent-reads-plan.png)

**② Issue を Copilot（コーディングエージェント）に割り当てる**

同じ Issue を Copilot に割り当てると、ドラフトの PR が作られました。ただ、PR の説明には artifact の話は出てきませんでした。計画にあった「入力欄とボタンを横並びにする CSS」も、PR には入っていません（`index.html` と `src/login.js` の2ファイルだけ）。**計画を読んだのかは、この結果からは判断できませんでした**。

![Copilot が作ったドラフトの PR。変更は index.html と src/login.js の2ファイル](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-23-copilot-agent-pr.png)

引き継ぎに使うなら、**計画を読んでほしいことを、プロンプトにも書いておく**のが安全だと思います。確実なのは、`gh issue artifact download` で保存して、そのファイルを渡す方法です。

ちなみに、OSS の [github/github-mcp-server](https://github.com/github/github-mcp-server) には `issue_artifact_read` / `issue_artifact_write` がありますが、`docs/feature-flags.md` によると、**`--features=issue_artifacts` を付けないと使えず、既定は off** です。自分で MCP サーバーを立てるときは、このフラグが要ります。

## どこに置く？ コメント・docs・Actions の artifact との違い

| 置き場所 | 向いているもの | 注意点 |
| -------- | -------------- | ------ |
| Issue コメント | 短い進捗、議論 | 長い計画は流れて埋もれる |
| リポジトリの `docs/` | 設計方針など、**コードと一緒に残したいもの** | PR とレビューが前提 |
| Actions の artifact | ビルド成果物、テスト結果 | ワークフロー実行に紐づく。取得は `gh run download` |
| **Issue artifacts** | **その Issue の間だけ必要な計画・調査・モック** | public リポジトリでは公開される |

私の整理では、**「リポジトリに残すほどではないけれど、コメントには長すぎる」**ものが、Issue artifacts の置き場所です。設計として残したくなったら、そのとき `docs/` に PR で移せばいいと思います。`gh issue artifact` と `gh run download` は、名前が似ていても**別の機能**です。

## 使う前の注意点

- **gh は 2.103.0 以降**。古いと `artifact` サブコマンドがない
- **public リポジトリの artifact は、誰でも読める**。REST API（`GET /repos/{owner}/{repo}/issues/{n}/artifacts`）を、`Authorization` なしの `curl` で呼ぶと、本文つきで 200 が返ってきました。認証情報や社内情報は入れない
- **HTML artifact は、Source を読んでから Preview**。他の人が付けたものは、特に注意する
- **削除は取り消せない**。履歴ごと消える。バージョンの復元は CLI だけ
- 名前に使えない文字がある（括弧は取り除かれた。日本語は使えた）

![認証なしの curl で、public リポジトリの Issue の artifact 一覧が、本文つきで返ってきた](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-artifacts-ga/images/demo-24-anonymous-get.png)

## まとめ

- **Issue artifacts は GA**。Markdown・Plan・HTML・リンクを、名前つきで Issue に添付できる
- Copilot app に頼むと、計画も HTML のモックも、自動で Issue に付く。CLI では、`create` / `list` / `download` / `edit --restore-version` が使える
- 「リポジトリに残すほどではないけれど、コメントには長すぎる」成果物の置き場所として、役割がはっきりしている
- 別の Copilot app セッションは、artifact を読めた。Copilot（コーディングエージェント）が計画を読んだかは、確かめられなかった

私は、今回のアップデートを、**「エージェントが作ったものに、居場所ができた」**更新だと感じました。これまでは、チャットを閉じたら消える成果物を、コピペで Issue に貼っていました。Issue の本文は短い依頼にして、長い計画やモックは artifact に置く、という分け方が合いそうです。

まずは、手元の小さな Issue で、「この Issue の実装計画を plan という artifact で作って」と頼んで、Artifacts セクションに添付されるところまで見てみるのがおすすめです。

## 参考

- [Issue artifacts are now generally available（GitHub Changelog, 2026-12-10）](https://github.blog/changelog/2026-12-10-issue-artifacts-ga/)
- [Issue artifacts are now in public preview（GitHub Changelog, 2026-10-28）](https://github.blog/changelog/2026-10-28-issue-artifacts-are-now-in-public-preview/)
- [Using artifacts with issues（GitHub Docs）](https://docs.github.com/issues/tracking-your-work-with-issues/using-issues/using-artifacts-with-issues)
- [REST API endpoints for issue artifacts（GitHub Docs）](https://docs.github.com/en/rest/issues/artifacts)
- [gh issue artifact（GitHub CLI manual）](https://cli.github.com/manual/gh_issue_artifact)
- [現場で活きるGitHub活用術 & コミュニティの歩き方（Maki Nagase さん, MS Tech Camp #26）](https://www.docswell.com/s/yuma/ZX28RR-2026-12-09-mstechcampjp)
- [GitHub Copilot app（GitHub Docs）](https://docs.github.com/copilot/concepts/agents/github-copilot-app)
- [github/github-mcp-server：feature flags](https://github.com/github/github-mcp-server/blob/main/docs/feature-flags.md)
- [Issue Artifacts \[GA feedback\]（GitHub Community）](https://github.com/orgs/community/discussions/214991)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを紹介させてください。参加無料です。

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot のモデル選びやコスパ、Metrics Viewer の進化、サポート業務での使い方など、10分 LT 2本と、25分のセッション2本をお届けします。初参加の方も、聞くだけの方も大歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 参加方法: connpass で申込後、参加者向け案内の Teams URL から参加
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

※ 内容やタイムテーブルは、変更になる場合があります。最新の情報は、connpass のページを確認してください。
