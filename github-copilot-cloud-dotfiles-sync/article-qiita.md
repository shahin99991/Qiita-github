---
title: Copilot のクラウドセッションに、自分の skills / custom agents を持ち込めるようになった！使い方と設定方法まとめ
tags:
  - GitHubCopilot
  - GitHub
  - dotfiles
  - AIエージェント
  - AgentSkills
private: false
updated_at: '2026-12-19T01:48:49+09:00'
id: f24231fe7a023a9d219e
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！１人アドカレ１８日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の18日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)


手元の `~/.copilot` に、自分用の skills や custom agents を置いている人は多いと思います（たとえば、PR の説明を書く skill や、読み取り専用で説明だけする agent）。ところが、スマホや github.com から始めたクラウドセッションには、これが届いていませんでした。リポジトリに置いた skills はそのリポジトリでしか使えず、「自分の道具」としては持ち歩けなかったんですよね。

12月17日、これを埋める更新が出ました。**dotfiles リポジトリの `.copilot` ディレクトリを、Copilot in the cloud が読み込む**ようになった、というものです。Codespaces の dotfiles と同じ設定を使うので、すでに dotfiles を持っている人は、ほぼ追加の準備なしで試せます。

この記事では、同期の仕組みと、サンプルを使った手順、使う前に引っかかりそうな点を整理しました。公式の changelog と Docs に加えて、Claude Code や Cursor で「クラウドに個人設定が届かない」と言われていた議論も読んでいます。出発点の changelog はこちらです。

- [Customize GitHub Copilot in the cloud with dotfiles（GitHub Changelog, 2026-12-17）](https://blog.github.com/changelog/2026-12-17-sync-your-copilot-customizations-to-the-cloud-with-dotfiles/)

:::note warn
changelog と Docs を読んだうえで、**2026年12月19日に、個人アカウントで、github.com のブラウザから実際に動かしました**。サンプルの `.copilot`（instructions・skill・custom agent）は、先に手元の Copilot CLI でも読み込みを確認しています（`COPILOT_HOME` を `.copilot` のコピーに向けて実行。こちらはクラウドではなく、ローカルでの確認です）。

試していないのは、**dotfiles を更新したあとの反映タイミング**（Docs の記載だけで書いています）と、**サンドボックスのホームに `README.md` までコピーされるか**（確認できなかったので、その旨を書きました）です。公開から日が浅く、画面や仕様は変わる可能性があります。dotfiles は公開リポジトリのことが多いので、**トークンや秘密情報は、記事にも画像にも載せていません**。
:::

## TL;DR

![記事全体の流れを示す解説イメージ（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/img-00-tldr-overview.png)

**何が出た？**
dotfiles リポジトリのルートに `.copilot` ディレクトリを置いて、Copilot in the cloud の設定で **Sync customizations to cloud sessions** にチェックを入れると（changelog では「Sync your customizations to the cloud」）、個人用の **skills・custom agents・instructions** が、クラウドセッションに届きます。どのクライアントから始めたセッションでも同じです。

**公式で分かったこと**

| 項目 | 内容 |
| ---- | ---- |
| 置き場所 | dotfiles リポジトリの**ルートに `.copilot`**（無いと何も入らない） |
| 中身 | `copilot-instructions.md`・`skills/<名前>/SKILL.md`・`agents/<名前>.agent.md`（ローカルの `~/.copilot` と同じ形式） |
| 反映のタイミング | サンドボックスを**作成・再開**したとき。動いているサンドボックスには反映されない |
| 反映の方法 | **リポジトリ全体**をホームにコピーする。`install.sh` などのスクリプトは**実行しない** |
| 使える場所 | **Cloud** のセッション。**Actions** のセッションには効かない |
| 見える場所 | Customize ページの **Installed** タブ。custom agents は、github.com でセッションを始めるときのエージェントピッカーにも出る（実際の画面では、instructions の欄は無かった） |
| 提供状況 | github.com と GitHub Enterprise Cloud。GHES は 3.25 で対応予定 |

**実際に試して分かったこと**

| 試したこと | 結果 |
| ---------- | ---- |
| サンプルの `.copilot` を、手元の Copilot CLI に読ませる（`COPILOT_HOME` を差し替え） | ✅ instructions の印（🧳）、skill（`repo-tour`）、custom agent（`readonly-explainer`）が、すべて効いた。※ローカルでの確認 |
| dotfiles リポジトリ（private）を作って push し、同期をオンにする | ✅ 設定画面の**一番下**のチェックボックスをオンにすると、リポジトリを選ぶ欄が出た。Codespaces の dotfiles 設定にも、**同じリポジトリが自動で入った** |
| Customize の Installed に、skill と agent が出る | ✅ **Skills** に `repo-tour`、**Custom Agents** に `readonly-explainer`（どちらも「Personal: Dotfiles」）。⚠️ instructions の欄は無かった |
| github.com のエージェントピッカーに、custom agent が出る | ✅ 「From your dotfiles」の表示つきで、`readonly-explainer` が出た |
| クラウドセッションで、instructions・skill・agent が効く | ✅ 返答に 🧳、`（skill: repo-tour）`、`（agent: readonly-explainer）` が出た。skill は「Activate repo-tour skill」として読み込まれた |
| サンドボックスの `~/.copilot` の中身 | ✅ `copilot-instructions.md`・`agents/`・`skills/` が入っていた。⚠️ `~` に `README.md` まであるかは、確認できなかった |
| Actions のセッションで、同じ依頼をする | ✅ 🧳 も印も付かず、エージェントが「repo-tour skill はこの環境では利用できません」と答えた |
| `.copilot/instructions/*.instructions.md`（モジュール型）は届くか | ✅ 届いた。返答の最後に印（`（instructions: canary）`）が付いた |
| dotfiles を更新したあと、いつ反映されるか | 試していません（Docs の記載だけ） |

**対象**: github.com と GitHub Enterprise Cloud のクラウドセッション（Cloud。Actions は対象外）。組織や Enterprise の Copilot を使っている場合は、**Copilot in the cloud** のポリシーが有効である必要があります（Docs の「Access」の説明より）。

## これまで、クラウドセッションに「自分の設定」は届かなかった

![これまでと 12/17 からの比較（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/img-01-before-after.png)

changelog の説明を、そのまま整理するとこうなります。

- これまで、`~/.copilot` に置いたカスタマイズは、**手元でしか使えなかった**
- リポジトリに置いた skills や agents は、**そのリポジトリのクラウドセッションでは使える**。ただし、自分個人のものではないし、別のプロジェクトにも持っていけない

クラウドセッションは、GitHub が用意した隔離された Linux 環境（クラウドサンドボックス）で動きます。手元のマシンのファイルには、そもそも触れません（Docs の「About cloud sandboxes」）。届けたいなら、GitHub のどこかに置いておく必要があります。その置き場所が、今回は dotfiles リポジトリになりました。

### 他のツールでも、同じところで困っていた

この機能そのものへの海外の議論は、公開から1日なので、探した範囲では見つかりませんでした（Hacker News と GitHub の issue、技術ブログを検索。Reddit は取得できませんでした）。代わりに、背景になっている「クラウドに個人設定が届かない」問題の議論を読みました。

- **Claude Code**：[anthropics/claude-code#36877](https://github.com/anthropics/claude-code/issues/36877)（2026年3月）は、claude.ai/code・iOS アプリ・`claude --remote` のサンドボックスから `~/.claude/` に触れず、リポジトリの `CLAUDE.md` しか読まれない、という要望です。コメントには「web やモバイルに切り替えた瞬間、まっさらになる」（意訳）とありました。似た内容の [#47885](https://github.com/anthropics/claude-code/issues/47885)（4月）と合わせて、どちらも動きがないとして自動でクローズ（not planned）されています。それでも #47885 には、7月に「CLI と同じにしてほしい」「絶対に必要」（意訳）というコメントが付いていました。**12月18日時点の Claude Code の最新の状況は、確認していません**
- **Cursor**：SpotDev のガイド（2026年10月）が、Cursor の Docs の説明として、「同期していないローカルの skills は Cloud Agents にコピーされない。`~/.cursor/skills/` の個人 skill は、自分の Cloud Agents に同期できる」と整理しています
- **手元の dotfiles で、自力で配る人たち**：Hacker News の Show HN（2026年7月、[Skillful](https://skillful.md/)）は、複数の AI ツールで同じ skills を使うために「dotfiles にして symlink で全部つないだ」と書いています（2 ポイント、コメントなしで、反応は小さめです）。GitHub には、`~/.claude/` へ symlink で配る [claude-dotfiles](https://github.com/guidodinello/claude-dotfiles) のようなリポジトリもあります

私は、ここから2つ読み取りました。1つ目は、**個人の skills を dotfiles で持ち歩く習慣が、もともとあった**こと。2つ目は、クラウドに運ぶ入口がツールごとにバラバラ（アカウントの設定、専用の同期、dotfiles）なことです。Copilot は、Codespaces で使っている dotfiles という既存の入口に乗せました。その副作用は、あとの「注意点」に書きます。

## 仕組み：サンドボックスを作るとき、リポジトリをコピーする

![サンドボックスの作成・再開のときに、リポジトリをコピーする（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/img-02-how-it-works.png)

Docs（Personalizing your cloud sessions）に書かれている動きを、順に並べます。

1. dotfiles リポジトリの**ルートに `.copilot` があるか**を見る。無ければ、そのリポジトリは何も入らない
2. サンドボックスを**作成または再開**するとき、**リポジトリ全体**をホームディレクトリにコピーする。`.copilot` の中身は `~/.copilot` として見える
3. `install.sh` や `bootstrap.sh` のような**スクリプトは実行しない**。必要なファイルは、リポジトリに直接入れておく
4. dotfiles を更新したら、**次に作成・再開するとき**から反映される。動いているサンドボックスには効かない

`.copilot` の中に置くものと、ローカルでの置き場所は、次のとおりです。

| 種類 | dotfiles の中の場所 | ローカルの場所（CLI の Docs） |
| ---- | ------------------- | ----------------------------- |
| 個人用の instructions | `.copilot/copilot-instructions.md` | `~/.copilot/copilot-instructions.md` |
| 個人用の skills | `.copilot/skills/<名前>/SKILL.md` | `~/.copilot/skills/<名前>/SKILL.md` |
| 個人用の custom agents | `.copilot/agents/<名前>.agent.md` | `~/.copilot/agents/<名前>.agent.md` |

ローカルの CLI は、`~/.agents/skills` や、`~/.copilot/instructions/*.instructions.md`（モジュール型の instructions）も読みます。ただ、クラウド側の Docs に書かれているのは、上の3つだけです。ほかの置き場所が届くかは、あとで確かめます（V8）。

### Codespaces の dotfiles との違い

同じ「dotfiles」でも、動きが違います。

| | Codespaces | Copilot in the cloud |
| -- | ---------- | -------------------- |
| いつ反映されるか | codespace を新しく作るとき | サンドボックスを作成・再開するとき |
| どう反映されるか | `install.sh` などがあれば実行する。無ければ、`.` で始まるファイルを `~` に symlink する | リポジトリ全体を、ホームにコピーする。スクリプトは実行しない |
| 設定の場所 | Codespaces の設定 | Copilot の Cloud 設定（**同じ設定を共有**） |

選んだ dotfiles リポジトリは、2つの設定画面で**共通**です。Copilot 側で変えると、Codespaces 側も変わります（Docs の注意書きより）。

## 試す：サンプルの .copilot を、クラウドに持っていく

サンプルは、このリポジトリの [dotfiles-sample](https://github.com/shahin99991/Qiita-github/tree/main/github-copilot-cloud-dotfiles-sync/dotfiles-sample) に置きました。**効いたかどうかが見分けられるように、印を付けてあります**。

```text
dotfiles-sample/
├── README.md
└── .copilot/
    ├── copilot-instructions.md
    ├── skills/
    │   └── repo-tour/
    │       └── SKILL.md
    └── agents/
        └── readonly-explainer.agent.md
```

`copilot-instructions.md` は、回答の頭に 🧳 を付けさせます。

```markdown:.copilot/copilot-instructions.md
# 個人用の指示（デモ用）

- 回答は日本語で書く
- 回答の1行目の先頭に、必ず 🧳 を付ける（dotfiles から指示が届いているかを見分けるための印。デモが終わったら消す）
- コマンドを提案するときは、実行する前に、何をするコマンドかを1行で説明する
```

skill は、リポジトリの構成を5行で説明させます。最後の行の印で、使われたかが分かります。

```markdown:.copilot/skills/repo-tour/SKILL.md
---
name: repo-tour
description: 初めて開いたリポジトリの構成を説明する。「このリポジトリの構成を教えて」「repo-tour」と頼まれたときに使う。
---

リポジトリの構成を、次の手順で説明する。

1. ルート直下のファイルとディレクトリを一覧する（`.git` と `node_modules` は除く）
2. README と、パッケージ定義ファイル（`package.json`、`pyproject.toml`、`go.mod` など）を読む
3. 次の形式で、5行以内で答える
   - 目的: 何のためのリポジトリか（1行）
   - 構成: 主要なディレクトリとその役割（2行）
   - 動かし方: 起動とテストのコマンド（1行）
   - 気になった点: 古い記述や、足りないものがあれば（1行）
4. 最後の行に「（skill: repo-tour）」と書く（skill が使われたかを見分ける印）
```

custom agent は、`tools` を `read` と `search` だけに絞った読み取り専用です。

```markdown:.copilot/agents/readonly-explainer.agent.md
---
name: readonly-explainer
description: コードを読んで説明だけをする、読み取り専用のエージェント。ファイルは編集せず、コマンドも実行しない。
tools: ["read", "search"]
---

あなたは、コードの説明に専念する読み取り専用のエージェントです。

- ファイルを変更しない。コマンドも実行しない
- 説明するときは、ファイル名と、おおよその行の位置を添える
- 分からないことは推測せず、「ここまでは確認できていない」と書く
- 回答の最後に「（agent: readonly-explainer）」と書く（このエージェントが使われたかを見分ける印）
```

### 先に、ローカルの Copilot CLI で読み込みを確認した

クラウドに上げる前に、ファイルの書き方が合っているかを、手元の CLI で確かめました。`COPILOT_HOME` を `.copilot` のコピーに向けると、CLI はそこを `~/.copilot` として読みます。

```bash
# CLI は COPILOT_HOME に設定やログを書き込むので、サンプルを一時ディレクトリにコピーして向ける
TMP="$(mktemp -d)" && cp -r dotfiles-sample/.copilot "$TMP/home"
COPILOT_HOME="$TMP/home" \
  copilot -p "repo-tour skill を使って、このリポジトリの構成を説明して。ファイルは変更しないで。"
```

この向け先は、必ず**コピー**にします。`dotfiles-sample/.copilot` に直接向けると、CLI が設定・ログ・セッションのデータをそこに書き込みます。そのまま dotfiles に push すると、秘密情報を含むファイルまで公開してしまいます（私も、最初に直接向けてしまい、dry-run の出力で気づいて push を止めました）。

返答の1行目に 🧳 が付いて、最後に「（skill: repo-tour）」が出ました。`--agent readonly-explainer` を付けた実行でも、最後に「（agent: readonly-explainer）」が出ています。instructions・skill・agent の3つとも、書き方は合っていたことになります。なお、`COPILOT_HOME` を差し替えるとふだんのログイン情報を使えない場合があるので、私は `COPILOT_GITHUB_TOKEN` を渡して実行しました。**ただし、これはローカルの CLI での確認で、クラウドでの確認ではありません**。クラウドで同じように効くかは、次から試します。

### ① dotfiles リポジトリを用意する

方法は2つあります。

**A. 公式のプロンプトに任せる**

Docs には、ローカルの Copilot セッションに貼るためのプロンプトが載っています。Copilot app・Copilot CLI・VS Code などの、手元のセッションで実行します。

```text
Set up dotfiles for my cloud sessions using:
https://docs.github.com/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/personalize-cloud-sessions#enabling-dotfiles-for-your-cloud-sessions

Use my existing dotfiles repo or create a private one. Copy my agents, skills,
and copilot-instructions.md from ~/.copilot; exclude settings, logs, session
data, and anything that might contain secrets. Show me the files, then commit
and push only after I approve.
```

「設定・ログ・セッションデータ・秘密情報になりそうなものは除く」「ファイルを見せて、承認してから commit・push する」と指示されているのが安心です。

**B. 手で作る**

サンプルを使うなら、private のリポジトリを作って push するだけです。

```bash
mkdir ~/dotfiles-demo && cd ~/dotfiles-demo
cp -r /path/to/dotfiles-sample/. .
git init -b main
git add .
git commit -m "feat: add personal .copilot for cloud sessions"
gh repo create dotfiles-demo --private --source . --push
```

私は、この手順をスクリプトにして実行しました（[create-dotfiles-repo.sh](https://github.com/shahin99991/Qiita-github/blob/main/github-copilot-cloud-dotfiles-sync/scripts/create-dotfiles-repo.sh)）。作る前に commit する内容を表示するので、想定外のファイルが混ざっていないかを目で確かめられます。

![スクリプトで dotfiles-demo を作って push した出力。commit するのは .copilot の3ファイルと README.md だけ](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-01-dotfiles-repo-created.png)

**結果**：private のリポジトリ `dotfiles-demo` を作って、push できました。入っているのは、`.copilot` の3ファイル（instructions・skill・agent）と `README.md` の4つだけです。

### ② 同期をオンにする

[Copilot in the cloud の設定](https://github.com/settings/copilot/coding_agent)の、**ページの一番下**にある **Sync your Copilot customizations** で、**Sync customizations to cloud sessions** のチェックをオンにします。changelog の手順では「dotfiles リポジトリを選んで、**Sync your customizations to the cloud** をオン」と書かれていて、実際の画面の表記とは少し違いました。チェックボックスの説明は「ローカルの `.copilot` フォルダーの skills・custom agents・custom instructions を、Copilot のクラウドセッションと Codespaces で使う」です。

上のほうにある **Repository access**（既定は All repositories）は、Copilot cloud agent を使えるリポジトリの範囲を決める**別の設定**です。dotfiles リポジトリの選択とは関係がないので、ここを dotfiles のリポジトリに絞ってしまうと、ほかのリポジトリでクラウドセッションが始められなくなります。

Docs では、この設定を「Copilot > Cloud の設定、または Codespaces の設定」と説明していて、どちらから変えても同じ設定です。

チェックを入れると、すぐ下に **Dotfiles repository**（「Select a repository you own to use as your dotfiles repository」）という欄が出て、**Select a repository** のボタンが現れました。元の状態は、チェックがオフでした。

![Sync customizations to cloud sessions にチェックを入れると、Dotfiles repository の Select a repository ボタンが出る](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-02-cloud-settings-checkbox.png)

ボタンを押すと、自分のリポジトリの一覧が出ます。そこから `dotfiles-demo` を選んで Select を押すと、選んだリポジトリ名が表示されて、**View synced skills in Customize** というリンクが現れました。

![dotfiles-demo を選んだ状態。下に View synced skills in Customize のリンクが出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-03-cloud-settings-dotfiles-selected.png)

[Codespaces の設定](https://github.com/settings/codespaces)も開いてみると、**Automatically install dotfiles** にチェックが入って、同じ `dotfiles-demo` が選ばれていました。ここは、同期をオンにする前はチェックが外れていた場所です。説明文には「Codespaces と Copilot cloud agent が作る環境に、dotfiles を自動でインストールする」とあります。

![Codespaces の設定。Automatically install dotfiles にチェックが入って、dotfiles-demo が選ばれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-04-codespaces-dotfiles-shared.png)

**結果**：Docs の「2つの設定は共有」は、そのとおりでした。ただし、Copilot 側のチェックひとつで、**Codespaces の dotfiles の自動インストールまでオンになります**。この影響は、あとの「注意点」に書きました。

### ③ Customize ページで確認する

[Customize ページ](https://github.com/copilot/customize?tab=installed)の **Installed** タブに、同期した skills と custom agents が並びます（changelog）。

![Customize ページの Installed タブ。Skills に repo-tour、Custom Agents に readonly-explainer が並び、どちらも Personal: Dotfiles と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-05-customize-installed.png)

**結果**：**Skills** に `repo-tour`、**Custom Agents** に `readonly-explainer` が出て、どちらにも「Personal: Dotfiles」と書かれていました。出どころが分かる表示です。一方、**instructions の欄は、このページにありませんでした**。`copilot-instructions.md` は、あとで見るとおり、セッションでは効いていますが、Customize ページでは確認できません。

### ④ クラウドセッションで使う

リポジトリのページの **Agents** タブから、新しいクラウドセッションを始めます。入力欄の下に、Environment（Cloud・Actions など）を選ぶ場所があります。**Environment は Cloud**（Actions ではなく）にします。custom agents は、モデル名の隣のアイコンから開くエージェントピッカーに出ます（changelog）。

![リポジトリの Agents タブ。エージェントピッカーに readonly-explainer が出て、From your dotfiles と書かれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-06-agent-picker.png)

**結果（ピッカー）**：「Custom agents」の下に `readonly-explainer`、その下に「From your dotfiles（自分の dotfiles のリポジトリ名）」と出ました。ここでも、出どころが分かります。

そのうえで、検証用リポジトリ（ダミーの Task Board）で、skill を呼んでみます。ピッカーでは何も選びません。

```text
repo-tour skill を使って、このリポジトリの構成を説明して。
```

![クラウドセッションの返答。Activate repo-tour skill のあと、1行目に 🧳 が付いて、最後に（skill: repo-tour）と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-07-skill-result.png)

返答の前に「Activate repo-tour skill」という手順が出て、skill が読み込まれました。返答は、目的・構成・動かし方・気になった点の5行で、**1行目の先頭に 🧳**、**最後に「（skill: repo-tour）」**が付いています。個人用の instructions と skill の、両方が効いています。

次は、`readonly-explainer` をピッカーで選んで、コードの説明を頼みます。

```text
api/ ディレクトリの役割を説明して。ファイルは変更しないで。
```

![readonly-explainer を選んだセッション。Ran 1 skill のあと、説明の最後に（skill: repo-tour）（agent: readonly-explainer）と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-08-agent-result.png)

**結果（agent）**：返答の最後に「（agent: readonly-explainer）」が付いて、🧳 も出ました。面白かったのは、この依頼では skill の名前を出していないのに、「Ran 1 skill」として **`repo-tour` が自動で読み込まれた**ことです。エージェントの思考ログにも、「読み込んだ skill が5行の形式を示しているので、それに従う」という趣旨の記述がありました。skill の description が、依頼の内容に合ったのだと思います。説明だけが返ってきて、ファイルを変更した様子はありません。

### ⑤ サンドボックスの `~/.copilot` を見る

「サンドボックスのホームに、dotfiles の中身が入っている」を確かめます。読み取り専用の `readonly-explainer` に、次のように頼みました（コマンドは実行できないので、ファイルの検索ツールで一覧を作って答えてくれます）。

```text
ls -la ~ ls -R ~/.copilot
```

![readonly-explainer の返答。~/.copilot の下に copilot-instructions.md、agents/readonly-explainer.agent.md、skills/repo-tour/SKILL.md があり、config.json、logs、session-state、セッション DB も並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-09-sandbox-home.png)

**結果**：`~/.copilot/` には、`copilot-instructions.md`、`agents/readonly-explainer.agent.md`、`skills/repo-tour/SKILL.md` がありました。dotfiles の中身が、ここに届いています。そのすぐ隣に、`config.json`・`settings.json`・`logs/`・`session-state/`・セッションの DB も並んでいました。サンドボックスの Copilot が、同じ `~/.copilot` に自分の設定とセッションのデータを置いているようです。**dotfiles のファイルは、そこに重ねて置かれる**形です。

`~` の直下には、`.cache/`・`.copilot/`・`.copilotd/`・`.config/`・`.dotnet/`・`.local/`・`.npm/`・`.oh-my-zsh/`・`.pki/` と、シェルの設定ファイルがありました。**`README.md` が `~` にあったかは、この答えからは確認できませんでした**。Docs には「リポジトリ全体をコピーする」と書かれていますが、私は確かめられていません。気になる人は、agent を選ばずにセッションを始めて、ターミナルで `ls -la ~` を実行してみてください。

### ⑥ Actions のセッションでは効かない

Docs は、dotfiles の個人設定は「cloud sandboxes でだけ動き、GitHub Actions のセッションには適用されない」と書いています。Actions で動くのは、Issue を Copilot に assign したときや、PR で `@copilot` にメンションしたときです（Docs の「What changed with Copilot in the cloud」）。

新しいセッションを始める画面で、Environment を開くと、**Cloud（NEW）・Actions・Remote** の3つが並んでいました。ここで **Actions** を選んで、さっきと同じ依頼を出します。

![New session の画面。Environment のメニューに Cloud（NEW）、Actions、Remote があり、Actions にチェックが付いている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-10-environment-picker.png)

```text
repo-tour skill を使って、このリポジトリの構成を説明して。
```

![Actions のセッションの返答。repo-tour skill はこの環境では利用できませんでした、と書かれていて、🧳 も印も付いていない](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-11-actions-no-effect.png)

**結果**：Actions のセッションだと分かる表示（「Setting up environment」のあと、リポジトリの clone と、`runtime-tools`・`github-mcp-server`・`playwright` の MCP サーバーの起動）が出ました。返答には **🧳 も印も付かず**、エージェントが「repo-tour skill はこの環境では利用できませんでした。利用可能な skill の一覧になく、リポジトリ内にも見つかりません」と答えています。代わりに、コードを直接読んで、構成を説明してくれました。最後には「repo-tour skill を実際に使いたい場合は、dotfiles 側の `.copilot` が同期されたセッションで試してください」とも書かれていました。所要時間は1分9秒で、**14 AI credits** でした。

### ⑦ モジュール型の instructions は届くか

ローカルの CLI は、`~/.copilot/instructions/*.instructions.md` を読みます。クラウドの Docs に書かれているのは `copilot-instructions.md` だけなので、`.copilot/instructions/` に置いたファイルが届くかを試しました。dotfiles に、次のファイルを足して push します。

```markdown:.copilot/instructions/canary.instructions.md
---
applyTo: "**"
---

回答の最後の行に「（instructions: canary）」と書く。
```

新しい Cloud のセッションで、「このリポジトリの README の1行目を教えて」と頼みます。

![新しいセッションの返答。1行目に 🧳 が付いて、最後に（instructions: canary）と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/demo-12-modular-instructions.png)

**結果**：返答の最後に「（instructions: canary）」が付きました。**`.copilot/instructions/` のモジュール型の instructions も、クラウドに届きます**。Docs には書かれていない挙動なので、変わる可能性はありますが、`applyTo: "**"` のファイルでは動きました。`applyTo` でファイルを絞ったときの動きは、試していません。

## 使う前の注意点

![push する前に確認したい 4 つのこと（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/img-03-before-push-checks.png)

- **`~/.copilot` を丸ごと push しない**。Docs は、コピーするのは skills・instructions・custom agents の定義だけにして、設定やセッションデータは要らない、と書いています。私の `~/.copilot` にも、設定ファイル、MCP の設定、セッションの DB、ログが並んでいます。トークンが入っていてもおかしくないので、必要なものだけ選んでコピーするのが前提です
- **リポジトリ全体がコピーされる**。`.copilot` 以外のファイルも、サンドボックスのホームに入ります。Docs は、dotfiles リポジトリを public でも private でも作れると書いています。迷うなら、まず private で試します
- **効くのは Cloud だけ**。Issue を Copilot に assign したときと、PR での `@copilot` メンションは Actions で動くので、個人の skills は使われません。「クラウドで始めたのに、いつもの skill が出ない」ときは、まず Environment を見ます
- **クラウドで動くかを考える**。Docs は、symlink や、手元のファイル・ツールへの依存が、クラウドでも動くかを考えておくよう書いています。ローカルのモデルを指定した custom agent（CLI の Docs の `model: LOCAL-PROVIDER/...` の例）も、同じ理由で、クラウドでは使えない可能性が高いと思います。dotfiles を symlink で管理している人は、`.copilot` の中身が実ファイルになっているかを確認します
- **skill の `allowed-tools` に `shell` を入れない**。skills の Docs は、`shell` や `bash` を事前承認すると、確認なしでコマンドが走るので、信頼できる skill だけにするよう警告しています。席を離れても進むクラウドセッションでは、なおさら避けたいというのが私の判断です
- **instructions の優先順位**。個人 → リポジトリ → 組織の順に優先されて、どれも Copilot に渡されます。指示がぶつかると応答の質が落ちるので、個人の指示は短くしておくのが無難です
- **Codespaces の dotfiles も、一緒にオンになる**。Copilot 側でチェックを入れると、Codespaces の設定の **Automatically install dotfiles** にもチェックが入って、同じリポジトリが選ばれました。今後の codespace には、その dotfiles が自動でインストールされます。Codespaces は `install.sh` などがあれば**実行する**ので、dotfiles に置いたスクリプトが、codespace の中で走ります（Docs には、dotfiles のスクリプトが任意のコードを実行しうる、という警告があります）。Copilot のクラウドでは、スクリプトは実行されません
- **料金とポリシー**。クラウドサンドボックスの利用は従量課金で、Compute・Memory・Storage の3つのメーターで測られます（2026年11月23日から）。dotfiles の同期そのものの追加料金は、Docs に見当たりませんでした。会社や組織の Copilot なら、Copilot in the cloud のポリシーが有効かどうかを、管理者に確認します

## まとめ

- **dotfiles の `.copilot` が、クラウドセッションに届きました**。個人用の instructions・skills・custom agents を、ルートの `.copilot` に置いて、設定の一番下のチェックボックスをオンにするだけです。Customize の Installed には「Personal: Dotfiles」として出て、セッションでは 🧳（instructions）、`（skill: repo-tour）`、`（agent: readonly-explainer）` が、そろって出ました
- 仕組みは、サンドボックスを**作成・再開するときに、リポジトリ全体をホームにコピーする**ものです（Docs）。Actions のセッションには効かず、実際に、同じ依頼で 🧳 も印も付きませんでした。モジュール型の `.copilot/instructions/*.instructions.md` は、Docs に書かれていませんが、届きました
- 試せていないのは、dotfiles を更新したあとの反映タイミングと、`~` に `README.md` までコピーされるかです。ここは Docs の記載のままです
- 気をつけたいのは、秘密情報を入れないこと、リポジトリ全体がコピーされること、**Codespaces の dotfiles の自動インストールまで一緒にオンになること**、symlink やローカルのモデルがクラウドで動かないことです

私は、今回の更新を**「自分の道具箱が、場所を選ばず付いてくる」**更新だと読みました。これまで、クラウドでも使いたい skill は、使うリポジトリごとに `.github/skills` へコミットするしかありませんでした。今は、private の dotfiles に1回置けば、どのリポジトリのクラウドセッションにも付いてきます。skill を仕事用のリポジトリに混ぜずに済むのは、地味にうれしいです。

一方で、dotfiles は「リポジトリ全体がコピーされる」「Codespaces と設定を共有する」という性格を持っています。便利さと引き換えに、**何を `.copilot` に入れるかを決める責任が、自分に増える**と思います。まずは、private のリポジトリに、無害な skill を1つだけ入れて、Customize に出るところまで確かめるのが、安全で分かりやすいと思います。

## 参考

- [Customize GitHub Copilot in the cloud with dotfiles（GitHub Changelog, 2026-12-17）](https://blog.github.com/changelog/2026-12-17-sync-your-copilot-customizations-to-the-cloud-with-dotfiles/)
- [Personalizing your cloud sessions（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/personalize-cloud-sessions)
- [About cloud sandboxes for GitHub Copilot（GitHub Docs）](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/about-cloud-sandboxes)
- [What changed with Copilot in the cloud（GitHub Docs）](https://docs.github.com/en/copilot/get-started/whats-changing-with-copilot-in-the-cloud)
- [Personalizing GitHub Codespaces for your account：Dotfiles（GitHub Docs）](https://docs.github.com/en/codespaces/setting-your-user-preferences/personalizing-github-codespaces-for-your-account#dotfiles)
- [Adding agent skills for GitHub Copilot CLI（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)
- [Creating and using custom agents for GitHub Copilot CLI（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli)
- [Custom agents configuration（GitHub Docs）](https://docs.github.com/en/copilot/reference/custom-agents-configuration)
- [Adding custom instructions for GitHub Copilot CLI（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions)
- [Apply user-level CLAUDE.md and rules to cloud sessions (web / mobile)（anthropics/claude-code#36877）](https://github.com/anthropics/claude-code/issues/36877)
- [Support user-level CLAUDE.md / custom instructions for claude.ai/code web sessions（anthropics/claude-code#47885）](https://github.com/anthropics/claude-code/issues/47885)
- [Cursor rules, skills, subagents and hooks: a team setup guide（SpotDev, 2026-10-13）](https://www.spotdev.co.uk/blog/cursor-rules-skills-subagents-hooks)（2026-11-30 の追記に、Cursor が Grok Build に改名したとあります）
- [Show HN: Skillful, stop maintaining the same AI workflow in five places（Hacker News, 2026-07-16）](https://news.ycombinator.com/item?id=48932688)
- [guidodinello/claude-dotfiles（GitHub）](https://github.com/guidodinello/claude-dotfiles)

**関連する自分の記事**

- [PR artifacts と Agent Merge：エージェントが作った PR を、証跡つきでレビューする](https://qiita.com/shahin0809/items/9e0bf9daed8d313f064d)
- [GitHub Copilot app の MCP Apps を試す：図・PR フォーム・自作チャートを会話の中で触った](https://qiita.com/shahin0809/items/6262192e6b4788ef0fd4)

