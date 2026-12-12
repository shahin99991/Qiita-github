---
title: Actions ログの Secret scanning が GA！マスキングとの違いと、アラートが出たときの初動
tags:
  - GitHub
  - GitHubActions
  - Security
  - SecretScanning
  - GitHubAdvancedSecurity
private: false
updated_at: '2026-12-12T23:28:33+09:00'
id: 8a37b7d038e5a888cca7
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ12日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の12日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
また、年内に X のフォロワー 1,500 人を目指しています！よければ [@code_shahin](https://x.com/code_shahin) のフォローもお願いします。
:::

2026年12月8日、**GitHub Actions のワークフローログを対象にした Secret scanning のアラートが GA** になりました。

> Secret scanning alerts for GitHub Actions workflow logs are now generally available. They flag supported secrets exposed in workflow logs, in addition to the masking that Actions already applies.
>
> （出典: [Secret scanning for GitHub Actions workflow logs is generally available（GitHub Changelog）](https://github.blog/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/)）

最初にこの changelog を読んだとき、「Actions って、もうログのシークレットを `***` にしてくれてるよね？ 何が増えたの？」と思いました。ここを整理しないまま使うと、**「アラートが出た＝ログから消えた」と勘違い**しやすそうです。

この記事では、Actions の既存のマスキングとの違い、有効化の方法、アラートが出たときの動き方を、公式の changelog・docs と海外の解説をもとにまとめます。

![Actions のログは、実行中のマスキングと、実行後の Secret scanning の2段階で守られる図（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/img-01-two-layers.png)

**対象**: GitHub Enterprise Cloud で、GitHub Secret Protection または GitHub Advanced Security を使っている場合。有効化できるのは Enterprise のオーナーです。

## 何が GA になった？

ポイントは、次の5つです。

| 項目 | 内容 |
| ---- | ---- |
| いつスキャンする？ | ワークフローの実行が**完了したあと** |
| 何を見つける？ | サポート対象のプロバイダーの**シークレットのパターン** |
| どこで見る？ | リポジトリの Secret scanning のアラート一覧。`location:actions-logs` で絞り込み |
| 過去のログは？ | **対象外**。有効化したあとに完了した実行だけ |
| アラートの上限は？ | private / internal リポジトリでは、1ワークフローあたり**シークレットの種類ごとに10件**（クローズ済みも数える）。public には上限なし |

対象外のものも、はっきり書かれています。**汎用パターン、カスタムパターン、AI で検出するシークレットは、ログのスキャンには含まれません**。

そして一番大事なのが、この1文です。

> Alerts don't remove credentials from logs, so rotate the credential and check other runs of the same workflow for additional exposures.

アラートは、ログから認証情報を消してくれません。**消えるのではなく、気づけるようになる**機能です。

## 既存のマスキングとは、何が違う？

Actions のマスキングは新機能ではありません。changelog にも「Actions masking isn't new and applies to everyone」とあって、Secret Protection や Advanced Security の有無に関係なく、全員に効いています。

| | Actions のマスキング | Secret scanning（ログ） |
| --- | --- | --- |
| タイミング | ログを**保存する前**（ランナー上） | 実行が**完了したあと** |
| 動作 | 値を `***` に置き換える | アラートを作る |
| 対象 | Secret、`GITHUB_TOKEN`、`::add-mask::` の値、認識できる認証情報の形式 | サポート対象のプロバイダーのパターン |
| ログの中身 | 書き換わる | **変わらない** |
| 使える人 | 全員 | Enterprise Cloud ＋ Secret Protection / Advanced Security |

マスキングで置き換えられた値は、ログに平文で残りません。changelog には、「Masked values don't create alerts; supported provider secrets that stay visible can.」とあります。つまり、**マスキングで隠れたものはアラートにならず、隠れずに残ったものが、アラートになる**わけです。

マスキングの対象として、changelog には次のような例が載っていました。

| プロバイダー | Actions がすでにマスクする例 |
| --- | --- |
| GitHub | 40文字のクラシック PAT、93文字の fine-grained PAT |
| Azure | 識別できる Storage / Cosmos DB のキー |
| npm | `npm_` で始まるトークン（36文字のサフィックス） |
| NuGet | `oy2` で始まる API キー |

docs の「Secrets reference」には、さらに JWT、HTTP の Bearer トークンヘッダー、データベースの接続文字列なども並んでいます。

## それでも、すり抜ける値がある

docs には、マスキングについてこう書かれています。

> Because there are multiple ways a secret value can be transformed, automatic redaction is not guaranteed.
>
> （出典: [Secure use reference（GitHub Docs）](https://docs.github.com/en/actions/reference/security/secure-use)）

マスキングは、ランナーが「これはシークレットだ」と知っている値を、**ログのテキストの中から探して置き換える**仕組みです。だから、ランナーが知らない形になった値は、そのまま出ます。AWS Builder Center の解説では、実際に起きやすい形が4つ挙げられていました。

| すり抜ける形 | 例 |
| --- | --- |
| 加工した値 | Secret から作った Basic 認証ヘッダー、署名した JWT |
| 構造化された出力 | `aws sts assume-role` の JSON 出力に入った一時キー |
| デバッグ出力 | `set -x` で、変数が展開されたコマンドの行 |
| エラーメッセージ | リクエストのヘッダーごと出力する HTTP クライアントの例外 |

（出典: [Secrets in GitHub Actions logs: find and prevent leaks（AWS Builder Center, 2026-11-13）](https://builder.aws.com/content/3M3cZHtghA7BymHTyfBJ7s5yaO8/secrets-in-github-actions-logs-find-and-prevent-leaks)）

「誰も `echo $PASSWORD` なんて書かない。実際は、こういう経路で漏れる」という整理が、すごく腑に落ちました。docs の対策も同じ方向です。

- 加工したり生成したりした値は、`::add-mask::` で**自分で登録する**
- JSON・XML・YAML のようなまとまりを、1つのシークレットにしない。値ごとに分ける
- エラーになる入力でも一度テストして、ログを目で見る

### 実際に起きた例：tj-actions/changed-files

ログ経由の漏洩では、2025年3月の `tj-actions/changed-files` のインシデント（CVE-2025-30066）が有名です。GitHub Advisory には、悪意のあるコードが**ランナーのメモリからシークレットを取り出して、Actions のログに出力した**と書かれています。出力は base64 でエンコードされていて、Wiz は「二重エンコード」と説明していました。影響があったのは2025年3月14〜15日で、23,000以上のリポジトリが参照していたそうです。

- [GHSA-mrrh-fwg8-r2c3（GitHub Advisory Database）](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3)
- [Wiz のブログ](https://www.wiz.io/blog/github-action-tj-actions-changed-files-supply-chain-attack-cve-2025-30066)

ただ、これは**変換されたログは、パターンを探す Secret scanning でも拾えるとは限らない**例でもあります。ログのスキャンは、保険のひとつです。万能ではなさそうです。

## 有効化する

docs によると、この機能は**デフォルトでオフ**で、Enterprise のオーナーが次の手順で有効にします。

1. Enterprise の上のメニューから **Policies** を開く
2. 左のメニューの **Advanced Security** を選ぶ
3. Secret Protection セクションの「Secret scanning for Actions workflow logs」の **All repositories** を **Enabled** にする

私の Enterprise でも、最初は **Disabled** でした。ドロップダウンを開くと、「Enabled（Workflow logs are scanned for secrets.）」と「Disabled（Workflow logs are not scanned for secrets.）」が選べます。

![Policies > Advanced Security で、Secret scanning for Actions workflow logs のドロップダウンを開いた画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-01-policy-dropdown.png)

Enabled を選ぶと、「Policy changes saved.」と出て、設定が保存されました。

![Policy changes saved. と出て、All repositories: Enabled になった画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-02-policy-enabled.png)

:::note warn
Enabled にすると、**Enterprise の中の、Secret scanning が有効なすべてのリポジトリ**が対象になります。1つのリポジトリだけ、という指定はできません。
:::

ポリシーは、Secret scanning が有効なリポジトリにだけ効きます。public リポジトリ向けの無料の Secret scanning には、ワークフローログのスキャンは含まれません。

## 試してみる

ダミーの値を出すワークフローを作って、マスキングとアラートの違いを見てみます。

:::note warn
**本物の認証情報は、絶対に使わないでください。** ダミーは、ワークフローの中で組み立てます（リポジトリのファイルにそのまま書くと、コードのスキャンにも引っかかります）。試すリポジトリは、private にしてください。
:::

```yaml:.github/workflows/log-leak-demo.yml
name: log-leak-demo
on: workflow_dispatch

permissions:
  contents: read

jobs:
  demo:
    runs-on: ubuntu-latest
    steps:
      - name: 1. Secret をそのまま出す
        env:
          DEMO_SECRET: ${{ secrets.DEMO_SECRET }}
        run: echo "DEMO_SECRET=$DEMO_SECRET"

      - name: 2. add-mask した値を出す
        run: |
          value="my-private-value-$RANDOM"
          echo "::add-mask::$value"
          echo "value=$value"

      - name: 3. 加工した Secret を出す
        env:
          DEMO_SECRET: ${{ secrets.DEMO_SECRET }}
        run: echo "reversed=$(printf '%s' "$DEMO_SECRET" | rev)"

      - name: 4. 形式だけ本物っぽいダミーを出す
        run: |
          dummy="$(printf '%s%s' 'sk_live_' "$(head -c 200 /dev/urandom | tr -dc 'A-Za-z0-9' | head -c 24)")"
          echo "dummy=$dummy"
```

`DEMO_SECRET` には、`demo-secret-value-12345` のような、適当な文字列を Secret として登録しておきます。4つ目のステップは、Stripe の API キーに似た形のダミーを、実行時に組み立てて出力します。ログの見出しに表示される `run` のスクリプトには、組み立て後の値が出ません。どのパターンで検出されるかは、[Supported secret scanning patterns](https://docs.github.com/code-security/reference/secret-security/supported-secret-scanning-patterns#supported-provider-patterns) で確認してください。

検証用の private リポジトリで、**Run workflow** から手動で実行しました。見たいのは、次の4点です。

| ステップ | ログでの見え方 | アラート |
| --- | --- | --- |
| 1. Secret をそのまま | `***` | なし |
| 2. `add-mask` した値 | `***` | なし |
| 3. 加工（逆順）した Secret | **平文で出る** | なし（パターンに合わないため） |
| 4. ダミーの Stripe 形式 | **平文で出る** | **あり** |

結果は、予想どおりでした。ステップ1と2は `***` に置き換わって、ステップ3と4は、値がそのまま出ています。

![実行ログ。ステップ1・2は *** になり、ステップ3・4は値がそのまま出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-03-run-log.png)

ちなみに、ステップ1の見出しの `env:` にも、`DEMO_SECRET: ***` と出ています。環境変数として渡した Secret も、同じように隠れていました。

アラートは、実行が完了した**約1秒後**に、作られていました（API で、作成時刻を確認しました）。見るのは、リポジトリの **Security and quality** タブの **Secret scanning** の **Default** です。一覧には、「Detected secret in action log .github/workflows/log-leak-demo.yml」と出ました。検索欄に `location:actions-logs` を入れると、ログで検出されたアラートだけに絞り込めます（下の画面は、2回実行したあとで、アラートが2件あります）。

![Secret scanning のアラート一覧。is:open location:actions-logs で絞り込んで、Stripe API Key のアラートが2件出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-04-alert-list.png)

アラートを開くと、こうなります。

![アラートの詳細。Secret、Validity、対応の手順、Detected in 1 location に Action log が表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-05-alert-detail.png)

- **検出された値**が、そのまま表示される（今回はダミー）。docs にある「ログの中身のプレビューは出ない」とは別の話で、値そのものは見えます
- **Validity は Unknown** で、**Verify secret** ボタンから確認できる
- **GitHub が出す、5つの手順**が並ぶ（ローテーション、プロバイダー側での失効、セキュリティログの確認、ワークフローの実行経路の見直し、「失効済み」としてクローズ）
- **Detected in 1 location** に、「Action log」と、ワークフローのファイル（`log-leak-demo.yml`）が出る。クリックすると、該当のログに飛べる

同じ値が複数の実行やジョブに出ていた場合は、docs の説明では、1つのアラートに、場所が複数まとまります。私のワークフローは、実行ごとにダミーがランダムに変わるので、**2回目の実行では、別のアラート（#2）**になりました。

## アラートが出たら、この順番で動く

![アラートが出たときの初動の順番。ローテーション、他の実行の確認、ログの削除、原因の修正](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/img-02-response-flow.png)

**① ローテーション**が最優先です。docs にも、アラートを受け取ったら、ただちに認証情報をローテーションするよう書かれています。ログを消しても、漏れた値が有効なままでは意味がありません。AWS Builder Center の解説にも、「rotate first, delete the log afterwards」とありました。

**② 他の実行を確認**します。changelog が「同じワークフローの他の実行も確認して」と言っているのは、同じ原因で、ほかの実行にも出ている可能性があるからです。`gh` で、その手伝いができます。

```bash
# 同じワークフローの、最近の実行を一覧にする
gh run list --workflow log-leak-demo.yml --limit 50 --json databaseId,createdAt,conclusion

# 1つの実行のログに、漏れた値が何行あるか数える（値そのものは画面に出さない）
gh run view <RUN_ID> --log | grep -cE "sk_live_[A-Za-z0-9]{24}"
```

ここは、1回ハマりました。最初は `grep -c "sk_live_"` と書いていたんですが、結果が **3** になりました。ステップ4の `run` のスクリプトも、ログに `'sk_live_'` として出力されるからです。実際に漏れたのは1行だけなので、**値の全体にマッチする正規表現**で数えると、`1` になりました。

**③ ログを削除**します。docs では、Web の画面か、API で削除できます。Web の画面では、実行の `…` メニューから **Delete all logs** を選びます。

![実行の … メニューに、Create status badge と Delete all logs が並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-06-delete-all-logs-menu.png)

「Are you sure you want to delete all logs for this run?」と確認されて、OK を押すと、「Logs deleted successfully.」と出ました。

![Logs deleted successfully. と出た、実行のサマリー画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-07-logs-deleted-banner.png)

ジョブの画面を開くと、ステップは並んでいますが、ログの中身は、もう読めませんでした。

![ログを削除したあとのジョブの画面。ステップは並んでいるが、ログは表示されない](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-09-run-after-log-delete.png)

それでも、**アラートは `open` のまま残りました**。場所の欄にも、「Action log」が残っています。プレビュー時の changelog にあった「alerts remain available even after the logs are deleted」のとおりです。

![ログを削除したあとも、Stripe API Key のアラートが Open のまま残っている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/github-actions-log-secret-scanning-ga/images/demo-08-alert-after-log-delete.png)

API でも削除できます。

```bash
gh api -X DELETE repos/<OWNER>/<REPO>/actions/runs/<RUN_ID>/logs
```

2回目の実行（アラート #2）で試すと、`204 No Content` が返ってきて、そのあとのログの取得は `404` になりました。こちらも、アラートは `open` のままでした。

ちなみに、削除した直後でも、`gh run view <RUN_ID> --log` は、まだログを表示しました。`gh` が、取得したログを**手元にキャッシュ**していたからです（Linux では `~/.cache/gh/` の `run-log-<RUN_ID>-….zip`）。キャッシュを消すか、別の環境で開くと、`log not found` になりました。**漏れた値が、自分の PC に残る**ので、ローテーションが先、というのは、ここでも効いてきます。

**④ 原因を直す**のが最後です。ログに出た経路を特定して、`::add-mask::` の登録や、`set -x` の削除、エラー出力の見直しをします。

## 使う前の注意点

- **有効化する前のログは対象外**です。すでに漏れているものは、アラートになりません
- Enterprise Cloud ＋ Secret Protection / Advanced Security が必要で、**無料の public リポジトリ向け Secret scanning には含まれません**
- private / internal では、**1ワークフローあたり、シークレットの種類ごとに10件まで**です。クローズしたアラートも数えます。同じワークフローが毎回同じ値を出すと、上限にすぐ届きそうです
- プレビュー期間中は、changelog に「ログのアラートは**通知が出ない**」と書かれていました。GA 後の通知の扱いは、GA の changelog には書かれていませんし、この記事の検証でも確認していません。アラート一覧を直接見る運用にするのが、安全です
- **マスキングの代わりにはなりません**。`::add-mask::` の登録も、OIDC のような、そもそも長期の認証情報を持たない構成も、引き続き必要です

## 海外の反応

GA から数日の時点で、Reddit や Hacker News、セキュリティ各社のブログには、この GA を直接取り上げた投稿を見つけられませんでした。見つけたのは、プレビュー（2026-11-09）の直後に出た、AWS Builder Center の解説記事です。

ここで印象的だったのは、「Enterprise の契約がない人は、何も変わらない」と書いたうえで、**ログを自分で確認する TypeScript のスキャナーを作る**構成にしていた点です。ログの検出が Enterprise 限定だからこそ、`::add-mask::` の登録と、OIDC への移行という「そもそも漏らさない」側の対策に、重心が置かれていました。

GitLab や CircleCI にも、ジョブログ上の値を `[MASKED]` などに置き換える機能があります。ただ、今回の検索では、**ログを事後にスキャンしてアラートを出す機能**は見つけられませんでした（「存在しない」と断定はできません）。

## まとめ

- **Actions ログの Secret scanning が GA**。実行完了後にログを見て、サポート対象のプロバイダーのシークレットがあれば、アラートを作る
- 既存のマスキングは、全員に効く「保存前の置き換え」。Secret scanning は、有効化した Enterprise だけの「事後の検知」で、ログは**書き換えない**
- 実際に動かすと、`Secret` と `add-mask` の値は `***` になり、**逆順にしただけの Secret は平文で出た**。ダミーの Stripe 形式の値には、実行完了の約1秒後にアラートが付いた
- アラートが出たら、①ローテーション ②他の実行の確認 ③ログの削除 ④原因の修正、の順。ログを消しても、**アラートは残る**
- 有効化は Enterprise のオーナーが行う。過去のログは対象外で、private / internal には10件の上限がある

私は今回のアップデートを、**「マスキングを置き換える機能」ではなく、「マスキングが外したときの、2枚目の網」**だと受け取りました。網が増えても、`::add-mask::` を書かなくていいわけではありません。逆順にしただけの Secret が、マスキングも、アラートも、すり抜けたからです。

まずは、private のテストリポジトリで、この記事の `log-leak-demo.yml` を動かして、ログとアラートが一致するか見てみるのがおすすめです。

## 参考

- [Secret scanning for GitHub Actions workflow logs is generally available（GitHub Changelog, 2026-12-08）](https://github.blog/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/)
- [Secret scanning detects secrets in GitHub Actions workflow logs（GitHub Changelog, 2026-11-09, public preview）](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/)
- [Secret scanning（GitHub Docs）](https://docs.github.com/en/enterprise-cloud@latest/code-security/concepts/secret-security/secret-scanning)
- [Enforcing policies for code security and analysis for your enterprise（GitHub Docs）](https://docs.github.com/en/enterprise-cloud@latest/admin/enforcing-policies/enforcing-policies-for-your-enterprise/enforcing-policies-for-code-security-and-analysis-for-your-enterprise)
- [Secrets reference（GitHub Docs）](https://docs.github.com/en/actions/reference/security/secrets)
- [Secure use reference（GitHub Docs）](https://docs.github.com/en/actions/reference/security/secure-use)
- [Workflow commands for GitHub Actions：Masking a value in a log（GitHub Docs）](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)
- [Using workflow run logs：Deleting logs（GitHub Docs）](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)
- [Secrets in GitHub Actions logs: find and prevent leaks（AWS Builder Center, 2026-11-13）](https://builder.aws.com/content/3M3cZHtghA7BymHTyfBJ7s5yaO8/secrets-in-github-actions-logs-find-and-prevent-leaks)
- [GHSA-mrrh-fwg8-r2c3：tj-actions/changed-files（GitHub Advisory Database）](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3)
- [Wiz：tj-actions/changed-files supply chain attack（CVE-2025-30066）](https://www.wiz.io/blog/github-action-tj-actions-changed-files-supply-chain-attack-cve-2025-30066)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを紹介させてください。参加無料です。

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot のモデル選びやコスパ、Metrics Viewer の進化、サポート業務での使い方など、10分 LT 2本と、25分のセッション2本をお届けします。初参加の方も、聞くだけの方も大歓迎です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 参加方法: connpass で申込後、参加者向け案内の Teams URL から参加
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

※ 内容やタイムテーブルは、変更になる場合があります。最新の情報は、connpass のページを確認してください。
