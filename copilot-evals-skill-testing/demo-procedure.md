# デモ手順書：Copilot Evals で commit-message スキルを採点する

記事 [article-qiita.md](./article-qiita.md) に入れるスクリーンショット 9 枚の一覧と、撮り直すときの手順です。**2026-12-24 に 9 枚とも用意済みです。**

- 所要時間の目安: **約 20 分**
- 作業場所: **VS Code（1.138.0 以上）で `~/Qiita-github` を開く**。サブフォルダではなくリポジトリの直下を開いてください（eval が `.github/skills/` を参照するため）
- 画像の保存先: `copilot-evals-skill-testing/images/`（原本は `images/_original/`。Git の対象外）
- クレジット: **パート 4 だけが消費します**（実際の 3 回では、1 回の推定が $0.0055〜0.0084）
- 生成 AI の解説図（`img-00`〜`img-03`）は撮影不要です

## 撮影する画像の一覧

| ファイル名 | 撮るもの | 記事の場所 | クレジット |
| ---------- | -------- | ---------- | ---------- |
| `demo-01-extension.png` | 拡張機能の詳細ページ | 準備（WSL の場合） | なし |
| `demo-setup-runner.png` | `Set up test runner` の画面 | 準備（WSL の場合） | なし |
| `demo-02-evals-view.png` | Evals ビューの Project evals | 準備（WSL の場合） | なし |
| `demo-03-approval.png` | 実行前の承認確認 | 準備（WSL の場合） | なし（撮るだけなら） |
| `demo-04-fail.png` | 狭い正規表現が FAIL になる出力 | 次の実行 | なし |
| `demo-05-pass.png` | 3 ケース合格の結果 | 合格した回も、中身を読む | **あり** |
| `demo-06-pass-detail.png` | 合格したメッセージの詳細 | 合格した回も、中身を読む | なし（同じ結果を開く） |
| `demo-07-ask-passed.png` | 合格した回の聞き返し（詳細画面の切り抜き） | 3 回走らせたら、2 回は FAIL | なし（同じ結果を開く） |
| `demo-08-vscode-fail.png` | FAIL した回の結果（時計アイコンの Previous runs から開く） | 3 回走らせたら、2 回は FAIL | なし |

## 撮り方の共通ルール

- ズームを上げて（Ctrl + `+` を 1〜2 回）、文字が読める大きさにする
- アカウントのアイコン、メールアドレス、通知、無関係な拡張機能の名前は写さない
- ホームディレクトリのユーザー名が入ったパスは、切り抜くか塗りつぶす
- `.env` は開かない

## パート 1：拡張機能を入れる

1. 拡張機能ビュー（Ctrl+Shift+X）で `GitHub Copilot Evals` を検索する
2. 発行元が **GitHub**、ID が `GitHub.copilot-evals` であることを確認して、インストールする
3. 詳細ページを開く

📸 **拡張機能の名前、発行元、バージョンが見えたら撮る** → `demo-01-extension.png`

## パート 2：実行環境を設定して Evals ビューを開く

1. ターミナルで Vally を入れる（WSL では自動検出が働かないので、次の手順で場所を指定します）

   ```bash
   npm install -g @microsoft/vally-cli@0.23.0
   echo "$(command -v node)"
   echo "$(npm root -g)/@microsoft/vally-cli"
   ```

2. コマンドパレット（Ctrl+Shift+P）で `GitHub Copilot Evals: Set up test runner` を実行する

📸 **「not detected」と Advanced が見えたら撮る** → `demo-setup-runner.png`

3. **Advanced: Select executable or package...** → **Runtime executable** を選び、1 行目の `echo` に出た `node` のパスを指定する
4. もう一度 **Advanced** → **Evaluation engine package or checkout folder** を選び、2 行目に出たフォルダを指定する
5. 確認ダイアログが出たら、パスを確かめて **Validate and use** を押す。反映されないときは、`Preferences: Open Remote Settings (JSON)` で `copilotEvals.nodePath` と `copilotEvals.evaluatorPath` に同じパスを書いて、ウィンドウを再読み込みする（実際に通ったのはこの方法）
6. アクティビティバーの **GitHub Copilot Evals** ビューを開く（安定版 0.24.41 では、コマンドパレットに `Open Evals Canvas` が出ませんでした）

📸 **Project evals に `commit-message` が並んだら撮る** → `demo-02-evals-view.png`

> 実行すると、Copilot CLI の場所も聞かれます（WSL で確認）。**Advanced: Select full Copilot CLI executable...** を選び、ラッパーではなくネイティブの実行ファイルを指定します。ARM64 の場合は `$(npm root -g)/@github/copilot/node_modules/@github/copilot-linux-arm64/copilot` です。

## パート 3：承認画面を撮る

1. **Project evals** の `commit-message` にある `▶` を押す
2. 承認の確認が出たら、**まだ許可しない**

📸 **実行内容、コストの説明、選択肢（Allow once）が見えたら撮る** → `demo-03-approval.png`

撮ったら、そのまま次のパートで **Allow once** を選びます。

> 初回は、承認のあとに GitHub のサインインを求められ、`account or bounded execution scope changed before launch` で実行が始まらないことがあります。サインイン後にもう一度 `▶` を押して、承認し直してください。

## パート 4：実行して結果を撮る（クレジット消費あり）

1. **Allow once** を選んで実行する
2. 終わるまで待つ（実際の 3 回では、1 回が 1 分弱でした）
3. 結果を開き、合否の件数が出た画面にする

📸 **合否の件数が見えたら撮る** → `demo-05-pass.png`

4. **Passed checks** を開き、`feat-with-breaking-change` の **What happened** を表示する

📸 **出力全体が見えたら撮る** → `demo-06-pass-detail.png`

**期待**: 結果は毎回変わります。2026-12-24 は、3 回のうち 1・2 回目が `asks-before-writing` で FAIL、3 回目が全部合格でした。合格した回だけを載せないようにします。

## パート 5：FAIL を再現する（クレジット消費なし）

記事の正規表現の FAIL は、保存した実行結果を採点し直すと再現できます。VS Code のターミナルで実行します。

```bash
cd ~/Qiita-github/copilot-evals-skill-testing
clear
cat evals/ask-first-narrow.eval.yaml | sed -n '/graders:/,$p'
DO_NOT_TRACK=1 npx -y @microsoft/vally-cli@0.23.0 grade \
  --eval-spec evals/ask-first-narrow.eval.yaml < results/ask-first-fail.jsonl
```

**期待**（2026-12-24 に確認）:

```text
❌ asks-before-writing | FAILED (2/3 graders passed, 1 failed)
  ✗ [asks-a-question] Output does not match pattern /[?？]|教えてください/
```

📸 **正規表現と FAIL の行が両方見えたら撮る** → `demo-04-fail.png`

エージェントの返答も同じ画面に入れたいときは、先に次を実行します。

```bash
python3 -c 'import json; [print(r["trajectory"]["output"]) for r in map(json.loads, open("results/ask-first-fail.jsonl")) if r["type"]=="trial-result"]'
```

`results/ask-first-fail.jsonl` はこの PC にだけある実行記録です（`.gitignore` 済み）。ローカルのパスを含むので、中身をそのまま公開しないでください。

## 公開前のチェック

- [ ] `git status` で、`vally-results/`、`.copilot/evals/`、`images/_original/` がコミット対象に入っていないか確認する
- [ ] 画像を含めて GitHub に push してから公開する（記事の画像は raw URL を参照しています）
