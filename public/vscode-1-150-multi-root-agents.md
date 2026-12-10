---
title: VS Code 1.150 マルチルート Agents：複数リポジトリを1セッションで扱う。ワークスペース・worktree・指示ファイルの注意点
tags:
  - VSCode
  - GitHubCopilot
  - AIエージェント
  - Git
  - worktree
private: false
updated_at: '2026-12-10T21:05:32+09:00'
id: ca12683828ddf30ae4db
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ１０日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の10日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

「API のレスポンスに項目を1つ足したい」という変更が、バックエンドとフロントエンドの2リポジトリにまたがること、ありますよね。エージェントに任せたくても、片方ずつセッションを分けると、片方の変更をもう片方へコピペで伝えることになります。

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
:::

2026年12月9日にリリースされた **VS Code 1.150** のリリースノートでは、その悩みへの答えが先頭に出てきます。

> This week, working across folders and repositories no longer requires separate sessions.
>
> （出典: [Visual Studio Code 1.150](https://code.visualstudio.com/updates/v1_150)）

Agents ウィンドウの1つのセッションで、複数のローカルフォルダーと Git リポジトリを扱えるようになりました。この記事では、次の4つを整理します。

- フォルダーを足す方法と、名前付きワークスペースを作る方法
- リポジトリごとの Changes と、worktree の分け方（3種類）
- `AGENTS.md` などの指示ファイルが**既定フォルダーからしか読まれない**という落とし穴
- Claude Code・Cursor・Codex は、同じ悩みにどう答えているか

公式のリリースノートとドキュメント、microsoft/vscode の Issue（テスト計画を含む）、海外の記事を読んだうえで、手元（Windows）のデモ環境でも試しました

:::note warn
マルチルートのワークスペース機能は **Experimental** です（`sessions.workspaces.enabled`）。設定名や画面の文言は、今後変わる可能性があります。

この記事は、**画面のスクリーンショットがある部分は手元で試した内容**、公式ドキュメントや Issue だけが根拠の部分は**その旨を書いています**。具体的には、Changes のコミットがフックを飛ばすか、**Open in Editor**、指示ファイルの読み込み範囲は、手元では確認できていません。
:::

## TL;DR

![複数リポジトリを1つのエージェントセッションで扱えるようになった VS Code 1.150 の変更点を、これまでとの比較で示した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/img-00-tldr-overview.png)

**何が変わった？**
VS Code 1.150 で、Agents ウィンドウの1つのセッションに、**複数のローカルフォルダー（別々の Git リポジトリを含む）を入れられる**ようになりました。フォルダーを足すだけなら設定は要りません。名前付きの `.code-workspace` を作って使い回すところが、Experimental です。

**押さえておきたいポイント**

| 項目 | 内容 |
| ---- | ---- |
| フォルダーを足す | ✅ **Add Context > Folder**。設定不要。実行中のローカルチャットにも追加できる（既定フォルダーは外せない） |
| 名前付きワークスペース | ✅ **New > New Workspace**。名前・アイコン・色・既定フォルダーを持つ `.code-workspace`。`sessions.workspaces.enabled` が必要（Stable は既定オフ、Insiders は既定オン） |
| Changes | ✅ **Repository** ピッカーで All Repositories / リポジトリ単位に切り替え。コミットも破棄もリポジトリ単位 |
| worktree | ✅ **New Worktree**（既定フォルダーだけ先に作る）と **New Worktree for All Folders**（Git リポジトリ全部に先に作る） |
| 指示ファイル | ⚠️ `AGENTS.md` と `.github/copilot-instructions.md` は**既定フォルダーからだけ**読み込まれる |
| 対象外 | ⚠️ リモートホスト、Dev Container、Cloud セッションには**適用されない**。Cloud セッションは既定フォルダーだけ使う |
| 既知の不具合 | ⚠️ Skip で編集まで飛ぶ（#352434）など、修正が 1.151.0 のマイルストーンに入っているバグがある。**Skip の件は、手元でも再現しました** |

**対象**: ローカル（This Computer）のセッション。デスクトップ版 VS Code の Agents ウィンドウ。

## 1.149 まで、何が困っていたのか

この機能の元になった Issue が、[#311148](https://github.com/microsoft/vscode/issues/311148) です。`.code-workspace` に複数のリポジトリをまとめている人が、Agents アプリで困っていた点が、表になっています。

| 回避策 | 困りごと |
| ------ | -------- |
| リポジトリごとに別の Agents ウィンドウを開く | セッションを一覧で見られない |
| 親フォルダーを1つ開く | Git の diff・worktree・Changes パネルが効かない |
| エディタ（VS Code 本体）に戻る | Agents ウィンドウの並列セッション運用を捨てることになる |

1.150 は、この3つ目の「エディタに戻る」を減らしにきた更新、と読むと分かりやすいです。

## 全体像：入り方は3つ

![マルチルート Agents の入り方を3つのカードで示した図。フォルダーを足す、ワークスペースを作る、エディタと行き来する](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/img-01-three-entry-points.png)

どれも、結果は「1つのセッションに複数フォルダーが入る」状態です。違いは、**どこから入るか**です。

## ① フォルダーを足す（設定不要）

いちばん手軽なのが、**Add Context（+）> Folder** です。

1. Agents ウィンドウで **New Session** を押す
2. 環境は **This Computer**。ワークスペースピッカーで、メインにするフォルダーを選ぶ
3. 入力欄の **Add Context（+）> Folder** で、もう1つのフォルダーを追加する
4. プロンプトを送る

公式ドキュメントでは、次のように書かれています。

- 設定を有効にしなくても使える
- **実行中のローカルチャットにも**、あとからフォルダーを足せる
- 最初のフォルダー（既定フォルダー）は外せない。足したフォルダーは、いつでも外せる

![新しいセッションの入力欄で、Add Context から Folder を選んで backend フォルダーを追加している画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-01-add-context-folder.png)

![既定フォルダーの frontend に、追加した backend と docs のフォルダーが、入力欄にピルとして並んでいる画面（赤枠）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-02-folder-pills.png)

ちなみに、フォルダーを足せるのは**ローカルセッションだけ**です。リモートホスト、Dev Container、Cloud セッション、エディタ窓には効きません。

## ② 名前付きワークスペースを作って使い回す（Experimental）

毎回同じ組み合わせでフォルダーを足すのは、地味に面倒です。そこで、`.code-workspace` を作って保存しておけます。

先に、設定を有効にします。

```json:settings.json
{
  "sessions.workspaces.enabled": true
}
```

公式ドキュメントによると、この設定は **VS Code Insiders では既定オン、Stable では既定オフ**です。設定画面で検索すると、説明文に「Working in several folders in a session does not need workspaces.（セッションで複数フォルダーを扱うだけなら、ワークスペースは要らない）」とあり、①のフォルダー追加だけなら、オフのままで足ります。

![設定画面で sessions.workspaces.enabled を検索した画面。Experimental のバッジと、チェックボックスが赤枠で示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/setting-01-sessions-workspaces.png)

次に、サイドバーの **New > New Workspace**（コマンドパレットなら **Chat: New Workspace**）を開いて、次を決めます。

- ワークスペースの名前、アイコン、色
- フォルダー（最初のフォルダーが **Default** になる）

![New Workspace ダイアログで、名前を Todo App にして、frontend を既定フォルダー（DEFAULT）、backend を追加している画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-03-new-workspace-dialog.png)

**既定フォルダー**は、見た目以上に大事です。公式ドキュメントでは、次の3つを決めると書かれています。

- エージェントの作業ディレクトリ
- ベースブランチの対象
- カスタム指示の読み込み元

あとから **Edit Workspace** の **Set as Default** で変えられます。

保存した `.code-workspace` は、この PC のすべてのウィンドウとプロファイルで共有されます。サイドバーのグルーピングを **Filter Sessions > Grouping > Workspace** にすると、セッションがワークスペース単位でまとまります。まだセッションがないワークスペースも、一覧に出ます。

![セッション一覧を Workspace でグルーピングして、Todo App ワークスペースの下にセッションが2つ並んでいる画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-04-sessions-grouped-by-workspace.png)

:::note info
**Remove Workspace** は、既存のセッションを残して（フォルダー別の扱いで一覧に残る）、`.code-workspace` ファイルもディスクに残します。ファイルごと消したいときは、**Delete Workspace and File** を選びます。
:::

## ③ リポジトリごとに変更を見る・worktree で分ける

複数のリポジトリを同時に触らせるなら、「どのリポジトリが、どう変わったか」を、リポジトリ単位で見たいですよね。

### Changes は Repository ピッカーで切り替える

複数リポジトリのセッションでは、**Changes** に **Repository** ピッカーが出ます。

- **All Repositories**: 全部まとめて見る
- リポジトリ名: そのリポジトリだけに絞る

コミットも破棄も、**選んだリポジトリだけ**に効きます。Issue [#352261](https://github.com/microsoft/vscode/issues/352261)（テスト計画）には、`backend` を選んで Commit したら `backend` だけコミットされ、`frontend` を選んで破棄したら `frontend` だけ戻る、という確認項目が書かれています。

![Changes パネルで Repository ピッカーを開き、All Repositories と frontend と backend が並んでいる画面。Git ではない docs は選択肢に出ない](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-05-changes-repository-picker.png)

:::note warn
公式ドキュメントによると、Changes の **Commit** は `git commit --no-verify` を使うので、`pre-commit` と `commit-msg` のフックは**実行されません**。Create PR からのコミットも同じです。複数リポジトリを一気にコミットする前に、各リポジトリでテストや lint を手元で通しておくのが安全です。

（手元では、ターミナルの `git commit` がフックで止まることまでは見ましたが、Changes の Commit でフックが飛ぶかは、まだ確認できていません。）
:::

### 分け方は3種類

Git リポジトリのセッションでは、入力欄の上の分離ドロップダウンで、エージェントがどこを編集するかを選べます。複数フォルダーだと、選択肢が増えます。

![Branch、New Worktree、New Worktree for All Folders の3つの分け方を、frontend と backend と docs のフォルダーで比較した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/img-02-isolation-modes.png)

| 選択肢 | 動き |
| ------ | ---- |
| **Branch** | 選んだフォルダーを、そのまま編集する |
| **New Worktree** | **既定フォルダーだけ**先に worktree を作る。ほかの Git リポジトリを編集する直前に、**Move to a New Worktree?** と聞かれる |
| **New Worktree for All Folders** | セッション内の**すべての Git リポジトリ**に、先に worktree を作る。Git ではないフォルダーは、そのまま編集する |

**New Worktree for All Folders** は、`sessions.workspaces.enabled` が必要で、単独のリポジトリを選んでいるときは出ません。ベースブランチを選べるのは、**既定フォルダーだけ**です。

![frontend、backend、docs を入れたワークスペースの分離ドロップダウン。Branch、New Worktree、New Worktree for All Folders が並び、New Worktree for All Folders が赤枠で示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-06-isolation-all-folders.png)

![New Worktree のセッションで、backend を編集する直前に Move to a New Worktree? の確認が出ている画面。Skip が赤枠で示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-07-move-to-new-worktree.png)

確認ダイアログには、「Move ... to a new worktree for this chat? Your checkout and other chats are left unchanged. Uncommitted edits are not copied, except configured worktree include-files. Skip to keep working where you are.」と書かれています。**コミットしていない編集は、worktree にコピーされません**。この点は、あとで困らないように覚えておきたいところです。

実際に worktree ができたかは、親フォルダーを見ると分かります。手元では、`frontend.worktrees` と `backend.worktrees` というフォルダーが並びました。

![親フォルダーの一覧に、backend.worktrees と frontend.worktrees が増えているターミナル画面。docs と product.code-workspace はそのまま](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-08-worktree-folders.png)

ちなみに、Git ではない `docs` には `git worktree` が使えません（`fatal: not a git repository`）。**New Worktree for All Folders** でも、`docs` は worktree にならず、元のフォルダーがそのまま編集されます。

### Skip を押したら、backend の編集が飛んだ（手元でも再現）

「Move to a New Worktree?」で **Skip** を押すと、どうなるでしょう。Issue [#352434](https://github.com/microsoft/vscode/issues/352434) は、「Skip すると、その backend の編集まで飛ばされる」という報告です。手元（1.150）で、`backend` の Todo に `priority` を足す依頼を送って試しました。

- backend は**変更されませんでした**。エージェントは「backend は未変更なので、そちらのテストは実行していません」と報告
- frontend の変更だけが適用され、`npm test` は3件成功
- backend の変更は、**差分案としてチャットに文章で出ただけ**で、「未適用」と書かれていた

![Skip を押したあとの画面。frontend は適用済みで、backend は差分案・未適用と表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/demo-09-skip-result.png)

Skip は、「元のフォルダーで、そのまま作業を続ける」という意味のはずです。でも、エージェントは「バックエンドは共有チェックアウトなので、編集前に隔離が必要です」と判断して、編集せずに差分案だけを出しました。**Skip を押すと、編集が起きないままセッションが進む**ので、見逃しやすいです。複数リポジトリの変更を頼んだときは、終わったあとに、Changes の Repository ピッカーで、両方のリポジトリに差分があるかを確認するのがおすすめです。

## ④ エディタと Agents ウィンドウを行き来する

ローカルの複数ルートのワークスペースは、**Open in Agents** と **Open in Editor** で、エディタ窓と Agents ウィンドウの間を移せます。Issue [#352264](https://github.com/microsoft/vscode/issues/352264)（テスト計画）には、次の動きが書かれています。

- `product.code-workspace` を開いたエディタ窓で **Chat: Open in Agents** を実行すると、Agents ウィンドウで「product」が選ばれ、プロンプトから両方のフォルダーが見える
- 保存していない複数ルートのウィンドウだと、最初のフォルダーに、2つ目のフォルダーが「ピル」で付く
- Agents ウィンドウで **Open in Editor** を押すと、開いている `.code-workspace` のウィンドウにフォーカスが移る。セッションに3つ目のフォルダーを足してから押すと、**3つとも開いた新しいウィンドウ**になる
- Restricted Mode のワークスペースは、フォルダーをまとめて1回の確認で信頼できる、という狙い（ただし #352427 のとおり、1.150 では確認が出ない不具合がある）

細かいところですが、セッションに足したフォルダーは、`.code-workspace` ファイルの中身とは別に扱われます（足すと「ファイルと一致しない」扱いになり、新しいウィンドウで開く動きになる）。ファイルとセッションは別物、と覚えておくと混乱しません。

![エディタ窓で Chat: Open in Agents を実行すると Agents ウィンドウへ、Agents ウィンドウで Open in Editor を押すとエディタ窓へ移る流れを示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/img-04-editor-agents-roundtrip.png)

（この図は、公式ドキュメントと Issue のテスト計画をもとにした説明用で、手元の画面ではありません。この行き来は、手元では未確認です。）

## 指示ファイルは、既定フォルダーだけ読まれる

マルチルートで、一番ハマりそうなのがここです。公式のリリースノートには、こう書かれています。

> Custom instructions such as `AGENTS.md` and `.github/copilot-instructions.md` load only from the default folder in the workspace.

![指示ファイルが自動で読み込まれるのは既定フォルダー frontend の AGENTS.md だけで、backend の AGENTS.md は自動では読み込まれないことを示した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-multi-root-agents/images/img-03-instructions-default-folder.png)

つまり、`backend` にだけ「日付は ISO 8601 で扱う」と書いた `AGENTS.md` があっても、`frontend` を既定フォルダーにしたセッションでは、**自動では読み込まれません**。エージェントが自分でそのファイルを開けば読めますが、「必ず効く指示」ではなくなります。

私のおすすめの回避策は、この2つです。

1. **既定フォルダーを、作業の中心になるリポジトリにする**
2. **既定フォルダーの `AGENTS.md` に、ほかのリポジトリの役割と、守ってほしいルールの要点を書いておく**

たとえば、こんな感じです。

```markdown:frontend/AGENTS.md
# frontend のルール

- テストは `npm test`
- 表示用の整形関数は `src/` に置き、副作用を持たせない

## 関連リポジトリ（同じセッションに入っている場合）

- `../backend`: Todo の API 側。日付は ISO 8601 の文字列で返す。変更したら `npm test` を実行する
- `../docs`: API メモ（Git 管理外）。レスポンスの形を変えたら `api-notes.md` も更新する
```

スキルや MCP サーバーなど、ほかのカスタマイズの扱いは、リリースノートには書かれていません。自分の環境で確認するのが確実です。なお、Cloud セッションは既定フォルダーだけを使います（公式ドキュメント）。

（この「既定フォルダーだけ」は、公式のリリースノートの記述で、手元では確認できていません。エージェントが `backend/AGENTS.md` を**ファイルとして自分で開いて読む**ことはあるので、「読まれた」だけでは、自動で読み込まれた証拠にはならない点にも注意です。）

## 他のツールはどうしてる？（海外の情報）

「複数リポジトリを1回の依頼で触らせたい」という要望は、VS Code だけの話ではありません。2026年に入って、主要なツールが似た機能を出しています。

| ツール | 仕組み | 指示ファイル・設定の扱い |
| ------ | ------ | ------------------------ |
| **VS Code 1.150** | Agents ウィンドウのセッションにフォルダーを追加、または `.code-workspace` | **既定フォルダー**からだけ読み込む |
| **Claude Code** | `/add-dir`、`--add-dir`、`permissions.additionalDirectories` | 追加フォルダーの `CLAUDE.md` は、環境変数 `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` のときだけ読み込む（Claude Code Club の解説） |
| **Cursor 3.2**（2026-04-24） | Agents Window のマルチルートワークスペース | ルートごとの `AGENTS.md` は、そのサブツリーで作業するときに効く。**複数ルートでの合成ルールは、公式ドキュメントに記載なし**（AgentPatterns.ai） |
| **Codex アプリ**（build 26.715、2026-07-23） | プロジェクトに複数フォルダーを登録し、1つを**プライマリフォルダー**にする | `AGENTS.md`・スキル・`config.toml` の自動読み込みは**プライマリフォルダーだけ**（Daniel Vaughan 氏の解説） |

私が面白いと思ったのは、**VS Code、Claude Code、Codex が、揃って「指示ファイルは、メインのフォルダーのものだけを既定で読む」設計**に落ち着いている点です。複数のリポジトリが別々の指示ファイルを持っていると、衝突したときに、どれを優先するかが決まらないからだと思います。

もう少し細かい話もあります。

- **Claude Code**: 解説記事によると、「2セッションに分けると、片方が `timezone`、もう片方が `timeZone` と書いて、名前がずれる」といった事故を、同じ会話で両方を編集することで防げる、と紹介されています（Claude Lab）。`git status` を各リポジトリで先に綺麗にしておく、という運用のコツも書かれています
- **Cursor**: AgentPatterns.ai の2026年8月時点の記事では、**マルチルートのセッションでは、worktree と Cloud エージェントが無効**と紹介されています。VS Code 1.150 は、そこを **New Worktree for All Folders** で埋めに来ています。ただし、Cursor 側の現状は、各自で最新の情報を確認してください
- **Codex**: 2026-07-30 に「Review changes across repositories」を追加し、複数リポジトリの diff を1画面で見られるようにしたそうです（AgentPatterns.ai が Codex の changelog を紹介）。VS Code の **Repository ピッカー**とほぼ同じ考え方です

### そもそも、モノレポにすればいいのでは？

Sourcegraph のブログ（2026-10-14）は、ここを整理しています。

- モノレポなら、エージェントは `grep` で答えまで辿り着けます。ポリレポでは、**エージェントが届く範囲は、モデルではなくハーネスの設計で決まる**。多くの Cloud エージェントは1タスク1リポジトリなので、他のリポジトリはそもそも見えない
- 同社の自社ベンチマーク（CodeScaleBench、370タスク・40以上のリポジトリ・9言語）では、リポジトリ横断のタスクで、横断検索を足すと precision@5 が 0.007 から 0.471 に上がった、と書かれています

ただし、これはベンダー自身のベンチマークなので、**参考程度**にしておくのがよいと思います。私の整理は、こうです。

- **モノレポにできるなら、いちばん素直**
- **ポリレポのままなら、マルチルートで「見える範囲」を広げる**（今回の VS Code 1.150 や、Claude Code の `/add-dir` など）
- どちらでも、**「どのリポジトリが何を担当するか」を、既定フォルダーの指示ファイルに書いておく**

## まだ荒削りな点（Issue より）

2026年12月9日時点で、マルチルート周りの Issue を拾いました。

| Issue | 状態 | 内容 |
| ----- | ---- | ---- |
| [#352434](https://github.com/microsoft/vscode/issues/352434) | Closed（マイルストーン 1.151.0） | **New Worktree** で「Move to a New Worktree?」を **Skip** すると、その backend の編集まで飛ばされる（**手元の 1.150 でも再現**） |
| [#352437](https://github.com/microsoft/vscode/issues/352437) | Closed（1.151.0） | 同じリポジトリのサブフォルダーを Add Context すると、分離の選択（New Worktree ⇄ Branch）が勝手に切り替わる |
| [#352426](https://github.com/microsoft/vscode/issues/352426) | Closed（1.151.0） | エディタ窓を開いたままだと、ワークスペースのセッションにフォルダーを追加できない |
| [#352427](https://github.com/microsoft/vscode/issues/352427) | Closed（1.151.0） | Restricted Mode で、New が信頼を確認しない。送信時のダイアログにフォルダーが全部載らない |
| [#351700](https://github.com/microsoft/vscode/issues/351700) | Open | **WSL** の中のリポジトリで構成した `.code-workspace` は、Agents ウィンドウで開けない |
| [#347663](https://github.com/microsoft/vscode/issues/347663) | Open | リモートウィンドウでは、**最初のフォルダーだけ**が引き継がれ、Open in Editor は `.code-workspace` ではなくフォルダーを開く |
| [#334397](https://github.com/microsoft/vscode/issues/334397) | Open | 別の場所にあるフォルダーでも、**名前（basename）が同じ**だと、1つのワークスペース欄にまとまってしまう |
| [#352476](https://github.com/microsoft/vscode/issues/352476) | Open | インボックスを有効にしていると、**New Workspace…** の入口が見つけにくい（New ▸ New Workspace… かコマンドパレットから） |
| [#330148](https://github.com/microsoft/vscode/issues/330148) | Open | 複数ルートの Changes まわりの残件。この Issue は 11月25日の更新で、1.150 の Repository ピッカーより前の内容も含む |

閉じている4件は、**マイルストーンが 1.151.0** です。修正は 1.151 に入る扱いなので、**1.150（Stable）には残っている**可能性が高いです。たとえば **Skip** は、テスト計画では「Skip して backend をその場で編集する」はずなのに、実際は編集まで飛んでしまう、という内容です。**Move to a New Worktree?** が出たときは、Skip ではなく**許可する**ほうが安全そうです。

## どれを使う？

| やりたいこと | おすすめ |
| ------------ | -------- |
| 今回だけ、もう1つのリポジトリも見せたい | **Add Context > Folder**（設定不要） |
| 毎回同じ組み合わせで作業する | **New Workspace** で `.code-workspace` を作る（Experimental） |
| 並列で複数のセッションを走らせたい | **New Worktree for All Folders** で、各リポジトリを worktree で分ける |
| 片方のリポジトリだけ、先にコミットしたい | **Changes の Repository ピッカー**で選んでから Commit |
| 指示ファイルを確実に効かせたい | **既定フォルダー**を作業の中心にして、そこの `AGENTS.md` に関連リポジトリの要点を書く |
| エディタでデバッグしながら続けたい | **Open in Editor** |

## 向いていない場面

- **リモートホスト・Dev Container・Cloud セッション**: 公式ドキュメントで、マルチフォルダーのセッションは対象外
- **WSL 内のリポジトリで組んだワークスペース**: #351700 が Open
- **リポジトリごとに指示ファイルを分けて、全部を自動で効かせたい**: 既定フォルダー以外は自動では読まれない
- **コミット前のフックに頼っているチーム**: Changes の Commit は `--no-verify`

## まとめ

- VS Code 1.150 で、Agents ウィンドウの1つのローカルセッションに、**複数のフォルダーと Git リポジトリ**を入れられるようになった。**Add Context > Folder** は設定不要で、名前付きワークスペース（`sessions.workspaces.enabled`）は Experimental
- **既定フォルダー**が、作業ディレクトリ・ベースブランチ・カスタム指示の読み込み元を決める。外せるのは、足したフォルダーだけ
- **Changes** は Repository ピッカーで、コミットも破棄もリポジトリ単位。ただし Commit は `--no-verify`
- worktree は、**New Worktree**（既定フォルダーだけ先に）と**New Worktree for All Folders**（Git リポジトリ全部に先に。Git 以外はそのまま編集）の2種類。ベースブランチを選べるのは既定フォルダーだけ
- **`AGENTS.md` と `.github/copilot-instructions.md` は、既定フォルダーからだけ**読まれる。Claude Code・Codex も、メインフォルダー中心の設計
- Skip で編集が飛ぶバグ（#352434）は、**手元の 1.150 でも再現**した。修正は 1.151.0 のマイルストーン。WSL とリモートウィンドウは、まだ対象外

私は、今回のアップデートを、「エージェントが見える範囲を広げた」というより、**「見える範囲を自分で決めて、変更をリポジトリごとにレビューできるようにした」**更新だと感じました。複数のリポジトリを同時に触らせると、変更の責任が曖昧になりがちです。**Repository ピッカーで1つずつコミットでき、worktree で先に分けられる**のは、その不安にきちんと答えています。

まずは、手元の2つのリポジトリで、**Add Context > Folder** を1回試してみるのがおすすめです。設定を変えずに、1セッションで両方を見せたときの違いが分かります。

Experimental の機能なので、違和感があったら、[microsoft/vscode に Issue](https://github.com/microsoft/vscode/issues) を出してほしい、と公式も書いています。

## 参考

**公式**

- [Visual Studio Code 1.150（Multi-root workspace support）](https://code.visualstudio.com/updates/v1_150#_multi-root-workspace-support-experimental)
- [Use the Agents window ― Work across multiple folders and workspaces（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/agents-window#_work-across-multiple-folders-and-workspaces)
- [Organize sessions ― Group by workspace（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/sessions/organize-sessions#_group-by-workspace)
- [Work with agents in worktrees（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/worktrees)

**GitHub（microsoft/vscode）**

- [#311148 Agents App: Support multi-root workspaces with cross-repo change tracking and worktrees](https://github.com/microsoft/vscode/issues/311148)
- [#352261 Test: Agents - changes and worktrees across several repositories](https://github.com/microsoft/vscode/issues/352261)
- [#352264 Test: Agents - workspaces between editor windows and the Agents window](https://github.com/microsoft/vscode/issues/352264)
- [#330148 Gaps in Multi-root workspace folders in Agents Window](https://github.com/microsoft/vscode/issues/330148)
- [#321651 Support actual multi-root folder context with SDK/AHP harness](https://github.com/microsoft/vscode/issues/321651)
- [#352434 Agents: Skip on "Move to a New Worktree?" also skips the requested edit in the original folder](https://github.com/microsoft/vscode/issues/352434)
- [#352437 Agents: adding a subfolder through Add Context silently resets draft isolation](https://github.com/microsoft/vscode/issues/352437)
- [#351700 Agents Window's multi-root workspace doesn't support WSL](https://github.com/microsoft/vscode/issues/351700)
- [#347663 Agents window "Open in Editor" opens a new folder window instead of the existing workspace window](https://github.com/microsoft/vscode/issues/347663)
- [#334397 Agents window: sessions from different folders with the same basename collapse into one workspace section](https://github.com/microsoft/vscode/issues/334397)
- [#352476 New Workspace... is hard to discover when the inbox or the separate navigation list is on](https://github.com/microsoft/vscode/issues/352476)

**海外の記事・解説**

- [Claude Code Multiple Repos: Work Across Two Projects in One Session With /add-dir（Claude Code Club）](https://www.claudecodeclub.ai/blog/claude-code-multiple-repos)
- [Editing Multiple Repositories at Once With Claude Code（Claude Lab）](https://claudelab.net/en/articles/claude-code/claude-code-add-dir-cross-repository-editing-guide)
- [Cursor Multi-Root Workspaces for Cross-Repo Agent Edits（AgentPatterns.ai）](https://www.agentpatterns.ai/tools/cursor/multi-root-workspaces/)
- [Multi-Folder Projects in Codex: How Primary Folders, Writable Roots, and Cross-Repo Workspaces Actually Work（Daniel Vaughan）](https://codex.danielvaughan.com/2026/07/24/codex-multi-folder-projects-primary-folder-writable-roots-cross-repo-workspace-configuration/)
- [Monorepo vs polyrepo: pros, cons & how to choose (2026)（Sourcegraph）](https://sourcegraph.com/blog/monorepo-vs-polyrepo)
