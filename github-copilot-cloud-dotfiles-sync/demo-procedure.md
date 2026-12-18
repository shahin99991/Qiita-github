# デモ手順書：Copilot in the cloud の dotfiles 同期（2026-12-17）

記事 [article-qiita.md](./article-qiita.md) のスクリーンショットを撮って、記事の `【要実機確認】` を埋めるための手順書です。
**上から順にやれば、記事の `demo-XX` 画像が全部撮れて、確かめたい V1〜V8 も全部埋まる**ように並べてあります。

- 所要時間の目安: **約35分**（準備5分、同期の設定10分、クラウドセッションで確認15分、後片付け5分）
- **検証用リポジトリ**（クラウドセッションで開く、題材）: [srohoman-bot/github-copilot-cloud-dotfiles-sync-demo](https://github.com/srohoman-bot/github-copilot-cloud-dotfiles-sync-demo)（**構築済み**。**public**。中身はすべてダミー）
- ローカルの作業フォルダー: `~/github-copilot-cloud-dotfiles-sync-demo`（WSL。clone 済み）
- **dotfiles のリポジトリは、別に作ります**（パート 1）。名前は `srohoman-bot/dotfiles-demo`（**private**）。上のリポジトリには、`.copilot` を**置きません**（理由は下の「構築済みの環境」）
- サンプルの dotfiles: [dotfiles-sample/](./dotfiles-sample/)（ダミー。`🧳` と `（skill: …）`・`（agent: …）` の印が付く）
- デモ用のスクリプト: [scripts/](./scripts/)（dotfiles リポジトリの作成・更新・やり直し。実行は、このフォルダーから）- 画像の保存先: `./images/`（記事の画像パスは、先に書いてあります）
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-copilot-cloud-dotfiles-sync/images/<ファイル名>`
- 生成済みの図解（撮影不要）: `img-00-tldr-overview.png` / `img-01-before-after.png` / `img-02-how-it-works.png` / `img-03-before-push-checks.png`（GPT Image 2.5 で作成。`images/` に入っています）
- すでに確認済みのこと（2026-12-18、WSL）: サンプルの `.copilot` は、**ローカルの Copilot CLI 1.0.125** で、`COPILOT_HOME` をサンプルに向けると、🧳（instructions）、`（skill: repo-tour）`、`（agent: readonly-explainer）` の3つとも効きました。**クラウドでの確認は、まだです**（このファイルで行います）

> ⚠️ **公開前の注意**
> - 画像を GitHub に push するまで raw URL は 404 です。記事を公開する前に、必ず画像を先に push してください
> - 記事の frontmatter は `ignorePublish: true` にしてあります。画像を入れて、`【】` をすべて消してから `false` にします
> - **この機能の設定（dotfiles リポジトリの選択）は、Codespaces と共有**です。すでに Codespaces で dotfiles を使っているなら、**元の選択を控えてから**始めて、終わったら戻します（パート 0-2、パート 9）
> - dotfiles に、トークン・API キー・個人のメールアドレスを入れない。**リポジトリ全体がサンドボックスにコピーされる**ので、サンプル以外のファイルも置かない
> - リポジトリの選択画面（ドロップダウン）には、**自分の private リポジトリ名が一覧で出る**ことがあります。写り込んだら、撮り直すか、ぼかす
> - 公式の画像（changelog のヘッダー画像など）は転載しない

## 構築済みの環境（2026-12-19 時点）

| 何が | どこに | 状態 |
| ---- | ------ | ---- |
| 検証用リポジトリ（題材） | `srohoman-bot/github-copilot-cloud-dotfiles-sync-demo`（public） | ✅ 構築済み。`main` に、小さな Task Board（`web/`・`api/`・`worker/`・`docker-compose.yml`）。`npm test` は 5 件 pass。CI（Actions）も緑 |
| Issue #1 | 同上 | ✅ 「GET /api/tasks に、未完了だけを返す open=true を追加する」。**パート 7 の B** で使う（まだ Copilot に assign していない） |
| dotfiles リポジトリ | `srohoman-bot/dotfiles-demo`（private） | ✅ **作成済み**（スクリプトで作成・push）。`.copilot/` の3ファイルと `README.md` だけ |
| dotfiles の設定（Copilot の Cloud / Codespaces） | github.com の設定 | ⬜ **未変更**（元はオフ）。パート 2 で行う |

- `gh` のアクティブなアカウントは `srohoman-bot`（`gh auth status` で確認済み）。`shahin99991` も登録されているので、スクリプトは、アクティブなアカウントが違うと止まります
- `srohoman-bot/dotfiles-demo`（private）は、**作成済み**です（2026-12-19 01:00 ごろ。`.copilot/` の3ファイルと `README.md` の、4ファイルだけが入っていることを確認済み）。Copilot の dotfiles 設定は、**元はオフ**でした（画面で確認）。Codespaces 側の元の設定は、パート 0-2 で画面を見ます
- **題材のリポジトリに、`.copilot`・`.github/skills`・`.github/agents`・`AGENTS.md`・`copilot-instructions.md` を、意図的に置いていません**。置くと、dotfiles から届いたのか、リポジトリにあったのかが、見分けられなくなります。エージェントがリポジトリの中の SKILL.md を読んで、印を書いてしまうこともありえます。README にも、skill や agent の名前、印の文字は書いていません
- 題材のリポジトリは、**public** です。何をコミットしても、世界中から見えます
- スクリプト（`./scripts/` で実行。どれも、環境変数 `DOTFILES_REPO`（既定 `dotfiles-demo`）と `DOTFILES_DIR`（既定 `~/<リポジトリ名>`）で、対象を変えられます）：

| スクリプト | 使うパート | 何をする |
| ---------- | ---------- | -------- |
| `create-dotfiles-repo.sh [--dry-run]` | 1 | `dotfiles-sample/` から、private の `srohoman-bot/dotfiles-demo` を作って push する。すでにあれば止まる |
| `update-skill.sh` | 6 | `repo-tour` の SKILL.md の最後に、「5. 最後に「（updated）」と書く」を足して push する |
| `add-canary-instructions.sh` | 8 | `.copilot/instructions/canary.instructions.md` を足して push する |
| `reset-dotfiles-demo.sh` | やり直し・9 | dotfiles リポジトリを、最初のコミットに戻して force push する |

## 確認する項目（V1〜V8）と結果（2026-12-19）

記事の本文は、この結果で**書き換え済み**です（`【】` は 0 件）。**⚠️ の2項目は、まだ確かめられていません**（下の「残り」）。

| ID | 確かめること | 公式の記載 | 結果 | 記事の場所 |
| -- | ------------ | ---------- | ---- | ---------- |
| V1 | dotfiles リポジトリを作って push できる。設定画面の**項目名と場所** | changelog：「Sync your customizations to the cloud」をオン | ✅ ページの**一番下**の **Sync customizations to cloud sessions**（元はオフ）。チェックすると **Dotfiles repository > Select a repository** が出て、選ぶと **View synced skills in Customize** のリンクが出る。Codespaces の **Automatically install dotfiles** も、自動でオン | 「① 用意する」「② 同期をオンにする」 |
| V2 | Customize の **Installed** に、skill と agent が出る | Installed タブに skills と custom agents が出る | ✅ Skills に `repo-tour`、Custom Agents に `readonly-explainer`（どちらも「Personal: Dotfiles」）。**instructions の欄は無い** | 「③」 |
| V3 | **エージェントピッカー**に、custom agent が出る | セッション開始時のピッカーに出る | ✅ リポジトリの **Agents** タブ > Sessions で、モデル名の隣のアイコンから。「From your dotfiles（…）」と出る | 「④」 |
| V4 | クラウドセッションで、**🧳・skill の印・agent の印**が出る | `~/.copilot` に入る | ✅ 🧳、`（skill: repo-tour）`、`（agent: readonly-explainer）` が出た。skill は「Activate repo-tour skill」。agent のセッションでも skill が**自動で**読み込まれた | 「④」 |
| V5 | サンドボックスの `~` に、**リポジトリ全体**がコピーされている | リポジトリ全体をホームにコピー | ⚠️ **一部のみ**。`~/.copilot` に3ファイルがあるのは確認（`config.json`・`logs/`・`session-state/` なども同居）。**`~/README.md` は未確認**（読み取り専用 agent が答えたため） | 「⑤」 |
| V6 | 更新が**いつ反映されるか** | 次に作成・再開するとき | ⚠️ **未確認**（`update-skill.sh` は実行済み。反映の確認の画面がない）。記事は Docs の記載のまま | 「仕組み」（独立した節は無し） |
| V7 | **Actions** のセッションでは効かない | cloud sandboxes だけ | ✅ 方法 A（Environment で Actions）。🧳 も印もなし。「repo-tour skill はこの環境では利用できません」。1分9秒・14 AI credits。Environment は **Cloud（NEW）・Actions・Remote** の3つ | 「⑥」 |
| V8 | `.copilot/instructions/*.instructions.md`（モジュール型）は届くか | 記載なし | ✅ **届いた**（`applyTo: "**"` の canary に、印が付いた） | 「⑦」 |

**残り（記事を直す場所つき）**

- **V5（`~/README.md`）**：記事の「⑤」の最後の段落（「`README.md` が `~` にあったかは…確認できませんでした」）を、結果に差し替える。やり方は、**agent を選ばずに**クラウドセッションを始めて、「ターミナルで `ls -la ~` を実行して、結果をそのまま見せて」と頼む（または、セッションのターミナルを開いて実行する）。`~/README.md` があれば「リポジトリ全体のコピー」を確認できたと書く。無ければ、Docs と違う挙動なので、本文の「リポジトリ全体がコピーされる」を直す（冒頭の注意書き・TL;DR の表・「仕組み」・「注意点」・「まとめ」）
- **V6（更新の反映）**：`./scripts/update-skill.sh` は実行済み。**動いているセッション**・**停止して再開したセッション**・**新しいセッション**で `repo-tour` を頼んで、`（updated）` が出るかを見る。結果が分かったら、記事の「⑤」と「⑥」の間に「更新が届くタイミング」の節を足し、冒頭の注意書きと TL;DR の表の「試していません」を書き換える。**やらなくても公開はできる**（Docs の記載のままだと、注意書きに書いてある）

## 撮影した画像の一覧（`images/`）

元のスクリーンショット25枚は、`images/_original/`（git の対象外）に退避しました。記事に使ったのは、次の12枚です。

| 状況 | 記事の画像名 | 記事の場所 | 中身 | 元のファイル（`_original/`） |
| ---- | ------------ | ---------- | ---- | --------------------------- |
| ✅ | `demo-01-dotfiles-repo-created.png` | ① 用意する | `create-dotfiles-repo.sh` の出力。commit するのは `.copilot` の3ファイルと `README.md` だけ。private の `dotfiles-demo` を作って push | 005754 |
| ✅ | `demo-02-cloud-settings-checkbox.png` | ② 同期をオンにする | Sync のチェックを入れると、Dotfiles repository の Select a repository が出る | 010341 |
| ✅ | `demo-03-cloud-settings-dotfiles-selected.png` | ② | `dotfiles-demo` を選んだ状態。View synced skills in Customize のリンク | 010458 |
| ✅ | `demo-04-codespaces-dotfiles-shared.png` | ② | Codespaces の設定。Automatically install dotfiles がオンで、同じリポジトリ | 010552 |
| ✅ | `demo-05-customize-installed.png` | ③ Customize で確認 | Installed タブ。Skills と Custom Agents（Personal: Dotfiles） | 010520 |
| ✅ | `demo-06-agent-picker.png` | ④ クラウドセッションで使う | Agents タブのエージェントピッカー（From your dotfiles） | 010955 |
| ✅ | `demo-07-skill-result.png` | ④ | skill の返答。Activate repo-tour skill、🧳、`（skill: repo-tour）` | 011241 |
| ✅ | `demo-08-agent-result.png` | ④ | agent を選んだ返答。Ran 1 skill、`（skill: repo-tour）（agent: readonly-explainer）` | 011420 |
| ✅ | `demo-09-sandbox-home.png` | ⑤ サンドボックスの `~/.copilot` を見る | 読み取り専用 agent の返答。`~/.copilot` の中身と `~` の直下 | 011659 |
| ✅ | `demo-10-environment-picker.png` | ⑥ Actions では効かない | Environment のメニュー（Cloud・Actions・Remote） | 012025 |
| ✅ | `demo-11-actions-no-effect.png` | ⑥ | Actions のセッションの返答。skill は利用できない、🧳 も印もなし | 012318 |
| ✅ | `demo-12-modular-instructions.png` | ⑦ モジュール型の instructions | 返答の最後に `（instructions: canary）` | 012650 |

使わなかった画像（`_original/` に残してあります）：途中のローカル CLI の実行画面と、汚れた dry-run（`003540`・`005435`。サンプルに設定やログが混ざっていた状態）、設定画面の「元の状態」（`004216`・`004238`・`004303`・`004400`・`005846`・`005902`）、題材のリポジトリの `npm test`（`005355`）、リポジトリ選択のモーダル（`010445`。他のリポジトリ名が写る）、`011323`（agent を選ぶ途中）、`012525`（canary の push の出力）。

**撮影のコツ**

- 幅は 1200px 前後。ウィンドウを画面いっぱいにせず、**返答が読める大きさ**にする
- **ライトテーマ**に統一する（記事の図解が薄い青白の背景なので、揃う）
- 画面に写ってはいけないもの：個人のメールアドレス、トークン、他の private リポジトリ名、他の会話の内容。写ったら、**撮り直す**かぼかす
- 撮ったら、まず `images/_original/` に元画像を置く（`.gitignore` で、git の対象外にしてあります）。ぼかしや切り取りをした版を、`images/` に、上の名前で保存する（名前を変えると、記事の画像パスと合わなくなる）

---

> ※ 以下のパートは、**撮影前に書いた手順**です（やり直すときの参考）。パートの中の `📸 demo-XX` の画像名は、撮影前の名前なので、最終的な名前は、上の「撮影した画像の一覧」を見てください。

## パート 0：事前準備（約5分）

### 0-1. サンプルを確認する（ローカル。省略可）

すでに確認済みですが、手元で再確認する場合は、次のとおりです。**クラウドではなく、ローカルの CLI での確認**です。

**`COPILOT_HOME` を `dotfiles-sample/.copilot` に直接向けない**でください。CLI が、設定・ログ・セッションのデータを、その場所に書き込みます（実際に、サンプルが汚れて、dotfiles に push されかけました）。**一時ディレクトリにコピーして**から向けます。

```bash
SAMPLE=~/Qiita-github/github-copilot-cloud-dotfiles-sync/dotfiles-sample
TMP="$(mktemp -d)" && cp -r "$SAMPLE/.copilot" "$TMP/home" && mkdir "$TMP/work" && cp "$SAMPLE/README.md" "$TMP/work/"
cd "$TMP/work"
COPILOT_HOME="$TMP/home" copilot -p "repo-tour skill を使って、このリポジトリの構成を説明して。ファイルは変更しないで。"
cd ~ && rm -rf "$TMP"
```

- 返答の1行目に 🧳、最後に「（skill: repo-tour）」が出れば OK です
- `COPILOT_HOME` を差し替えると、ふだんのログイン情報を使えない場合があります。私の環境では、`COPILOT_GITHUB_TOKEN="$(gh auth token)"` を付けて実行しました（トークンは、画面に出さない）
- `create-dotfiles-repo.sh` は、サンプルに想定外のファイル（`config.json`・`logs/`・`session-state/` など）があると、**止まります**。止まったら、表示されたファイルを消してから、やり直します

### 0-2. 今の設定を控える（**必須**）

dotfiles リポジトリの選択は、**Codespaces と共有**です。あとで元に戻せるように、今の状態を控えます。

1. [Copilot in the cloud の設定](https://github.com/settings/copilot/coding_agent) を開いて、dotfiles の項目が**今どうなっているか**を控える（オフか、どのリポジトリを選んでいるか）
2. [Codespaces の設定](https://github.com/settings/codespaces) の Dotfiles も、同じかを確認する
3. サインインしているアカウントと、Copilot のプラン（Free / Pro / Business / Enterprise）を控える → 記事の **`【検証した環境…を記入】`** に書く
4. 今日の日付を、記事の **`【検証日を記入】`** に入れる（例：`2026年12月19日`）

> 組織や Enterprise の Copilot で試す場合は、**Copilot in the cloud のポリシーが有効か**を、先に確認します（Docs の「Access」）。無効だと、そもそもクラウドセッションを始められません。

### 0-3. 検証用リポジトリを確認する

検証用リポジトリは**構築済み**です。やることは、見えることの確認だけです。

1. サインインしているアカウントが **`srohoman-bot`** か（リポジトリの持ち主なので、クラウドセッションを始められる）
2. [github-copilot-cloud-dotfiles-sync-demo](https://github.com/srohoman-bot/github-copilot-cloud-dotfiles-sync-demo) が開けて、`.copilot` や `AGENTS.md` が**無い**こと
3. ローカルの状態を確認する（任意。クラウドセッションに、この clone は要りません）

> **どこで何をするか**：スクリプトと `~/dotfiles-demo` は **WSL** で扱います（`gh` と bash が前提）。クラウドセッションは、Windows のブラウザの github.com か、Copilot app で**GitHub 上のリポジトリ**を選んで始めれば、サンドボックスで動きます（Windows への clone は不要。Copilot app でローカルフォルダーを選ぶと、手元のセッションになり、このデモの対象外）。方法 A（公式のプロンプト）だけは、Windows の Copilot app が見る `C:\Users\<ユーザー名>\.copilot` と、WSL の CLI が見る `~/.copilot` が**別物**なので、どちらを dotfiles にするかを決めて、その側のセッションで実行する

```bash
cd ~/github-copilot-cloud-dotfiles-sync-demo
git status --short          # 何も出ない（きれい）
git log --oneline           # chore: add demo baseline
npm test                    # 5 件、すべて pass
```

---

## パート 1：dotfiles リポジトリを作って push する（約3分）【V1】

スクリプトで、private の `srohoman-bot/dotfiles-demo` を作って、サンプルを push します（記事の「方法 B」と同じ内容です）。

```bash
cd ~/Qiita-github/github-copilot-cloud-dotfiles-sync/scripts
./create-dotfiles-repo.sh --dry-run   # 任意。一時ディレクトリで、コミットまでを試す
./create-dotfiles-repo.sh             # 作成して push（ローカルは ~/dotfiles-demo）
```

`--dry-run` の出力で、commit されるのが `.copilot/` の3ファイルと `README.md` だけであることを確認してから、本番を実行します。

1. 📸 **`demo-01-dotfiles-repo-tree.png`**：GitHub で `srohoman-bot/dotfiles-demo` のルートを開いた画面（`.copilot` と `README.md`）
2. 予備：`.copilot` を開いた中身

**確かめたいこと**

- [ ] スクリプトが通って、push できたか（**V1**）
- [ ] 作ったリポジトリは private か（記事の「結果」に書く）

> **方法 A（公式のプロンプト）も試す場合**：Copilot app や CLI で、記事のプロンプトを貼る。`~/.copilot` から何をコピーしようとするか、**承認の前に何が見えるか**を観察すると、記事の「方法 A」の説明に、一言足せます（任意）。**承認するときは、中身を必ず確認する**（自分の `~/.copilot` には、設定や DB があります）。すでにスクリプトで `dotfiles-demo` を作ったあとなら、別の名前のリポジトリを使うか、試さなくて構いません

---

## パート 2：同期をオンにする（約5分）【V1】

1. [Copilot in the cloud の設定](https://github.com/settings/copilot/coding_agent) を開く
2. **ページの一番下**の **Sync your Copilot customizations** にある、**Sync customizations to cloud sessions** のチェックボックスをオンにする（2026-12-19 に、実際の画面で確認した表記。changelog の「Sync your customizations to the cloud」とは違う）
   - 上のほうの **Your repositories > Repository access（All repositories）は、別の設定**です。Copilot cloud agent を使えるリポジトリの範囲なので、**変えない**（`dotfiles-demo` に絞ると、題材のリポジトリでクラウドセッションが始められなくなる）
   - チェックを入れると、**dotfiles のリポジトリを選ぶ欄**が出るはずです。出たら `srohoman-bot/dotfiles-demo` を選ぶ。**出ない場合**は、[Codespaces の設定](https://github.com/settings/codespaces) の Dotfiles にある、リポジトリの選択を見る（Docs：どちらも同じ選択を共有）
3. 📸 **`demo-02-cloud-settings-dotfiles.png`**：オンにして、`dotfiles-demo` が選ばれた**直後**。画面の下の **Sync your Copilot customizations** の部分を撮る。**ドロップダウンは閉じた状態**で撮る
4. [Codespaces の設定](https://github.com/settings/codespaces) の Dotfiles を開いて、**同じリポジトリが選ばれているか**を見る（共有されているかの確認。画像は撮らなくてよい）

**確かめたいこと（記事の `【要実機確認 V1：…】` を埋める）**

- [x] 設定画面の**項目名と場所**：ページ下の **Sync your Copilot customizations > Sync customizations to cloud sessions**（チェックボックス）。説明は「Use the skills, custom agents and custom instructions in your local `.copilot` folder in Copilot cloud sessions and Codespaces.」。**元の状態は、オフ**
- [ ] チェックを入れたあと、**リポジトリを選ぶ欄**がどこに、どんな形で出たか（出なければ、Codespaces の設定で選ぶ形か）
- [ ] Codespaces の設定にも、同じリポジトリが反映されたか（Docs：共有）
- [ ] オンにしたときに、**警告や確認**が出たか（出たなら、記事に1行足す）

---

## パート 3：Customize で確認する（約3分）【V2】

1. [Customize ページ](https://github.com/copilot/customize?tab=installed) を開く（再読み込みする）
2. **Installed** タブで、`repo-tour`（skill）と `readonly-explainer`（agent）を探す
3. 📸 **`demo-03-customize-installed.png`**：2つが並んだ画面

**確かめたいこと（V2）**

- [ ] 2つとも出たか。**どのセクション**に、**どんな表示**（名前・説明・出どころの表示）で出たか
- [ ] `copilot-instructions.md`（個人用の instructions）は、このページに出るか。出ないなら「出ない」と記事に書く（Docs では「skills と custom agents が出る」とだけある）
- [ ] 同期してから、**反映まで何秒かかったか**（すぐ出なければ、再読み込みして、記録する）

---

## パート 4：クラウドセッションで使う（約10分）【V3・V4】

### 4-1. エージェントピッカーを見る

1. github.com で、検証用リポジトリ **`srohoman-bot/github-copilot-cloud-dotfiles-sync-demo`** を対象に、**新しいクラウドセッション**を始める
2. **Environment は Cloud**（Actions ではない）を選ぶ
3. エージェントピッカーを開く
4. 📸 **`demo-04-agent-picker.png`**：ピッカーを開いた状態（`readonly-explainer` が見える。Environment も一緒に）

**確かめたいこと（V3）**

- [ ] `readonly-explainer` が、ピッカーに出たか
- [ ] Environment の選択肢は、どこにあったか（記事の「Environment は Cloud」の書き方が合っているか）

### 4-2. skill と instructions を見る

ピッカーでは何も選ばず、次を送る。

```text
repo-tour skill を使って、このリポジトリの構成を説明して。
```

- 📸 **`demo-05-skill-result.png`**：返答。**1行目の 🧳** と **最後の「（skill: repo-tour）」**

**確かめたいこと（V4）**

- [ ] 返答の1行目に 🧳 が付いたか（個人用の instructions が効いている）
- [ ] 最後に「（skill: repo-tour）」が出たか（skill が使われた）
- [ ] 5行以内の形式（目的・構成・動かし方・気になった点）になっているか

### 4-3. custom agent を見る

新しいセッションで、ピッカーから **`readonly-explainer`** を選んで、次を送る。

```text
api/ ディレクトリの役割を説明して。ファイルは変更しないで。
```

- 📸 **`demo-06-agent-result.png`**：返答。**最後の「（agent: readonly-explainer）」**

**確かめたいこと（V4）**

- [ ] 最後に「（agent: readonly-explainer）」が出たか
- [ ] ファイルの編集やコマンドの実行を、**しようとしなかったか**（`tools: ["read", "search"]` の効き。実行しようとしたなら、記事に書く）
- [ ] 🧳 も付いたか（agent を選んでも、個人用の instructions が効くか）

---

## パート 5：サンドボックスの中を見る（約3分）【V5】

クラウドセッションの**ターミナル**（前回の記事で書いた機能）を開いて、実行する。

```bash
ls -la ~
ls -R ~/.copilot
```

- 📸 **`demo-07-sandbox-home.png`**：2つのコマンドの結果

**確かめたいこと（V5）**

- [ ] `~/README.md` があるか（**リポジトリ全体がコピーされている**証拠。Docs の「`.copilot` だけではない」）
- [ ] `~/.copilot` の下に、`copilot-instructions.md`・`skills/repo-tour/SKILL.md`・`agents/readonly-explainer.agent.md` があるか
- [ ] **symlink ではなく、コピー**か（`ls -la` の表示で、`->` が付いていないか。Codespaces は symlink）
- [ ] `.git` ディレクトリは入っているか（記事に書く価値があれば）

---

## パート 6：更新が届くタイミング（約5分）【V6】

1. セッションを**動かしたまま**、スクリプトで、dotfiles の skill の最後に1行を足して push する

   ```bash
   cd ~/Qiita-github/github-copilot-cloud-dotfiles-sync/scripts
   ./update-skill.sh     # 「5. 最後に「（updated）」と書く」を足して push
   ```

2. **動いているセッション**で、もう一度 `repo-tour` を頼む → 「（updated）」は出るか
3. セッションを**停止して、再開**する → もう一度頼む → 出るか
4. **新しいセッション**を始めて、もう一度頼む → 出るか
5. 📸 **`demo-08-update-resume.png`**：再開したあとに、「（updated）」が出た返答（出ない場合は、出なかった返答）

**確かめたいこと（V6）**

- [ ] 動いているセッションには、**反映されない**か（Docs の記載どおりか）
- [ ] 再開したら、反映されたか
- [ ] 新しいセッションでは、反映されたか
- [ ] Customize の Installed の表示は、push のあと、いつ変わったか

---

## パート 7：Actions では効かない（約5分）【V7】

Actions のセッションを作る方法は2つあります。**A が使えれば A、使えなければ B** で試します。

**A. Environment で Actions を選ぶ**

1. Environment に **Actions** を選べる画面で、検証用リポジトリのセッションを始める（Docs：選べる場面では Cloud が既定）
2. 同じ依頼を送る

   ```text
   repo-tour skill を使って、このリポジトリの構成を説明して。
   ```

**B. Issue を Copilot に assign する**（Docs：Issue の assign と、PR での `@copilot` は、Actions で動く）

1. 検証用リポジトリの [Issue #1](https://github.com/srohoman-bot/github-copilot-cloud-dotfiles-sync-demo/issues/1) を、**Copilot に assign** する
2. Copilot が PR を作ったら、PR に次のコメントを書く

   ```text
   @copilot repo-tour skill を使って、このリポジトリの構成を説明して。ファイルは変更しないで。
   ```

3. Copilot の PR の説明と、コメントの返答を見る

📸 **`demo-09-actions-no-effect.png`**：返答。🧳 も、「（skill: repo-tour）」も出ていない状態。A なら Environment の表示、B なら Actions で動いていると分かる画面（PR のタイムライン）も、一緒に写す

**確かめたいこと（V7）**

- [x] 🧳 と印が**付かなかった**か → **付かなかった**（2026-12-19 01:20、方法 A で確認。返答の1行目に 🧳 なし、`（skill: repo-tour）` もなし）。B の場合は、PR の説明にも 🧳 が付いていないかを見る
- [ ] Actions を選べる画面は、どこか（github.com のどの入口か。Environment の選択肢の名前も）。選べなければ、A は「無かった」と記事に書いて、B で書き換える
- [x] Actions のセッションに、`repo-tour` の skill そのものが**見えていない**か → **見えていなかった**。エージェントが「repo-tour skill はこの環境では利用できませんでした。利用可能な skill の一覧になく、リポジトリ内にも見つかりません」と答え、最後に「実際に使いたい場合は、dotfiles 側の `.copilot` が同期されたセッションで試してください」と書いた
- [x] 使った方法は A か B か → **A**（Environment で Actions を選んだ）
- [ ] **対照の確認**：同期をオンにした **Cloud** のセッション（パート 4）で、🧳 と `（skill: repo-tour）` が出ているか。出ていなければ、この結果は「Actions だから効かない」とは言えない（同期が効いていないだけかもしれない）

**パート 7 A の観察メモ（記事に使える）**

- Actions のセッションだと分かる表示：「Setting up environment」で、リポジトリの clone のあと、`runtime-tools`・`github-mcp-server`・`playwright` の MCP サーバーが起動している
- 所要時間 1分9秒、**14 AI credits**（返答の右下の表示）
- 返答は、skill を使わず、コードを直接読んで構成を説明した（概要・構成・データの流れ）。内容は、リポジトリの実際のファイルと合っていた

> Actions のセッションは、**Actions の分と、Copilot の利用分を消費**します。1回だけ試して、すぐ終わらせる。**B のあとは、Copilot が作った PR を閉じて、ブランチを消し、Issue #1 の assign を外す**（パート 9）

---

## パート 8：モジュール型の instructions（約3分）【V8】

`.copilot/instructions/` に置いた `*.instructions.md` が、クラウドに届くかを試す。

1. スクリプトで、dotfiles に `canary.instructions.md` を足して push する

   ```bash
   cd ~/Qiita-github/github-copilot-cloud-dotfiles-sync/scripts
   ./add-canary-instructions.sh     # .copilot/instructions/canary.instructions.md を足して push
   ```

2. **新しいセッション**を始めて、何か1つ質問する（例：「このリポジトリの README の1行目を教えて」）
3. 返答の最後に「（instructions: canary）」が付くかを見る

**確かめたいこと（V8）**

- [ ] 付いたか。付いたなら、記事に「モジュール型も届いた」と書く。付かなければ、「Docs のとおり、`copilot-instructions.md` だけ」と書く
- [ ] 画像は撮らない（文章で足りる）

---

## パート 9：後片付け

- [ ] [Copilot in the cloud の設定](https://github.com/settings/copilot/coding_agent) と [Codespaces の設定](https://github.com/settings/codespaces) の dotfiles を、**パート 0-2 で控えた元の状態**に戻す（**先にこれ**。リポジトリを消してから戻すと、存在しないリポジトリが選ばれたままになる）
- [ ] パート 7 の B をやったなら、**Copilot が作った PR を閉じて、ブランチを消し、Issue #1 の assign を外す**（Issue は、また使うなら open のままでよい）
- [ ] 使ったセッションを、必要なら削除する（サンドボックスには、スナップショットの保存料金がかかる。Docs の Billing の Storage）
- [ ] 記事を公開するまでは、`dotfiles-demo` を**残して**おく（撮り直しに使える。最初の状態に戻したいときは `./scripts/reset-dotfiles-demo.sh`）
- [ ] 公開が終わったら、`dotfiles-demo` を削除する。**今の `gh` のトークンには、削除の権限（`delete_repo`）がありません**。次のどちらかで消す
  - `gh auth refresh -h github.com -s delete_repo`（ブラウザで承認）のあと、`gh repo delete srohoman-bot/dotfiles-demo --yes`
  - GitHub のリポジトリ設定の Danger Zone から、削除する
- [ ] ローカルの `~/dotfiles-demo` も消す
- [ ] `images/_original/` に、元のスクリーンショットが残っているのを確認する（git の対象外）

## 記事に反映する

**V1〜V4・V7・V8 は、記事に反映済み**です（`【】` は 0 件）。残りは、V5 と V6 の確認結果を入れることだけです（上の「残り」に、直す場所を書きました）。

1. V5 の結果を、記事の「⑤」の最後の段落に反映する。**結果が Docs と違ったら、「リポジトリ全体のコピー」という説明を直す**（冒頭の注意書き・TL;DR の表・「仕組み」・「注意点」・「まとめ」）
2. V6 の結果を、「更新が届くタイミング」の節として足す（やらないなら、今のまま）
3. 確認コマンド：`grep -n "【" article-qiita.md` が、**0 件**であること

## 公開の手順

- [x] `grep -n "【" article-qiita.md` が 0 件（2026-12-19 時点）
- [ ] **前回（17日目）の記事の URL**：「関連する自分の記事」の `REPLACE_WITH_DAY17_ID` を、公開済みの記事の ID に書き換える（未公開なら、先に公開するか、その行を外す）
- [ ] **アドカレの日付**：この記事は「18日目」と書いてあります。`github-copilot-app-mcp-apps/article-qiita.md` も冒頭に「Day18」と書いていて（本文は17日目）、`github-copilot-cloud-sandbox-workbench/article-qiita.md` が17日目なので、**3本の番号が重ならないか**を確認する
- [ ] **宣伝セクション**：12/21 のイベントが終わっていたら外して、次の開催予定に差し替える。Reactor のイベントは英語で、日本時間では 1/21 の午前2:00 から。connpass と Reactor のページで、日時を再確認する
- [ ] 画像を GitHub に push して、raw URL が開けるか確認する（`curl -sI <URL> | head -1` が `200`）
- [ ] frontmatter の `ignorePublish` を `false` にする
- [ ] 公開後、記事の URL を、次の記事の「関連する自分の記事」に使う
