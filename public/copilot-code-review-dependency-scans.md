---
title: Copilot code review が PR 上で依存関係の脆弱性とライセンスを指摘してくれる：Dependabot との違いと注意点
tags:
  - GitHubCopilot
  - GitHub
  - dependabot
  - Security
  - コードレビュー
private: false
updated_at: '2026-12-04T20:10:23+09:00'
id: d1a3fba8476a46d1d013
organization_url_name: mspjp
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

## はじめに

こんにちは！一人アドカレ四日目のロホマン シャヒンです！

:::note
この記事が少しでも参考になったら、**ぜひいいね・共有**をお願いします。
間違っている箇所や「ここが分かりにくかった」という指摘は、やさしくコメントいただけると助かります！
また、年内に X のフォロワー 1,500 人を目指しています！よければ [@code_shahin](https://x.com/code_shahin) のフォローもお願いします。
:::

2026年12月3日、GitHub の changelog に、Copilot code review の新機能が載りました。

> Copilot code review can now flag a risky dependency in the pull request that adds it, so you can fix it before you merge.
>
> （出典: [Copilot code review: Dependency vulnerability and license compliance scans](https://github.blog/changelog/2026-12-03-copilot-code-review-dependency-scans/)）

PR でパッケージを追加・更新すると、Copilot がその行に「このバージョンには既知の脆弱性があります」「このライセンスは許可リストの外です」とコメントしてくれる、という機能です。**Dependency vulnerabilities**（脆弱性）と **License compliance**（ライセンス）の2つで、どちらも Public preview です。

「それ、Dependabot と何が違うの？」と思った方も多いはず。私も最初はそう思いました。そこで、公式の changelog とドキュメント、海外メディアの検証記事を読んだうえで、実際に Enterprise の Internal リポジトリで試してみました。この記事では、次の3点を整理しています。

- 何を検知して、何を検知しないのか（実際の PR で確認した結果つき）
- Dependabot や Dependency review action とどう使い分けるのか
- 有効化する前に知っておきたい費用と注意点

対象読者は、GitHub で PR ベースの開発をしていて、Copilot code review を使っている（または気になっている）方です。

:::note warn
Public preview の機能なので、設定名や画面の文言、仕様は今後変わる可能性があります。この記事は 2026年12月4日時点の公式ドキュメントと、同日に Copilot Business の Organization 配下の Internal リポジトリ（Review effort は Balanced）で試した結果をもとに書いています。
:::

## TL;DR

![Copilot code review の依存関係スキャンの流れを3ステップで説明した概要図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/img-00-tldr-overview.png)

**何が起きた？**
Copilot code review が、PR で追加・更新されたパッケージの脆弱性とライセンスを、マージ前にコメントで指摘してくれるようになりました（2026/12/3、Public preview）。

**実際に試して分かったこと**

| 試したこと | 結果 |
| ---------- | ---- |
| `node-fetch@2.6.6` を追加 | ✅ `package.json` の該当行に、High・アドバイザリ名・修正版（2.6.7 / 3.x は 3.1.1）つきのコメントが付いた |
| `ffmpeg-static@5.3.0`（GPL-3.0-or-later）を追加 | ✅ ライセンスのコメントが付いた。重大度は **High** 扱い |
| Low のアドバイザリだけが該当する `node-forge@1.4.3` を追加 | ✅ 依存関係のコメントは付かず、概要は **Approval recommended** |
| `package-lock.json` だけを変更 | ⚠️ スキャン以前に「レビューできるファイルがない」と言われ、**レビュー自体が走らない** |

**押さえておきたいポイント**

| 項目 | 内容 |
| ---- | ---- |
| 有効化 | Settings → Copilot → Code review の **Dependency vulnerabilities** / **License compliance**。**既定は off** |
| 脆弱性スキャン | GitHub がレビュー済みのアドバイザリと照合。コメントにアドバイザリ名・重大度・修正済みの最初のバージョンが出る。**Low は報告されない** |
| ライセンススキャン | 組み込みの「一般的に許可される OSS ライセンス」と照合。**自社のライセンスポリシーは使わない** |
| 動作 | コメントのみ。マージはブロックしない |
| 費用 | **レビューで使う AI クレジットが増える** |
| 対象プラン | Copilot Pro / Pro+ / Max / Business / Enterprise |

**対象**: GitHub.com の PR。npm、pip、Maven、NuGet、Composer、Go modules、Rust、RubyGems、pub に対応（脆弱性スキャンは Erlang と Swift も対応）

## 2つのスキャンで何を見てくれるのか

changelog とドキュメントの内容を、動きの順に整理します。

### 🛡️ Dependency vulnerabilities

PR でパッケージを追加・更新すると、Copilot が GitHub Advisory Database の**レビュー済みアドバイザリ**と照合します。コメントには、アドバイザリの名前、重大度、修正済みの最初のバージョン（あれば）が入ります。

changelog のヘッダー画像は、`package.json` に `node-fetch 2.6.6` を足した行へのコメントでした。重大度は high で、`2.6.7` が修正版だと示しています。差し替えるバージョンまで書いてくれるので、そのまま PR の中で直せますね。

### 📜 License compliance

追加・更新したパッケージのライセンスを、GitHub が用意した「一般的に許可される OSS ライセンス」のセットと照合します。範囲外ならコメントが付きます。

ここで気をつけたいのが、次の3点です。

- ライセンス情報がないパッケージは、指摘されない
- 自社のライセンスポリシーは使われない。ポリシーを強制したいなら、別機能の [open source license compliance](https://docs.github.com/enterprise-cloud@latest/code-security/concepts/supply-chain-security/open-source-license-compliance) を使う
- ルールセットで「ライセンス準拠の結果をマージ前に必須」にしているブランチでは、このスキャンは動かない

つまり、ライセンススキャンは「法務のチェック」ではなく、**レビュアーへのヒント**くらいの位置づけです。

## 有効化の手順

どちらも**既定は off** です。リポジトリか Organization の設定から有効にします。

1. リポジトリ（または Organization）の **Settings** を開く
2. サイドバーの **Copilot** → **Code review** を開く
3. **Security** の項目で、**Dependency vulnerabilities** と **License compliance** を必要な分だけ on にする

Organization の設定は、リポジトリの既定値になります。リポジトリ側で個別に上書きもできます。

まず、Organization の **Settings → Copilot → Code review** にある **Security** 欄です。Organization では、ここがリポジトリ全体の既定値になります（赤枠の2つが、今回の機能です）。

![Organization の Settings → Copilot → Code review の Security 欄で、License compliance と Dependency vulnerabilities を on にした画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-02-org-settings-security.png)

説明文には、どちらも「Scans add to the AI credits a review uses.」と書かれています。有効にすると、AI クレジットの消費が増える、ということですね。同じ並びに **Secret Protection AI Scan**（Preview）もあって、こちらは 11/17 の更新で入った、レビュー中のシークレット検出です。

リポジトリの設定でも、同じ項目が出てきます。今回の検証は、このリポジトリ側の設定で on にしました。

![検証用リポジトリの Settings → Copilot → Code review の Security 欄。License compliance と Dependency vulnerabilities が On](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-01-settings-security.png)

Public preview のため、プレビュー機能が制限されている環境では、Organization や Enterprise のオーナーが先に許可する必要があります。私の環境では、Enterprise の Policies で、Copilot のプレビュー機能と、Copilot code review のプレビュー機能の両方が許可されていました。

![Enterprise の Copilot Policies。Copilot code review のプレビュー機能の許可、請求元の設定などが並ぶ画面](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-07-enterprise-policies.png)

この画面には、あとで触れる課金元の設定（**Choose how members with a Copilot license are billed**）も並んでいます。

## 試してみる：古いパッケージを入れた PR

検証用のリポジトリで、スキャンの動きを4パターン確認しました。使うパッケージは、事前に GitHub Advisory Database と npm で、アドバイザリとライセンスを調べて選んでいます。レビューは、PR の **Reviewers** から Copilot に依頼しました（強度は既定の Balanced）。

| 狙い | 追加するパッケージ | 見るポイント |
| ---- | ------------------ | ------------ |
| 脆弱性を指摘してくれるか | `node-fetch@2.6.6` | high のアドバイザリ（GHSA-r683-j2x4-v87g、CVE-2022-0235）と、修正版が出るか |
| ライセンスを指摘してくれるか | `ffmpeg-static@5.3.0`（GPL-3.0-or-later） | 許可リスト外のライセンスとしてコメントが付くか |
| Low は黙っているか | `node-forge@1.4.3` | Low のアドバイザリ1件だけが該当するパッケージで、コメントが付かないか |
| lockfile だけの変更はどうなるか | `package-lock.json` だけを変更 | スキャンされるか |

### ① 脆弱性：node-fetch@2.6.6

`package.json` の `dependencies` に、`"node-fetch": "2.6.6"` を足して PR を作り、Copilot にレビューを依頼しました。

```diff
 {
   "dependencies": {
+    "node-fetch": "2.6.6"
   }
 }
```

結果は、`package.json` の該当行にきちんとコメントが付きました！

![node-fetch 2.6.6 の行に付いた Copilot のレビューコメント。High、GHSA-r683-j2x4-v87g、修正版 2.6.7 が書かれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-03-vuln-comment.png)

画面から読み取れることを整理します。

- 概要コメントは **Changes recommended**。「1 open issue」として、**High** の「Upgrade node-fetch to 2.6.7 to prevent secure header forwarding」が出ています
- 該当行（`package.json` の12行目）のインラインコメントには、アドバイザリ名（GHSA-r683-j2x4-v87g）、重大度（high）、修正版が書かれています
- 修正版は、`The first patched version on the 2.x line is 2.6.7 (3.x: 3.1.1)` と、**2.x 系と 3.x 系の両方**が示されています。メジャーバージョンを上げたくないときに助かります
- コメントの末尾に「This comment was generated using the Dependency Vulnerability AI Scan agent.」とあり、通常のレビューとは別の、脆弱性スキャン用のエージェントが書いていることが分かります
- 概要コメントの下部に「Review effort: Balanced」と、使われた強度が表示されます

あとは `2.6.7` 以上に書き換えてコミットすれば、指摘された内容は解消できます。

### ② ライセンス：ffmpeg-static

次は `ffmpeg-static` を追加します。このパッケージ自体にはアドバイザリがなく、ライセンスだけが論点になるので、スキャンの切り分けがしやすいです。

```diff
 {
   "dependencies": {
+    "ffmpeg-static": "5.3.0"
   }
 }
```

![ffmpeg-static を追加した PR に付いたライセンスの指摘コメント。GPL-3.0-or-later が理由として書かれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-04-license-comment.png)

こちらも、`package.json` の該当行にコメントが付きました。

- 概要コメントは **Changes recommended**。「1 open issue」として、**High** の「Replace GPL-licensed ffmpeg-static dependency」が出ています
- インラインコメントは、`ffmpeg-static@5.3.0 uses GPL-3.0-or-later, which is denied by the repository's license compliance policy. Replace it with a dependency whose license is allowed.` という内容です
- 末尾は「License Compliance AI Scan agent」で、こちらも専用のエージェントです
- **ライセンスの指摘でも、重大度は High** でした。「脆弱性ではないから Low 扱い」になるわけではない点は、覚えておきたいところです

:::note warn
コメントの文面は「the repository's license compliance policy で拒否されている」と書いていますが、今回のリポジトリには、ライセンスポリシーを設定していません。ドキュメントでは、このスキャンは「組み込みの許可リスト」と照合するもので、企業のライセンスポリシーは使わないとされています。文面の「policy」は、その組み込みの許可リストのことだと私は理解しています。社内のポリシーで縛りたいときは、先ほどの open source license compliance の出番です。
:::

また、`ffmpeg-static` は lockfile に 19 件の間接依存（`parse-cache-control` のようにライセンス情報が空のものも含む）を連れてきますが、概要コメントの open issue は **1 件だけ**でした。ライセンス情報がないパッケージを指摘しない、というドキュメントの記述とも合っています。

### ③ Low のアドバイザリは黙っている：node-forge@1.4.3

`node-forge@1.4.3` は、Low のアドバイザリ（GHSA-w73w-hhm4-q25p）が1件だけ該当するバージョンです。

![node-forge 1.4.3 を追加した PR の概要コメント。Approval recommended、No open issues と表示されている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-05-low-no-comment.png)

結果は、依存関係のコメントは**付きませんでした**。概要コメントは **Approval recommended**、「No open issues 🎉」で、「There are no active review issues for the dependency addition.」と書かれています。

ここは、読み違えないように気をつけたいところです。「Approval recommended」は、Low の脆弱性があっても出ます。つまり、**この表示だけを見て、依存関係に問題がないと判断してはいけません**。Low を見たいなら、Dependabot のアラートなど、別の手段で見る必要があります。ちなみに、この概要コメントの approval はあくまで「評価」で、ドキュメントによると、Copilot の approve を有効にしない限り、マージの必須承認には数えられません。

### ④ lockfile だけの変更：スキャン以前に、レビューが走らない

最後は、`package-lock.json` だけを変更した PR です。

![lockfile だけを変更した PR に付いた Copilot のコメント。レビューできるファイルがなかったと書かれている](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-06-lockfile-only.png)

ドキュメントでは「lockfile だけの変更ではスキャンしない」と書かれていましたが、実際は、もう一段手前の挙動でした。Copilot のコメントは、こうです。

> Copilot wasn't able to review any files in this pull request. Check if the Files changed in this pull request are included in default exclusions.

つまり、**レビューできるファイルがない PR として扱われ、レビュー自体が走りません**。依存関係のコメントが付かないだけでなく、通常のレビューも付かないわけです。画面は「Ready to merge」のままで、止めるものは何もありません。

Dependabot が作る、lockfile だけを更新する PR は、この機能の守備範囲の外です。ここは、Dependabot や Dependency review action の担当になります。

## 見えるもの・見えないもの

ドキュメントを読むと、対象範囲にはけっこう細かい条件があります。上の4パターンで、実際に確認できたものにも印をつけました。

![依存関係スキャンで見えるものと見えないものを左右2列で比較した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/img-02-scope.png)

- スキャンするのは、`package.json`・`pyproject.toml`・`go.mod` などの **manifest で追加・変更されたパッケージ**（✅ ①②で確認）
- 間接依存（transitive）は、**PR が lockfile で追加・変更したものだけ**が対象
- **Low** のアドバイザリは、指摘されない（✅ ③で確認）
- ライセンス情報のないパッケージは、指摘されない（✅ ②の間接依存で、コメントが増えないことを確認）
- lockfile だけを変えた PR は、スキャンされない。実際は、**レビュー自体が走らなかった**（✅ ④で確認）
- ドキュメントによると、スキャンできないパッケージがあると、Copilot が PR を approve しないことがある（未確認）

地味に効いてくるのが、「lockfile だけの変更は見ない」点です。Dependabot が出してくる更新 PR は、lockfile だけの変更になることがあります。そこはこの機能の守備範囲ではない、と覚えておくといいと思います。

## Dependabot・Dependency review action との違い

![Copilot code review のスキャン、Dependency review action、Dependabot の3つを、タイミング・ブロック可否・費用で比較した図](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/img-01-vs-dependabot.png)

3つとも依存関係を見ますが、役割が違います。

| ツール | 動くタイミング | マージをブロックできる？ | 費用 |
| ------ | -------------- | ------------------------ | ---- |
| Copilot code review のスキャン | PR のレビューコメントとして | できない（コメントのみ） | AI クレジットが増える。Copilot のプランが必要 |
| Dependency review action | PR のステータスチェックとして | できる（必須チェックにできる） | 公開リポジトリは無料。非公開は GitHub Code Security が必要 |
| Dependabot | すでに入ったあと。修正 PR を作る | できない | Free / Team でも使える |

この表は、海外メディアの [i10X News の解説記事](https://i10x.ai/news/copilot-code-review-dependency-scans-vulnerability-license-cost)（12/4）の整理と、GitHub のドキュメントをもとにまとめました。

私の理解では、使い分けはこうなります。

- **絶対にマージさせたくない**なら、Dependency review action を必須チェックにする
- **レビュー中に気づかせたい**なら、Copilot のスキャン
- **すでに入っているものの更新**は、Dependabot

i10X の記事によると、GitHub Code Security を使っていない非公開リポジトリでは、Copilot のスキャンが「マージ前に脆弱性を見る、GitHub 内で完結する手段」になる、という見方です。一方で、公開リポジトリなら無料の Dependency review action があるので、そちらが先に候補になります。

## 費用と課金：12/30 の変更にも注意

このスキャンは、**レビューで使う AI クレジットを増やします**。追加で何クレジット使うのかは、公式には公表されていません（i10X も同じ指摘をしています）。

参考になる数字として、i10X は、GitHub が示す1レビューあたりの平均を次のように紹介しています。

| レビューの強度 | 平均（GitHub の見積もり） |
| -------------- | ------------------------- |
| Lite | 約 $0.25 |
| Balanced（既定） | 約 $1.50 |
| Max | 約 $10 |

Actions の分は別で、スキャンの分は上乗せになります。

私の検証では、この日に検証用リポジトリで使った分が、Organization の Usage にこう表示されていました。

![検証用リポジトリの Usage。Copilot AI Credits が 114.38 credits（$1.14）、Actions Linux が 6 min](https://raw.githubusercontent.com/shahin99991/Qiita-github/main/copilot-code-review-dependency-scans/images/demo-08-usage-credits.png)

| SKU | 使用量 | 請求額 |
| --- | ------ | ------ |
| Copilot AI Credits | 114.38 credits（1 credit あたり $0.01） | $1.14 |
| Actions Linux | 6 min | $0（Gross は $0.04） |

Balanced でレビューを走らせた小さな PR（レビューが動いたのは3本）の合計なので、i10X が紹介している平均より、かなり少なく収まりました。ただ、この画面からは、**スキャンの分だけがいくらだったのかは分かりません**。「依存関係スキャンだけの追加分」を知りたいときは、on / off で同じ規模の PR を並べて比べる必要がありそうです。

もうひとつ、期限つきの変更があります。11/25 の changelog によると、**12/30 から**、Business / Enterprise で課金元を選んでいない場合、有料ライセンスを持つメンバーの Copilot code review の利用は **Organization 側に課金**されます。今まで通りメンバー側にしたいなら、期限までに **Member** を選んでおく必要があります。

実際に、私の環境の Enterprise の Policies（先ほどの画面）でも、**Choose how members with a Copilot license are billed** が「Default (Member)」になっていて、「The default will soon change to Organization. Choose Member to keep billing unchanged.」という案内が出ていました。同じ状況の方は、期限前に一度、この設定を見ておくと安心です。

## 海外の記事で気になった指摘

i10X の記事には、おもしろい指摘が2つありました。

**① マルウェア系のアドバイザリは、書かれていない**
スキャンが照合するのは、GitHub が**レビュー済み**のアドバイザリです。i10X が 12/4 に数えたところ、レビュー済みは 38,297 件、マルウェアのアドバイザリは 128,449 件でした。公式の changelog とドキュメントには、スキャンがマルウェアの分を読むかどうかは書かれていない、というのが i10X の指摘です。npm だけ見ても、レビュー済み 8,264 件に対してマルウェア 112,393 件と、かなり偏っています。

**② 決定論的な照合に、AI クレジットを払うことになる**
i10X の見解（Perspective）では、「脆弱性の照合は決定論的な検索で、Dependabot では無料、Code Security では定額なのに、1レビューごとの AI クレジットで課金される。いちばん安全な『常時 on』が、いちばん高い設定になる」という指摘でした。

これは i10X の意見なので、鵜呑みにはしなくていいと思います。ただ、「off のままにしておく理由が、費用になりやすい」という点は、導入を考えるときに気にしておきたいところです。

## どう使うのがよさそう？

ここまでの情報を踏まえて、私なら次の順番で試します。

1. まずは**外部からの PR が来るリポジトリ**や、依存関係が頻繁に変わるリポジトリで、**Dependency vulnerabilities だけ**を on にする（i10X も「外部の貢献を受けるリポジトリから」と提案しています）
2. **Dependabot は止めない**。スキャンは「新しく追加・更新したもの」しか見ないので、すでに入っているものは Dependabot の担当
3. 「絶対に通したくない」依存は、**Dependency review action の必須チェック**で守る
4. 12/30 までに、**課金元（Member / Organization）と AI クレジットの予算**を確認する

ちなみに、11/17 の Copilot code review の更新（Adaptive effort、シークレット検出、リポジトリ横断のコンテキスト）と合わせて使うと、「PR で見てくれる範囲」がかなり広がります。**Adaptive** を有効にすると、PR の複雑さとリスクに応じて Lite / Balanced / Max を Copilot が選んでくれるので、費用の面でも相性がよさそうです。

## まとめ

- Copilot code review が、PR で追加・更新したパッケージの**脆弱性とライセンス**を、マージ前にコメントで指摘してくれるようになった（2026/12/3、Public preview）
- どちらも**既定は off**。Settings → Copilot → Code review から、リポジトリ / Organization 単位で有効にする
- 脆弱性は GitHub レビュー済みのアドバイザリ、ライセンスは組み込みの許可リストと照合する。**Low と、ライセンス情報のないパッケージは指摘しない**
- 実際に試すと、`node-fetch@2.6.6`（High）と `ffmpeg-static`（GPL-3.0-or-later）は指摘され、Low だけの `node-forge@1.4.3` は「Approval recommended」だった。**lockfile だけの PR は、レビュー自体が走らなかった**
- コメントのみで、**マージはブロックしない**。ブロックしたいなら Dependency review action
- **AI クレジットが増える**。12/30 からの課金元の既定変更にも注意

「PR の中で、追加した依存のリスクに気づける」のは、レビューの体験としてけっこう嬉しい変化だと思います。Preview のうちに、小さなリポジトリで動きを見ておくと、あとで慌てずに済みそうです！

## 参考

- [Copilot code review: Dependency vulnerability and license compliance scans（GitHub Changelog, 2026/12/3）](https://github.blog/changelog/2026-12-03-copilot-code-review-dependency-scans/)
- [Configuring code review by GitHub Copilot（GitHub Docs）](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/configure-code-review)
- [GitHub Copilot code review（GitHub Docs）](https://docs.github.com/en/copilot/concepts/agents/code-review)
- [About dependency review（GitHub Docs）](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-dependency-review)
- [Copilot code review: Adaptive effort, secret detection, and more（GitHub Changelog, 2026/11/17）](https://github.blog/changelog/2026-11-17-copilot-code-review-adaptive-effort-secret-detection-and-more/)
- [Copilot code review billing will default to the organization（GitHub Changelog, 2026/11/25）](https://github.blog/changelog/2026-11-25-copilot-code-review-billing-will-default-to-the-organization/)
- [Copilot Code Review Dependency Scans: What They Catch, Miss and Cost（i10X News, 2026/12/4）](https://i10x.ai/news/copilot-code-review-dependency-scans-vulnerability-license-cost)
- [GHSA-r683-j2x4-v87g: node-fetch forwards secure headers to untrusted sites](https://github.com/advisories/GHSA-r683-j2x4-v87g)

## 📣 最後に、少し宣伝させてください！

ここまで読んでくれてありがとうございます！最後に、12月のオンラインイベントを2つ紹介させてください。どちらも参加無料です。

### 12/9(水) MS Tech Camp #26：GitHubを学ぼう

**学生・初学者向けの GitHub 勉強会**です（社会人の方も参加できます）。GitHub の基本と全体像、GH-900 とキャリアの話、学生目線の GH-900 ＆ GH-300 合格体験談、現場で活きる GitHub 活用術まで、約75分で一気に学べます。私も、オープニングと合格体験談で登壇します。

- 日時: 2026年12月9日(水) 21:00〜22:15
- 形式: オンライン（Microsoft Teams）、参加費無料
- 参加方法: カメラ OFF・ミュートでOK。質問は Teams のチャットで受け付けます
- 🔗 [MS Tech Camp #26 GitHubを学ぼう（connpass）](https://mspjp.connpass.com/event/412037/)

### 12/15(火) ゆるよな Gh-CUG #09

GitHub Copilot を使ってみた話や、気になることを持ち寄る夜です。今回は yutaka-art さんと shosuz さんが登壇予定で、30分のセッション2本と、10分の LT があります。初参加の方も、聞くだけの方も大歓迎です。「ちょっと試してみた」を共有する10分 LT も、募集中です。

- 日時: 2026年12月15日(火) 21:00〜22:30
- 形式: オンライン（Teams）
- 🔗 [ゆるよな Gh-CUG #09（connpass）](https://gh-cug.connpass.com/event/412534/)

※ 内容やタイムテーブルは、変更になる場合があります。最新の情報は、各 connpass のページを確認してください。
