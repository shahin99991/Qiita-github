---
title: VS Code 1.150 速報まとめ：マルチルート Agents・スマホで続き・デバッグ文脈・Inbox 優先度を一気に整理
tags:
  - VSCode
  - GitHubCopilot
  - AIエージェント
  - GitHub
  - アップデート
private: false
updated_at: '2026-12-09T23:57:54+09:00'
id: 60129e68dfbc866648f2
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！アドベントカレンダー９日目のロホマン シャヒンです！VS Code のリリースノートを毎週読んでいるShahinです！

この記事は、[VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops) の9日目です。

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
:::

2026年12月9日に、**VS Code 1.150** がリリースされました。今回は、この更新の**速報まとめ**です。公式のリリースノートと関連ドキュメント、海外の解説記事を読んで、「何が変わったか」「どこで動くか」「気をつけたい点」をコンパクトに整理しました。

実際に触っての検証は、この先、機能ごとの検証記事として出していきます。なので、この記事の内容は**リリースノートとドキュメントをもとにした整理**で、手元での動作確認はまだです。2026年12月9日時点の情報として読んでください。

:::note warn
1.150 の目玉機能の多くは **Experimental / Preview** です。設定名や画面の文言は、今後変わる可能性があります。
:::

## TL;DR

![VS Code 1.150 の主な新機能6つを、カードで示した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/img-00-tldr-overview.png)

**何が変わった？**
公式のリリースノートは、「フォルダーやリポジトリをまたぐ作業で、セッションを分けなくてよくなった」と書き出しています。さらに、スマホやブラウザからの続き、リモートホストでの自分のモデル、デバッグ中の状態をエージェントに渡す機能が加わりました。

| 機能 | 状態 | ひとこと |
| ---- | ---- | -------- |
| マルチルート Agents | Experimental（フォルダー追加は設定不要） | 複数のローカルフォルダー・Git リポジトリを1セッションで |
| 再起動後のセッション再開 | 既定で有効 | VS Code の更新を、エージェントの完了待ちにしなくていい |
| リモートで BYOK・モデルルーター | Experimental | SSH・WSL・トンネルのホストで、自分のキーとルーターが使える |
| Web・モバイルで続き | Experimental | QR コードで GitHub Mobile へ |
| Inbox の優先度・返事待ち判定 | Preview | 見逃しがちなセッションを上に出す |
| デバッグ文脈をチャットへ | 追加済み | 停止中の状態を、そのままエージェントに渡せる |
| Sandbox プロファイル・Linux の Repair | 既定で有効 | リモートごとにルールを分けられる |
| SHA-256 リポジトリ対応 | 追加済み | 64文字のコミットハッシュに対応 |

**対象**: VS Code 1.150（Stable）。Agents ウィンドウと Copilot を使っている人向けです。

## 新機能は「どこで動くか」で整理すると分かりやすい

![新機能を、ローカルセッション・リモートのエージェントホスト・Web とモバイルの3つに分けた図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/img-01-where-it-runs.png)

リリースノートを読んでいて、いちばん混乱したのがここでした。**機能ごとに、動く場所が違う**んですよね。特に、マルチルートは**ローカルのセッションだけ**で、リモートホスト・Dev Container・Cloud セッションは対象外です。先にこの地図を頭に入れておくと、読みやすくなります。

## 1. Agents：複数フォルダー、再開、リモートのモデル

### マルチルート（複数フォルダーを1セッションで）

Agents ウィンドウの1つのセッションに、複数のローカルフォルダーと Git リポジトリを入れられるようになりました。

- **Add Context > Folder** で、送信前にも、実行中のチャットにもフォルダーを足せる（**設定不要**）
- **New > New Workspace** で、名前付きの `.code-workspace` を作って使い回せる（`sessions.workspaces.enabled`、Experimental）
- Changes タブで、**リポジトリごと**に絞り込み・コミット・破棄ができる
- **New Worktree for All Folders** で、Git リポジトリ全部に先に worktree を作れる
- **Open in Agents / Open in Editor** で、エディタ窓と行き来できる

設定画面で `sessions.workspaces.enabled` を検索すると、説明文に「Working in several folders in a session does not need workspaces.（セッションで複数フォルダーを扱うだけなら、ワークスペースは要らない）」とありました。公式の説明どおり、**フォルダーを足すだけなら、この設定はオフでOK**です。同じ検索で、Inbox モードでワークスペースと環境のフィルターを出す `sessions.list.inboxWorkspacesFilter.enabled`（Experimental）も出てきました。

![設定画面で sessions.workspaces.enabled を検索した画面。Experimental のチェックボックスが赤枠で示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/setting-02-sessions-workspaces.png)

落とし穴は1つあります。`AGENTS.md` や `.github/copilot-instructions.md` は、**既定フォルダーからしか読み込まれません**。「全部のリポジトリの指示ファイルが効く」わけではないので、注意です。これは、Claude Code や Codex も似た設計で、複数リポジトリの指示が衝突したときに優先順位が決まらないからだと思います。詳しい手順と他ツールとの比較は、別の記事で書く予定です。

### 再起動後のセッション再開

`chat.agentHost.resumeSessionsAfterRestart` が追加されました。VS Code が再起動したとき（更新など）に、動いていたローカルの Copilot harness セッションが、戻ってきたら自動で続きから動きます。

- 確認や質問で**入力待ちのセッションは、自動では続きません**（再起動前に警告が出る）
- 設定は3択で、既定は **`afterRestart`**（更新などで VS Code 自身が再起動したときだけ再開。終了したときは再開しない）
- `afterShutdown` にすると、VS Code を終了したあとも再開する
- `off` で無効にできる

![設定画面で chat.agentHost.resumeSessionsAfterRestart を検索した画面。afterRestart（既定）・afterShutdown・off の3つの選択肢が赤枠で示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/setting-01-resume-sessions.png)

ちなみに、この設定には Experimental のバッジが付いていました。

「更新したいけど、エージェントが動いてるから待つ」がなくなるのは、地味にうれしいです！

### リモートホストで、自分のモデルとルーターを使う（Experimental）

これまで、リモートのエージェントホストでは、自分の PC にある BYOK モデルやモデルルーターが使えませんでした。1.150 では、次の2つが入っています。

| 機能 | 設定 | 条件・注意 |
| ---- | ---- | ---------- |
| BYOK モデルの共有 | `chat.agentHost.byokModels.directEndpoints.enabled`（Experimental・Advanced。前提として `chat.agentHost.byokModels.enabled` が必要） | ホストが**直接**プロバイダーのエンドポイントを呼ぶ。キーはホストのメモリ上だけ。**公開 HTTPS** でホストから届くモデルのみ（`localhost` の Ollama などはローカルセッション専用）。モデルのオプションやリクエストヘッダーなど、**認証情報を含みうる設定を持つモデルは、この方式の対象外**（従来どおりの動き） |
| モデルルーターの共有 | `chat.copilot.modelRouter.enabled`（Preview・Advanced） | モデルピッカーの **Routers** タブに出る。ルーティングはリモートホスト上で行うので、**そのホストにあるモデルだけ**使える。ホストに接続した人は、**共有したルーター設定を読める** |

![設定画面で chat.agentHost.byokModels.directEndpoints.enabled を検索した画面。Experimental と Advanced のバッジと、説明文が表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/setting-03-byok-direct-endpoints.png)

![設定画面で chat.copilot.modelRouter.enabled を検索した画面。Preview と Advanced のバッジと、リモートのエージェントホストにも登録される旨の説明文が表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/setting-04-model-router.png)

対象は、SSH・開発トンネル・WSL で直接つないだホストです（ルーターの設定画面の説明文には、Dev Container も挙がっていました）。GitHub environment として共有した PC は、自分のルーターを受け取らず、その PC に保存されたルーターを出します。

## 2. スマホ・Web で続きをやる（Experimental）

`chat.agentHost.openOnWebAndMobile.enabled` をオンにすると、セッションの **Continue on > Web / Mobile** で、次のことができます。

- **Web**: ブラウザの Agents ウィンドウで開く
- **Mobile**: 表示された **QR コードを読んで、GitHub Mobile で続きを開く**

席を離れたときに、進捗を見たり、エージェントの質問に答えたりする用途です。対象は、Cloud セッション、GitHub environment として共有した PC のセッション、ローカルセッション（必要なら、PC を GitHub environment として共有するよう案内される）です。**開発トンネル経由のセッションは、Web のみ**でモバイルは対象外です。設定の説明文によると、セッションのコンテキストメニューと More Actions に加えて、**最後の応答のツールバー**からも選べます。

![設定画面で chat.agentHost.openOnWebAndMobile.enabled を検索した画面。Experimental のバッジと、Web と GitHub Mobile で続けられる旨の説明文が表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/setting-05-open-on-web-mobile.png)

### 海外の情報：他ツールの「スマホから見守る」体験

「スマホからエージェントを見守る」は、Copilot CLI と Claude Code の両方が先に出していた体験です。cantoni.org の比較記事（2026年5月公開、11月に更新）では、どちらも**作業は PC 側で動いたまま、スマホは承認や進捗確認のためのインターフェース**になる、と紹介されています。

- 長時間のタスクを投げておいて、承認や判断が必要なときだけスマホで答える使い方が向いている
- Copilot 側は、PC 側で待っていたプロンプトがモバイルに出ないことが1回あった
- Claude Code 側は、プッシュ通知がある分、無人に近い運用で有利、という評価

これは、VS Code 1.150 の機能の検証ではなく、**同じ「スマホで続き」というジャンルの体験談**です。1.150 の挙動が同じとは限りません。検証記事で、通知まわりを確かめたいと思っています。

## 3. Inbox：返事待ちと優先度（Preview / Experimental）

Agents ウィンドウの Inbox まわりに、4つの設定が入りました。

![エージェントが文章で質問して終了したセッションを、判定モデルが返事待ちとして検出する流れの図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/img-03-inbox-needs-you.png)

| 設定 | 状態 | 何をする |
| ---- | ---- | -------- |
| `sessions.list.needsYou.enabled` | Preview | 終わったセッションの最後のメッセージを判定モデルが見て、**返事が必要なものにフラグ**を付ける |
| `sessions.list.inboxPriorities.enabled` | Preview | `~/.copilot/inbox.md` に書いた優先度に合うセッションを、各セクションの先頭に出す |
| `sessions.list.inboxHighPriority.enabled` | Experimental（Inbox モードで既定） | セッションに **Mark as High Priority** を付けて、目立たせる |
| `sessions.list.inboxTabs.enabled` | Experimental | Inbox・Working・On Hold・Acknowledged を**タブ**で切り替える |

エージェントが「テストも更新しますか？」のように、質問ツールを使わず**普通の文章で聞いて終わる**ことってありますよね。終わったように見えて、見逃してしまうやつです。そこを拾うのが、`needsYou` です。

優先度は、`inbox.md` に見出しと説明を書くだけです。**Edit Inbox Priorities** を実行すると、コメント付きの例入りでファイルが作られます。

```markdown
## 本番障害の調査
本番環境のエラーや、アラートの調査に関するセッション。

## レビュー待ちの PR
自分のレビューが必要な Pull Request に関するセッション。
```

:::note warn
判定モデルを使う2つの機能は、**セッションのタイトルと最後のメッセージ（優先度の機能は、優先度のテキストも）を、Copilot アカウント経由でモデルに送ります**。管理者は `ChatSessionsDecisionModels` ポリシーで制御できます。`inbox.md` に、顧客名や障害の詳細を書かないよう、チームでルールを決めておくと安心です。
:::

## 4. デバッグ中の状態を、チャットに渡す

エディタ窓の Chat ビューで、**Add Context (+) > Debug Session** を選ぶと、実行中・停止中のデバッグセッションを添付できます。Call Stack のセッションや、Variables・Watch の項目を右クリックして **Add to Chat** でも渡せます。

![デバッグ中の状態を Add Context でエージェントに渡す流れの図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-150-release-summary/images/img-02-debug-context-flow.png)

セッション全体を添付すると、**その時点のスナップショット**として、次の内容が入ります（リモートワークスペースやリモートのエージェントホストでも動く）。

- セッションの状態、コールスタック
- ブレークポイント、ウォッチ式
- 読み込み済みの変数
- 直近の Debug Console の出力

エージェントに**ライブでデバッガーを操作させる**わけではありません。そして、スナップショットは、送信前にセッションが終わっても残ります。公式の[「Debug and fix a bug with an agent」ガイド](https://code.visualstudio.com/docs/agents/guides/fix-a-bug-with-agents)にも、この機能が**証拠の渡し方の1つ**として載っています。同じガイドには、添付する前に、API キーやトークン、接続文字列を伏せるよう注意書きがあります。

「変数の値を、手でコピペして説明する」作業は、デバッグ中の地味なストレスなので、ここはかなり楽しみです！

## 5. サンドボックス：Repair とプロファイル

- **Linux で依存が足りないとき**: エージェントサンドボックスには Bubblewrap（`bwrap`）と `slirp4netns` が必要です。足りないと、チャットの警告バナーに **Repair** が出ます。不足パッケージと実行するコマンドを先に見せて、ホスト側のターミナルでインストールし、`sudo` のパスワードもそこで入れます。ユーザー名前空間のようなシステムのセキュリティ設定を変えるときは、別に確認が入ります
- **Sandbox プロファイル（既定で有効）**: **Sandbox: Manage Sandbox Profiles** でプロファイルを作り、Agents ウィンドウの **Manage Remote Environments** で、リモートホストごとに割り当てます。変更はホストに同期され、競合したら **Sync** ボタンでローカル側の内容を反映できます

プロファイルまわりは、1.148 の Dev Container・サンドボックスの記事の続きです。

## 6. ソース管理・エディタ・拡張機能の小ネタ

| 項目 | 内容 |
| ---- | ---- |
| **SHA-256 リポジトリ** | 組み込みの Git とエージェントの作業が、SHA-256 のリポジトリ（コミットハッシュが64文字）に対応。GitHub 側は、2026年12月3日に public preview。ハッシュは作成後に変えられず、既存リポジトリは SHA-1 のまま。Git 2.30 以降が必要で、Git 3.0 では新規リポジトリの既定になる予定、と GitHub の Changelog にあります |
| **Multi diff エディタのカード表示** | ファイルごとに枠付きのカードで表示。前の見た目に戻すには `multiDiffEditor.experimental.variant` を `noCards` に |
| **新規ファイルのヒント** | 空の untitled ファイルに、コード生成・言語選択・Markdown エディタで開く・新しいチャットエディタなどの**アクション一覧**が出る（既定で有効） |
| **色付きの Modern アイコン** | **Preferences: File Icon Theme** で **VS Code Modern Color Icons** を選ぶ |
| **アイコンの意味検索** | アイコンピッカーが、別名・タグ・カテゴリ・説明も検索。ターミナルの Change Icon で `test` と打つと、テスト系が出る |
| **Windows の GPU 描画（Experimental）** | `editor.experimentalGpuAcceleration` の描画が、ClearType（サブピクセル）に対応。125%・175% でも、文字がカーソルからずれにくくなった。ClearType は WebGPU が必要で、WebGL2 にフォールバックするとグレースケールのまま。ノートブックのセルにも対応 |
| **拡張機能 API** | `workspace.isAgentManaged` が確定。今のところ、Agents ウィンドウ内のワークスペースかどうかを判定できる |

## 海外の情報：企業目線では「運用の面が広がった」

Big Hat Group のリリース当日の解説は、1.150 を「単なる生産性の更新ではなく、**運用の対象が広がった更新**」と書いています。CTO・IT リーダー向けの記事で、ポイントはこの3つでした。

- **リモートの BYOK・ルーター**: キーがホストのメモリ上に載る。**どのホストを信頼するか**、公開 HTTPS で届くかを、先に決める
- **返事待ち判定・優先度**: データの流れが増える。`ChatSessionsDecisionModels` を確認してから有効にする。**手動の High Priority とタブは、データが外に出ないので、導入しやすい**
- **マルチルート**: **どのリポジトリを同じセッションに入れてよいか、どのフォルダーを既定にするか**を決める。雑に選ぶと、別のフォルダーにある指示が効かない

個人で使う分には、設定を入れるだけですが、チームで使うなら、この「決めごと」を先に作っておくのが良さそうです。

## どれから試す？

| やりたいこと | まず試すもの |
| ------------ | ------------ |
| 2つのリポジトリにまたがる変更をまとめて頼みたい | **Add Context > Folder**（設定不要） |
| バグの調査をエージェントに手伝わせたい | **Add Context > Debug Session** |
| 席を外しているとき、エージェントの質問を見逃したくない | `needsYou`（Preview）か、**Continue on Mobile** |
| 長めのタスクを流しているとき、VS Code を更新したい | 何もしなくて OK（再起動後の再開は既定で有効） |
| リモートホストで、自分のモデルを使いたい | BYOK の共有（まずは、キーとホストの信頼を確認） |

## まとめ

- 1.150 の中心は、**Agents ウィンドウの「場所」の制限が減ったこと**。複数フォルダー、スマホ・Web、リモートホストへ広がった
- ただし、**機能ごとに動く場所が違う**。マルチルートはローカルだけ、モバイルは開発トンネルでは使えない、など
- **デバッグ文脈をチャットに渡す**機能は、設定なしで試せる。スナップショットを送る前に、機密情報の確認を
- 判定モデルを使う Inbox の機能と、リモートの BYOK・ルーターは、**データとキーの流れが増える**。チームなら、先に決めごとを作る
- 目玉機能の多くが Experimental / Preview。この記事は、リリースノートとドキュメントをもとにした速報で、**手元の検証は、これからの記事で出していきます**

「エージェントが見える範囲」と「エージェントに触らせていい範囲」が、同時に広がった更新だと感じました。まずは、設定を変えずに使える **Add Context > Folder** と **Debug Session** あたりから、試してみるのがおすすめです！

ちなみに、ローカル harness の廃止（2027年2月に削除予定）は、今回の1.150 でも「Upcoming deprecations」に残っています。使っている人は、移行の準備をしておくと安心です。

## 参考

**公式**

- [Visual Studio Code 1.150（リリースノート）](https://code.visualstudio.com/updates/v1_150)
- [Debug and fix a bug with an agent（VS Code Docs）](https://code.visualstudio.com/docs/agents/guides/fix-a-bug-with-agents)
- [Use the Agents window ― Work across multiple folders and workspaces（VS Code Docs）](https://code.visualstudio.com/docs/agents/run/agents-window#_work-across-multiple-folders-and-workspaces)
- [SHA-256 Git repositories are now in public preview（GitHub Changelog）](https://github.blog/changelog/2026-12-03-sha-256-git-repositories-are-now-in-public-preview/)

**海外の記事・解説**

- [VS Code 1.150: Agents Across Repositories（Big Hat Group）](https://www.bighatgroup.com/blog/vs-code-1-150-agents-across-repositories/)
- [Remote Control: Copilot vs Claude Code（cantoni.org）](https://www.cantoni.org/2026/05/27/remote-control-copilot-vs-claude-code/)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを2つ紹介させてください。

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot のモデル選びやコスパ、Metrics Viewer の進化、サポート業務での使い方など、10分 LT 2本と、25分のセッション2本をお届けします。初参加の方も、聞くだけの方も大歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）、参加費無料
- 参加方法: connpass で申込後、参加者向けの案内にある Teams URL から参加
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

