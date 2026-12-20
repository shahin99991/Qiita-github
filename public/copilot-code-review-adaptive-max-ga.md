---
title: Copilot code review が GA：Adaptive / Max の費用、30% オフ、1/14 の既定値変更、重大度フィルター
tags:
  - GitHubCopilot
  - GitHub
  - コードレビュー
  - pullrequest
  - 料金
private: false
updated_at: '2026-12-21T03:38:01+09:00'
id: 77113e4d4123c4375dba
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ20日目のロホマン シャヒンです！

この記事は、次の Advent Calendar 2026 の20日目です。

- [VS Code × GitHub Copilot × GitHub の DevOps Tips・最新アップデート検証 Advent Calendar 2026](https://qiita.com/advent-calendar/2026/vscode-copilot-github-devops)

12月15日、Copilot code review の **Adaptive** と **Max** が GA になりました。changelog には、こう書かれています。

> In this changelog, five features in Copilot Code Review including Adaptive review effort, Max review effort, and Secret Protection AI Scan, are now generally available. A new 30% off discount for automatic code reviews with Adaptive effort begins today until Dec 31.
>
> （出典: [Copilot code review: Max, Adaptive, security scans generally available, new 30% off discount（GitHub Changelog, 2026-12-15）](https://github.blog/changelog/2026-12-15-copilot-code-review-max-adaptive-security-scans-and-holiday-discount/)）

「GA になった」で読み終えそうなニュースですが、本文には**お金の話**が3つ入っています。Max は1回あたり平均 $10 が目安、Adaptive の自動レビューは12月末まで 30% オフ、そして1月14日からは、何も設定していないと既定の強度が Adaptive に変わります。

この記事では、次の3つに絞って整理します。

- 強度の4種類（Lite / Balanced / Max / Adaptive）と、費用の目安
- 30% オフの条件と、1/14 の既定値変更で影響を受けるケース
- 強度の上限と重大度フィルターを、どこで設定するか

同時に GA になったスキャン系の3機能（Secret Protection AI Scan / Dependency vulnerabilities / License compliance）は、この記事では扱いません。後ろの2つは、プレビュー時点の内容を [12/4 の記事](https://qiita.com/shahin0809/items/d1a3fba8476a46d1d013) に書きました。

:::note warn
この記事は、2026年12月21日時点の changelog と Docs をもとに書いています。設定画面、PR に出る強度・重大度・割引の表示、自動レビューの動きは、同じ日に、Organization 配下の Internal リポジトリで実際に試しました（スクリーンショットも、そのときのものです）。一方、**Max のレビューは走らせていません**（平均 $10 が目安のため）。Max については、changelog と Docs の内容だけで書いています。金額はすべて公式が示す「目安」で、実際の消費は PR の大きさなどで変わります。自分の環境での消費は、Usage 画面で確認してください。
:::

## 何がいつ変わるのか

![Copilot code review の 12/15 から 1/14 までのスケジュール。12/15 に Adaptive と Max が GA で 30% オフ開始、12/31 23:59 PT に 30% オフ終了、1/14 に既定の強度が Balanced から Adaptive に変わる（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/img-01-schedule.png)

30% オフの締め切りは、太平洋時間（PT）の 12/31 23:59 です。12月は太平洋標準時（UTC-8）なので、日本時間に直すと **2027年1月1日 16:59** になります（私の換算です）。

## 強度は4種類、Adaptive は3つから選ぶ

強度は、Lite / Balanced / Max の3つに、Copilot が3つから選ぶ **Adaptive** を足した4種類です。

![強度の4種類。Adaptive が PR の複雑さとリスクを見て、Lite（目安 $0.25）、Balanced（目安 $1.50）、Max（目安 $10）のどれかを選ぶ。Maximum review effort が上限になる（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/img-02-effort-levels.png)

1回のレビューにかかる AI クレジットの目安は、Docs の「Estimated consumption」にあります。

| 強度 | 平均の目安 | 典型的な範囲 |
| ---- | ---------- | ------------ |
| Lite | $0.25 | $0.05〜$1 |
| Balanced | $1.50 | $0.25〜$5 |
| Max | $10 | $1.50〜$25 |

GitHub Actions の分は含まれていません。PR が大きいほど、リポジトリのカスタム instructions が多いほど、消費は増えます。平均で比べると、Max は Lite の40倍、Balanced の約6.7倍です。

Max が高いのは、やることが違うからです。**異なるプロバイダーのモデルで、独立にレビューを走らせて、結果を1つにまとめます**。changelog が例に挙げているのは、認証ロジックの変更や、複数のサービスが依存する共有ライブラリの変更でした。

気をつけたいのは、**レビューのたびに消費する**ことです。新しい push を自動でレビューする設定だと、追加のレビューごとにまた消費します。Max 固定で、1つの PR が5回レビューされると、平均の目安で $10 × 5 = $50 です（単純な掛け算です）。

Adaptive の動きは、changelog と Docs から次のように読み取れます。

- PR の複雑さとリスクを見て、Lite / Balanced / Max のどれかを選ぶ
- Enterprise・Organization・リポジトリの **Maximum review effort** を超える強度は選ばない
- どの強度を選んだかは、PR の overview コメントの末尾に出る（実際の表示は、あとで見せます）
- レビューを依頼するとき、自分で強度を選ぶこともできる

どんな PR で Max が選ばれるのか、具体的な基準は、changelog にも Docs にも書かれていません。

## 30% オフの条件

割引の対象は、**自動レビュー × Adaptive × 12/15〜12/31（PT）に実行されたもの**です。

| レビューの種類 | 30% オフ |
| -------------- | -------- |
| 自動レビュー、強度は Adaptive | ✅ 対象 |
| 手動で依頼したレビュー | ❌ 対象外 |
| 自動レビューでも、強度が Lite / Balanced / Max | ❌ 対象外 |

自動レビューをいつ、どうやって有効にしたかは問われません。割引を受けるなら、自動レビューを on にして、強度を Adaptive にします。自動レビューは、個人設定の **Automatic Copilot code review** か、リポジトリのルールセットの **Automatically request Copilot code review** で on にできます。

私は、検証用リポジトリのルールセットで試しました。強度は Adaptive、Maximum review effort は Balanced です。PR を作ると、timeline に「adaptive review requested due to automatic review settings」と出て、2分ほどでレビューが付きました。そのコメントの末尾に、割引の一行が出ています。

![ルールセットで自動レビューが走った PR の Conversation。timeline に adaptive review requested due to automatic review settings と出ている。レビューコメントの末尾に「This automatic Adaptive review was 30% off for the holidays, through Dec 31. Terms」と表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-05-holiday-discount-note.png)

同じリポジトリで、私が手動で依頼した Adaptive と Lite のレビュー（3回）には、この一行は付きませんでした。割引の対象になったかどうかは、レビューのコメントの末尾で確かめられます。

平均の目安に当てはめると、Adaptive が Balanced を選んだレビューは $1.50 が $1.05、Max を選んだレビューは $10 が $7 です（目安の単純計算です）。

割引は12月末までで、1/1 からは通常の料金です。私は、割引そのものより、**Adaptive が自分たちの PR にどの強度を選ぶのか**を、この期間に見ておくといいと思いました。選ばれた強度は overview コメントに出るので、数本の PR で試せば、1/14 以降の費用感がつかめます。私の検証では、約20行の小さな PR 2本のどちらも、Adaptive は Balanced を選びました。ただし、上限を Balanced にしていたので、上限がなければ Max を選んだのかどうかは分かりません。

:::note warn
⚠️ プレビュー中に保存した Max / Adaptive / スキャンの設定は、**プレビュー機能を無効にしている Organization でも、有効になりました**。changelog によると、そうした Organization ではレビューの AI クレジット消費が増えることがあります。
:::

## 1/14 に、既定の強度が Adaptive に変わる

1月14日に、GitHub の組み込みの既定が Balanced から **Adaptive** に変わります。ただし、これは**ほかのどこにも強度が決まっていないとき**だけです。

強度は、Docs の説明では、次の順に確認されて、最初に当てはまったものが使われます。

![レビュー強度が決まる優先順位。1 レビュー依頼時に選んだ強度、2 その PR で前回使った強度、3 依頼した人の設定、4 リポジトリ、5 Organization、6 Enterprise、7 GitHub の組み込み既定（いまは Balanced、2027/1/14 から Adaptive）（GPT Image 2.5 で作成）](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/img-03-priority.png)

1/14 に変わるのは、7番目だけです。1〜6のどこかで決まっていれば、影響はありません。

見落としやすいのが、「いま Balanced で動いている」のと「Balanced と**保存している**」のは別、という点です。個人設定の Review effort level に **Default (Balanced)** と出ているなら、個人設定は7番目の既定に頼っています。リポジトリ・Organization・Enterprise にも、強度が保存されているかを見てみてください。

個人設定の画面は、こうなっていました。Review effort level が **Default (Balanced)** で、すぐ下に「Starting January 14, 2027, Default uses Adaptive instead of Balanced.」と出ています。リポジトリの設定にも、同じ一文がありました。

![個人設定の Copilot → Code review。Review effort level が Default (Balanced) になっていて、その下に「Starting January 14, 2027, Default uses Adaptive instead of Balanced.」と書かれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-01-personal-review-effort.png)

影響は、費用に出ます。Adaptive は、上限が許せば Max を選べます。changelog にも、Max は Lite や Balanced より AI クレジットを使う、とあります。これまで Balanced だった PR の一部が、Max でレビューされることがあります。

| どうしたいか | やること |
| ------------ | -------- |
| Balanced のままにしたい | 個人・リポジトリ・Organization・Enterprise のどこかで、Balanced を明示して選ぶ |
| Adaptive を使いつつ、費用の天井は決めたい | Maximum review effort を Balanced などに下げる。Adaptive は上限を超えない |
| Adaptive に任せる | 何もしない。1/14 から切り替わる |

優先順位の3番目が「依頼した人の設定」なので、Organization で既定を決めても、PR の作者が個人設定で強度を選んでいれば、そちらが先に効きます。全員の費用に天井をつけたいなら、既定値ではなく **Maximum review effort** のほうが確実だと私は読みました。changelog にも、Max をどこで走らせられるかは、この設定で決まる、と書かれています。

### 設定の場所

| 範囲 | 場所 | 項目 |
| ---- | ---- | ---- |
| 個人 | プロフィール画像 → Copilot settings → Code review | Review effort level |
| リポジトリ | Settings → Copilot → Code review | Review effort level / Maximum review effort / Filter comments by severity |
| Organization | Settings → Copilot → Code review | Default review effort level / Maximum review effort |
| Enterprise | AI controls → Copilot → Features & clients → Copilot code review | Default review effort level / Maximum review effort |

個人設定の選択肢は、Default (Balanced) / Adaptive / Lite / Balanced / Max です。何も選んでいない状態が Default で、選んだあとも、メニュー先頭の Default に戻せます。リポジトリの **Maximum review effort** の選択肢は、No limit / Lite / Balanced / Max でした。No limit は、使える強度に制限をかけない設定です。画面には「Organization and enterprise limits still apply」とあり、Organization や Enterprise で決めた上限も、そのまま効きます。

リポジトリの設定では、強度、強度の上限、重大度フィルターが、同じページに並んでいます。

![リポジトリの Settings → Copilot → Code review。Review effort level が Default (Balanced)、Maximum review effort が No limit、Filter comments by severity が Show all comments になっている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-02-repo-code-review-settings.png)

### PR ごとに強度を選ぶ

設定とは別に、PR ごとに強度を選べます。右サイドバーの **Reviewers** で、Copilot の名前の横に、いま効いている強度が出ています（このときは Balanced）。▾ を開くと、Adaptive / Lite / Balanced / Max を選べます。メニューの下には「Applies to this pull request for everyone.」とあり、この PR のレビューには、全員分でこの選択が効きます。優先順位では、これが1番目です。

![PR の Reviewers で、Copilot の横の▾を開いたメニュー。Adaptive / Lite / Balanced / Max が並び、下に「Applies to this pull request for everyone.」と書かれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-03-reviewers-effort-menu.png)

レビューが終わると、overview コメントの末尾に、使われた強度が小さく出ます。Adaptive で依頼したときは、`Review effort: Balanced (adaptive)` のように、**Adaptive が選んだ強度に `(adaptive)` が付きます**。手動で Lite を選んだレビューは、`Review effort: Lite` でした。

![Adaptive で依頼したレビューの overview コメント。Changes recommended と、2 open issues（どちらも Medium）、末尾に「Review effort: Balanced (adaptive)」が出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-04-overview-effort-used.png)

## 重大度フィルター

Copilot は、レビューのコメントに **High / Medium / Low** の重大度を付けます。リポジトリの設定にある **Filter comments by severity** で、どこまでを投稿するかを選べます。

![Filter comments by severity のメニューを開いた画面。Show all comments（Default）、Show medium and high、Show high only が並ぶ。Review effort level は Adaptive、Maximum review effort は Balanced](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-06-severity-filter-menu.png)

| 選択肢 | 投稿されるコメント |
| ------ | ------------------ |
| Show all comments（既定） | High / Medium / Low のすべて |
| Show medium and high | Medium と High（Low は投稿されない） |
| Show high only | High だけ |

High は、どの選択肢でも必ず入ります。設定はリポジトリ単位で、手動レビューにも自動レビューにも効きます。フィルターで外されたコメントは、そもそも投稿されません。12/15 の changelog には出てきませんが、強度の設定と同じ Code review のページにあるので、一緒に見直すのがよさそうです。

### 試してみて分かったこと

検証用の PR に、SQL を文字列連結している関数、エラーを握りつぶしている関数、未使用の変数がある関数を足して、3回レビューしました。

| 回 | 強度 | フィルター | 新しく付いたインラインコメント |
| -- | ---- | ---------- | ------------------------------ |
| 1 | Adaptive（Balanced が選ばれた） | Show all comments | 2件（どちらも Medium） |
| 2 | Lite | Show all comments | 1件（未使用の変数、Low） |
| 3 | Lite（再レビュー） | Show high only | 0件 |

重大度のバッジは、overview コメントの issue 一覧に出ます。インラインコメントの本文には、重大度の表記は見当たりませんでした。2回目のレビューの overview は、こうなっています。

![Lite で2回目にレビューした overview コメント。3 open issues として、Medium が2件、Low が1件並び、末尾に Review effort: Lite と出ている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-07-severity-labels-show-all.png)

3回目は、フィルターを Show high only に変えて、再レビューを依頼しました。新しいインラインコメントは0件です。一方で overview には、前のレビューから残っている3件が、未解決の指摘（open issues）としてそのまま並んでいます（「New」の印は付いていません）。フィルターを変えても、すでに付いたコメントは消えません。

![Show high only に変えて再レビューした overview コメント。3 open issues として Medium が2件、Low が1件、前のレビューの指摘がそのまま並んでいる](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-adaptive-max-ga/images/demo-08-severity-high-only-rereview.png)

この PR では、3回目に新しい指摘がそもそも出なかった可能性もあり、0件がフィルターの効果なのかは、見分けられませんでした。きれいに確かめるなら、先にフィルターを Show high only にしてから、新しい PR で試すのがよさそうです。

もう1つ、ラベルは、思っていたより低く付きました。SQL インジェクションのリスクを、Lite のレビューの要約文は「critical」と書いているのに、ラベルは **Medium** でした。Show high only にしていたら、この指摘は投稿されない設定です。一方、配列の範囲を1つ超えるループ（`<=`）のバグは、別の検証 PR で **High** でした。Show high only や Show medium and high にする前に、自分たちの PR で、どのラベルが付くかを見ておくのがよさそうです。

費用の面では、Docs にフィルターで AI クレジットが減るとは書かれていません。私は、費用は強度と Maximum review effort で決めて、フィルターは読むコメントの量を減らすために使う、と分けて考えることにしました。

## まとめ

- Adaptive と Max が GA。強度は Lite / Balanced / Max / Adaptive の4種類。1回あたりの平均の目安は、Lite が $0.25、Balanced が $1.50、Max が $10。Adaptive は、選ばれた強度の金額になる
- 30% オフは、**自動レビュー × Adaptive × 12/15〜12/31（PT）**だけ。手動と、強度を固定した自動レビューは対象外。対象になったレビューには、コメントの末尾に割引の一行が出た（手動のレビューには出なかった）
- 1/14 に Adaptive へ変わるのは、個人・リポジトリ・Organization・Enterprise のどこにも強度が保存されていない場合。個人設定もリポジトリ設定も、画面に「Starting January 14, 2027, Default uses Adaptive instead of Balanced.」と出ている。Default (Balanced) のままなら、まず疑う
- 費用に天井をつけるなら Maximum review effort。重大度フィルターは、新しく付くコメントを減らす設定で、ラベルは思ったより低く付くことがある（私の検証では、SQL インジェクションが Medium）。Show high only にする前に、実際のラベルを見ておく

私なら、まず個人設定の Review effort level が Default (Balanced) のままになっていないかを見ます。1/14 までに Balanced か Adaptive を明示しておけば、切り替わりに慌てずに済みます。

## 参考

- [Copilot code review: Max, Adaptive, security scans generally available, new 30% off discount（GitHub Changelog, 2026-12-15）](https://github.blog/changelog/2026-12-15-copilot-code-review-max-adaptive-security-scans-and-holiday-discount/)
- [Using GitHub Copilot code review（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-code-review)
- [Configuring code review by GitHub Copilot（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/configure-code-review)
- [Agentic code review（GitHub Docs）](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review)
- [Copilot code review holiday promotion 2026 の利用条件（Terms）](https://gh.io/ccr-holiday-promotion-2026)

**関連する自分の記事**

- [Copilot code review が PR 上で依存関係の脆弱性とライセンスを指摘してくれる：Dependabot との違いと注意点（この Advent Calendar の4日目）](https://qiita.com/shahin0809/items/d1a3fba8476a46d1d013)
