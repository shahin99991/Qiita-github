---
title: >-
  Issue status と Project の Status、同期する？ しない？ Sync with issue status の使い分けと
  Repository boards 運用
tags:
  - GitHub
  - GitHubProjects
  - issue
  - GitHubCopilot
  - GitHubActions
private: false
updated_at: '2026-12-20T03:28:53+09:00'
id: 4327ce02f7a1b675d1af
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ１９日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の19日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

12月10日、Issue statuses と Repository boards の public preview に、改善が入りました。11/23 に始まった機能のアップデートです。

> You can now choose whether to sync issue statuses with a project's **Status** field. Syncing is off by default for both new and existing projects.
>
> （出典: [Issue statuses and repository boards preview improvements（GitHub Changelog, 2026-12-10）](https://github.blog/changelog/2026-12-10-issue-statuses-and-repository-boards-public-preview-improvements-public-preview/)）

Issue の status と、Project の **Status** フィールドを同期するかどうか。これを、自分で選べるようになりました。既定は OFF です。

正直、最初は「スイッチが1個増えただけかな？」と思っていました。でも Community のスレッドを読んだら、この変更が入った理由がよく分かりました。11/23 のプレビューでは同期が最初から効いていて、Project で運用していたチームがけっこう困っていたんですよね。

この記事では、次の3つに絞って書きます。

- 12/10 の4つの改善と、前提になる Issue の status の動き
- 同期を ON にするか、OFF のままにするかの考え方
- Repository boards の使いどころと、status を自動化に使うときの注意

:::note warn
Issue statuses と Repository boards は、どちらも **public preview** です。docs にも「subject to change」とあるので、画面や挙動は変わる前提で読んでください。この記事は、2026年12月20日時点の changelog・Docs・Community の内容をもとにしています。**Project の同期と、Repository board の作成・列の非表示は、同じ日に、検証用のリポジトリと Project で実際に動かして確認しました**（スクリーンショットも、そのときのものです）。一方、**Hidden columns からの再表示と、固定ビューのリストは、実機で確認できていません**。changelog と docs の説明をもとに書いていて、その部分の図はイメージ図です。
:::

## 12/10 で変わった4つのこと

changelog に書かれていた変更は、次の4つです。

| 変更 | 内容 |
| ---- | ---- |
| **同期の opt-in** | Project の **Workflows** メニュー > "Statuses" の **Sync with issue status** で切り替える。新規・既存どちらも既定は OFF |
| **Status 列の非表示** | Repository board の Status 列を、`...` メニューから隠せる。隠した列は、右側の **Hidden columns** から再表示できる |
| **固定ビューの統合リスト** | 固定した保存ビューが1つのリストにまとまり、`…` メニューから編集・固定解除・複製・並べ替え・削除ができる。非公開のビューには鍵アイコンが付く |
| **クローズ系 status の区分** | status メニューで、Issue をクローズする status が専用のセクションにまとまる |

いちばん大きいのは1つ目です。ただ、同期を ON にしても**その場では何も動きません**。docs には、「次の Issue status の変更・アイテムの移動・ビルトインワークフローの更新から、同期が始まる」とあります。切り替えた直後に「あれ、動かない？」となりやすいので、覚えておくと安心です。

4つ目の「クローズ系 status の区分」は、status メニューの中で、Done / Not planned / Duplicate が別のセクションにまとまる、という変更です。実際の画面では、Backlog / Todo / In progress / In review の下に **Close issue as** という見出しが出て、その中に Done / Not planned / Duplicate が並びました。

![Issue #2 の status メニューを開いた画面。上に Draft / Backlog / Todo / In progress / In review、その下の「Close issue as」の見出しの中に Done / Not planned / Duplicate が並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-05-status-menu-close-section.png)

Duplicate だけ右に矢印が付いているのは、重複元の Issue を選ぶ必要があるからだと思います。

## 前提：Issue の status は、GitHub が前に進める

選べる status は、docs の表では7つです。**Backlog / Todo / In progress / In review** の4つは Open のまま、**Done / Not planned / Duplicate** の3つは Issue をクローズします。status を選ぶと Issue が開閉するので、クローズ済みの Issue に Backlog などを選ぶと、再オープンされます。さっきの「クローズ系の区分」は、このうっかりクローズを減らすための変更なんだと思います。

ちなみに、実際の status メニューには、docs の表にない **Draft** が、いちばん上にありました。REST API の `planning-statuses` も、`Draft`（category は `backlog`）を返します。API で Issue を Draft にしてみたら、Issue は Open のまま、status だけが Draft になりました。何のための status なのかは、docs には書かれていません。

もうひとつ大事なのが、**GitHub が status を自動で動かす**ことです。

![Issue を作成すると Backlog、人を assign すると Todo、エージェントの assign や draft PR のリンクで In progress、Ready の PR のリンクで In review になる流れ。右側に、クローズする status の3つ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/img-03-auto-status-flow.png)

docs によると、自動で動くのは**前に進む方向だけ**で、クローズや再オープンはしません。唯一の例外が、最後の Ready な PR が draft に戻る・マージされずにクローズされる・リンク解除されたときの、In review から In progress への戻りです。

Copilot などのエージェントを assign すると In progress になるのは、地味に便利そうだと思いました。Copilot に Issue を任せる運用なら、「いま、エージェントが作業中の Issue」が status で見えます。

ちなみに、新しい Issue と再オープンした Issue は Backlog から始まります。status は変更できますが、**一度選ぶと「なし」には戻せません**（docs）。変えられるのは **triage 以上の権限**がある人で、Issues の write 権限を持つ GitHub Apps や、`issues: write` の `GITHUB_TOKEN` を使うワークフローも変えられます。アーカイブやロックされたリポジトリでは、誰も変えられません。

## なぜ同期が「既定 OFF」になったのか

11/23 の changelog には、Project に Issue の status と一致する値があれば、どちらを変えても相手が更新される、と書かれていました。これが、すでに Project で運用していたチームの流れを崩しました。Community の [#212151（Granular issue statuses）](https://github.com/orgs/community/discussions/212151) に、こんな報告が出ています。

| 報告された困りごと | 何が起きたか |
| ------------------ | ------------ |
| 「Tested」で閉じる運用が、「Done」に上書きされる | クローズ時に Status を「Tested」にするワークフローを組んでいたのに、Issue の status が Done になり、Project も Done に動いた |
| 複数の Project で、同じ Issue が連動する | ある Project で Status を変えると、同じ Issue を入れている別の Project の Status も変わった |
| Project では「Testing」なのに、Issue は「Todo」と表示される | Project 側の Status と、Issue 側の status が食い違って見える |

その後、11/25 には Workflows から同期を切れる設定が入り（Community のコメントによる）、12/10 に、そもそも既定を OFF にした、という流れのようです。

:::note info
💡 changelog には、opt-in にした理由は書かれていません。上の流れは、Community の議論と changelog を並べて読んだ私の整理です。
:::

## 同期を ON にすると、何が起きるか

![Sync with issue status が OFF（既定）のときは、Issue と Project が別々に動く。ON のときは、名前が同じ option（Todo と Todo、Done と Done）だけが双方向に連動し、Ready や Testing は対象外（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/img-01-sync-on-off.png)

### 設定の場所

1. Project を開き、右上の `...` メニューから **Workflows** を開く
2. 左のサイドバーの "Statuses" にある **Sync with issue status** を選ぶ
3. 右側のトグルを ON にする

Project の **Status** フィールドの設定画面（options リストの上の **Sync with issue status**）からも、同じ設定を開けます。設定できるのは、Project への write 権限がある人です。

![Project の Workflows で Sync with issue status を開いた画面。トグルは Off。画面にも「Built-in workflows still run as configured」と書いてある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-01-sync-toggle-off.png)

### OFF のとき（既定）

Issue の status を変えても、Project の Status は動きません。Project のカードを動かしても、Issue の status は変わりません。検証用の Project でも、Issue を In progress にしてカードは Todo の列のまま、カードを In Progress の列に動かしても Issue は Backlog のままでした。

ただし、**ビルトインワークフローは、OFF でも設定どおり動きます**。docs によると、**Item closed** は Issue のクローズ時に設定した Status を入れ、**Auto-close issue** は Status の変更で Issue を閉じます。検証用に作った Project は、Auto-close issue が最初から有効でした。**同期が OFF でも、カードを Done の列に動かすと、Issue がクローズされます**。

![同期が OFF のまま、カードを Done の列に動かした Issue #4。タイムラインに「closed this as completed by moving to Done in Statuses Demo」と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-02-sync-off-auto-close.png)

タイムラインにも、「by moving to Done in （Project 名）」と出ます。「OFF にしたから、Project の操作で Issue は閉じない」とは限らないので、気をつけてください。（この画面の上のほうにある「closed」と「reopened」は、撮影の前に試したときのものです）

### ON のときの動き

docs の「Syncing statuses with projects」を、3つに整理しました。

| 向き | 動き |
| ---- | ---- |
| **Issue → Project** | Issue の status が変わると、Project の Status で**同じ名前の option** にアイテムが移る。一致する option がなければ、何もしない |
| **Project → Issue** | アイテムを、Issue の status と同じ名前の option に動かすと、Issue の status が変わる。**Issue のクローズ・再オープンも起こりうる** |
| **ビルトインワークフロー** | Status を設定するワークフロー（Item added to project / Item reopened / Item closed / Pull request linked to issue）は、設定した option ではなく、**Issue の status に合う option** を入れる。一致する option がない場合と、PR のときは、設定どおり |

同期を ON にして、検証用の Issue で試した結果です。

| 操作 | 結果 |
| ---- | ---- |
| Issue を In progress にする | カードが **In Progress** の列に移った（`In Progress` と `In progress` は、大文字・小文字を無視して一致する） |
| Issue を In review にする | カードは動かない（Project に In review という option がない） |
| カードを Done の列に動かす（Issue は Open） | Issue が**クローズ**され、status は Done になった |
| そのカードを、Done から In Progress の列に動かす | Issue が**再オープン**され、status は In progress になった |

![同期 ON のあと、Issue #3 を Done にした画面。左のボードでカードが Done の列にあり、右の Issue も Done](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-03-sync-on-card-moves.png)

この画面は、Issue #3 を Done にしたところです。ただ、Done は、docs によると、同期が OFF でも Item closed ワークフローがカードを動かします。同期の効果をはっきり見たいときは、上の表の In progress や、Done から In Progress への戻し（再オープン）が分かりやすいです。

### 名前が合わない option は、同期されない

同期の条件は、**option の名前が Issue の status と一致すること**だけです。大文字・小文字、余分なスペース、絵文字は無視して比較されるので、新しい Project の `In Progress` は、Issue の `In progress` と一致します。

逆に、`Ready` や `Testing` のような独自の option は、同期の対象外です。`Todo` の option を `Ready` に名前変更した Project で、Issue の status を Todo にしても、カードは動きませんでした。`Todo` という名前の option がないからです。

![Todo の option を Ready に名前変更した Project。右の Issue #1 は Todo だが、左のボードでは、カードが In Progress の列に残っている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-04-sync-name-mismatch.png)

ほかにも、docs に書かれている落とし穴が3つあります。

- Project の **Duplicate** という名前の option は、Issue の status を変えません。重複元の Issue を指定する必要があるからです
- Project → Issue の向きで、自分に Issue の status を変える権限がないと、アイテムは元の option に戻されます
- 同期の対象は、**Issue のリポジトリと同じ Organization（または個人アカウント）が持つ Project** だけです

## 結局、ON にする？ OFF のままにする？

![同期は ON か OFF か、2つの質問で決めるフローチャート。Project を使っていなければ Repository board だけ。独自の Status や複数 Project への登録があれば OFF のまま。それ以外は ON（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/img-02-sync-decision.png)

私は、次のように判断します。

| 状況 | 判断 | 理由 |
| ---- | ---- | ---- |
| Project の Status が Backlog / Todo / In progress / In review / Done に近い | **ON** | Issue と Project の二重管理がなくなる。エージェントの assign や PR のリンクで、カードも自動で動く |
| Ready / Testing / Released など、独自の option が多い | **OFF のまま** | Issue の status では表せない段階がある。Project を正としたほうが安全 |
| 同じ Issue を複数の Project に入れている | **OFF のまま** | 名前一致で連動するので、Project ごとに Status を分けたい運用と合わない |

ON にするなら、**先に Project の Status の option 名を、Issue の status に合わせておく**のが安全です。名前が合っていない option に対して、同期は何もしないからです。いきなり既存の Project で試さず、まず新しい検証用の Project で ON にするのがおすすめです。

## Repository boards：Project なしでかんばんを作る

Repository boards は、リポジトリの**保存ビューにボードレイアウトを足したもの**です。Project を作らなくても、Issue の status をかんばんで動かせます。実際に、検証用のリポジトリで作ってみました。

1. リポジトリの **Issues** タブを開く（検索欄は `is:issue state:open` のままでよい）
2. 右上の **View options ⚙️** メニューを開いて、**Layout** を **Board** にする
3. **Save changes to new view** を押して、Title と Visibility を決めて **Save** する

changelog には「Group by を status にする」とありますが、私の画面の項目名は **Column by** で、Board にした時点で **Status** になっていました。

![View options を開いた画面。Layout を Board にすると、Column by が Status になっている。下に「Save changes to new view」のボタンがある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-06-repo-board-view-options.png)

保存すると、**TEST** という名前のビューができました。Visibility の既定は **Private** で、タイトルの横に鍵アイコンが付きます。列は、Backlog / Todo / In progress / In review / Done の順に並び、左端には、折りたたまれた **Draft** の列（0件）がありました。changelog によると、カードを別の列にドラッグすると、status が変わります。

![保存した TEST ビュー。タイトルの横に鍵アイコン。列は Backlog / Todo / In progress / In review の順に並び、左端に折りたたまれた Draft の列がある](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-07-repo-board-saved-view.png)

### 12/10 の改善：Status 列を隠せる

列の `...` メニューを開くと、**Hide column** が出ます。このメニューには、この項目だけでした。

![Todo 列の … メニューを開いた画面。「Hide column」だけが出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-08-repo-board-hide-column-menu.png)

押すと、Todo の列が消えて、Backlog / In progress / In review / Done だけが並びました。スプリント用のボードには In progress と In review と Done だけ置いて、Backlog と Todo は別のビューで見る、という使い方ができそうです。

![Todo 列を隠した画面。Backlog / In progress / In review / Done の列だけが並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-09-repo-board-column-hidden.png)

隠した列は、changelog によると、ボードの右側の **Hidden columns** から再表示できます。私の画面では、右端までスクロールしていなくて、再表示のところは確認できていません。

### 12/10 の改善：固定ビューのリスト

保存ビューを固定すると、リポジトリのサイドバーに並びます。12/10 から、固定したビューが1つのリストにまとまり、`…` メニューから編集・固定解除・複製・並べ替え・削除ができます。非公開のビューには鍵アイコンが付きます（上の TEST ビューのように）。

固定ビューのリストと、Hidden columns からの再表示は、実機で確認できていません。changelog の説明をもとにした、イメージ図を置いておきます。

![Repository board の12/10の改善。左は、Status 列を隠して、右側の Hidden columns から再表示できる様子。右は、固定した保存ビューが1つのリストにまとまり、… メニューから編集・固定解除・複製・並べ替え・削除ができる様子（GPT Image 2.5 で作成したイメージ図）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/img-04-repo-board-changes.png)

### Repository board と Project の使い分け

11/23 の changelog には、より高度なプランニング機能が必要になったら GitHub Project を使う、と書かれています。1リポジトリで回るチームや個人開発なら、Repository board で足りそうです。複数のリポジトリをまたぐ、独自の Status や Workflows が要る、という場合は、これまでどおり Project がいいと思います。

## status の変更を、自動化の入り口にする

status は、人が見るだけのものではありません。11/23 の changelog には、status の変更が **Copilot automations のトリガー**として使えるとあります。「Issue が Todo になったら、エージェントを動かす」のような運用が組めそうです。

Actions では、`issues` イベントに `status_changed` というアクティビティタイプが増えています。docs のサンプルをもとに、小さくしたものです。

```yaml:.github/workflows/status-changed.yml
name: Issue status changed

on:
  issues:
    types: [status_changed]

jobs:
  notify:
    runs-on: ubuntu-latest
    steps:
      - run: |
          echo "Issue #$NUMBER: $FROM -> $TO"
        env:
          NUMBER: ${{ github.event.issue.number }}
          FROM: ${{ github.event.changes.status.from.name || 'none' }}
          TO: ${{ github.event.status.name }}
```

特定の status だけを狙うときは、`name` ではなく **`id` か `category`** で判定するのが docs の推奨です。`name` は変わる可能性があるからです。

ちなみに、`run:` を `run: echo "Issue #$NUMBER ..."` のように1行で書くと、` #` 以降が YAML のコメントとして扱われて、コマンドが途中で切れます。私も最初は1行で書いて、これで失敗しました。サンプルは `run: |` にしてあります。

実際に動かすと、Actions の `notify` ジョブの `Run echo ...` のステップに、status の変更が出ます。次は、Issue #1 を Todo から In progress に変えたときのログです。

![Actions の実行ログ。notify ジョブの Run echo のステップに「Issue #1: Todo -> In progress」と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-issue-statuses-repository-boards/images/demo-10-actions-status-changed-log.png)

別の検証用の Issue で、順に status を変えたときの出力は、次のとおりです。

```text
Issue #11: none -> Backlog
Issue #11: Backlog -> In progress
Issue #11: In progress -> In review
Issue #11: Done -> In progress
```

Issue を作ったときも、`none -> Backlog` で動きます（`FROM` は、前の status がないので `none` にしてあります）。最後の `Done -> In progress` は、Project のカードを Done から In Progress の列に動かして、同期で Issue が再オープンされたときのものです。

:::note warn
⚠️ `types` を書かずに `on: issues:` だけにしている既存のワークフローも、`status_changed` で動きます。Issue の作成・クローズ・再オープン・assign のときは、`status_changed` が**追加で**送られるので、同じワークフローが2回動くことがあります。実際に、`types` なしのワークフローを置いて Issue を1件作ったら、`action=opened` と `action=status_changed` の2回動きました。既存のワークフローがあるなら、`types` を明示しておくのが安全です。
:::

## この先：12/18 に GitHub が出した予定

Community の #212151 に、12/18 付けで GitHub のメンバーが、今後の予定を書いていました。

- **Status change history**: status の変更履歴を、Issue のタイムラインに出す
- **自動変更のコントロール**: 自動で動く status を制御できる設定。来年の初めごろを見込んでいる
- **Customizable statuses**: status の opt-out は予定していない。代わりに、status をカスタマイズできるようにする。Open / Closed で足りるリポジトリは、「Open」だけを残せるようになる予定

プレビューの段階なので、今の status と自動変更は、まだ変わっていきそうです。

## まとめ

- 12/10 の改善で、Issue の status と Project の Status の**同期が opt-in（既定 OFF）**になった。Repository board の Status 列の非表示、固定ビューの統合リスト、クローズ系 status の区分も入った
- 同期は**名前が同じ option だけ**で動く。ON にするなら、先に Project の option 名を Issue の status に合わせる。独自の Status や複数の Project がある運用は、OFF のままが安全
- Project を使っていないなら、**Repository board だけ**で Backlog から Done まで回せる
- status の変更は、`status_changed` の workflow や Copilot automations のトリガーになる。`types` は明示しておく

私は、今回のアップデートを**「プレビューで出た痛みを、GitHub が拾った」更新**だと読みました。同期が原因で運用が崩れた報告が多かったので、既定 OFF は納得です。一方で、12/18 の予定を見ると、status のカスタマイズも自動変更の制御も、これからです。

まずは、新しい検証用の Project で **Sync with issue status を ON** にして、Issue に Copilot を assign したときにカードが動くところまで、見てみるのがおすすめです。

## 参考

- [Issue statuses and repository boards preview improvements（GitHub Changelog, 2026-12-10）](https://github.blog/changelog/2026-12-10-issue-statuses-and-repository-boards-public-preview-improvements-public-preview/)
- [Issue statuses and repository boards are in public preview（GitHub Changelog, 2026-11-23）](https://github.blog/changelog/2026-11-23-issue-statuses-and-repository-boards-are-in-public-preview/)
- [About issue statuses（GitHub Docs）](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)
- [Using the built-in automations（GitHub Docs）](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-built-in-automations)
- [Issue status webhooks and workflows（GitHub Docs）](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/issue-status-webhooks-and-workflows)
- [Granular issue statuses（GitHub Community #212151）](https://github.com/orgs/community/discussions/212151)
- [Public preview: Issue statuses brought to life on repository boards（GitHub Community #212171）](https://github.com/orgs/community/discussions/212171)

**関連する自分の記事**

- [Issue artifacts が GA！Issue に調査メモとモックを残す（この Advent Calendar の11日目）](https://qiita.com/shahin0809/items/781347b543fa2fb70952)
- [Copilot のクラウドセッションに、自分の skills / custom agents を持ち込めるようになった！（この Advent Calendar の18日目）](https://qiita.com/shahin0809/items/f24231fe7a023a9d219e)

