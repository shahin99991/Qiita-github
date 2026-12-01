# VS Code 1.147 Model routers デモ手順と撮影メモ

記事 [article-qiita.md](./article-qiita.md) に入れる実機スクリーンショットの撮影手順です。
画像は記事に URL だけ書いてあります。撮影して `images/` に**同じファイル名**で置き、push すれば表示されます（記事側の書き換えは不要）。

## 撮影が必要な画像（一覧）

| ファイル名 | 撮るもの | 記事内の位置 | 優先度 |
| ---------- | -------- | ------------ | ------ |
| `demo-01-enable-model-router.png` | 設定画面で `chat.copilot.modelRouter.enabled` をオンにした状態 | 試してみる手順 1 | 中 |
| `demo-02-model-picker-routers.png` | モデルピッカーの **Routers** タブ（Create a Router / New Router が見える） | Model routers でできること | 高 |
| `demo-03-router-details.png` | ルーターの **Details**（route・モデル・effort・switching・ファイルへのリンク） | 試してみる手順 5 | 高 |
| `demo-04-routing-line-quick.png` | 軽い質問で quick route が選ばれた **routing line** | 試してみる手順 6 | 高 |
| `demo-05-routing-line-deep.png` | 重い依頼で build（deep）route が選ばれた **routing line** | 試してみる手順 6 | 高 |
| `demo-06-routing-decisions.png` | routing line のピルを開いた「routing decisions」チャット（各 route のスコア） | 試してみる手順 7 | 中（Insiders 限定） |
| `demo-07-credit-hover.png` | 回答へのホバーで出るクレジット消費（できれば Session Info の Session Cost も） | 試してみる手順 8 | 中 |
| `demo-08-compare-models-hover.png` | セッション一覧で比較にホバーして出る「Original comparison settings」 | Model comparison の改善 | 中 |

撮れなかった画像は、記事の該当する `![...](...)` の1行を削除してください（文章だけで成立するようにしてあります）。
`img-00` 〜 `img-05` は生成済みの解説画像なので、撮影は不要です。

## 撮影前のチェック

- [ ] 個人情報・API キー・トークン・**社内のリポジトリ名やブランチ名**が映り込んでいない
- [ ] 通知、ブラウザのタブ、メニューバー、ユーザー名（`~/.agents/` のパスにユーザー名が出る場合）にも注意する
- [ ] ダークテーマ、ウィンドウ幅は広め（routing line が切れないように。Insiders では幅が狭いとモデル名が隠れる報告あり: microsoft/vscode#351178）
- [ ] 撮影用に**公開してよい小さなリポジトリ**を用意する（`agent-automation-demo` などでもよい）
- [ ] 保存するファイル名は ASCII のみ（日本語・スペースは URL で壊れやすい）
- [ ] VS Code は **1.147 以降**（`Help > About` で確認）。Stable / Insiders のどちらかをメモしておく
  - バージョン: ____________（Stable / Insiders）
  - OS: ____________

## 準備

1. VS Code を更新する（`Check for Updates`）。デモ 4（決定のスコア）は **Insiders** が必要な可能性があるので、両方入れておくと安心
2. `settings.json` に次を入れる

   ```json
   {
     "chat.copilot.modelRouter.enabled": true
   }
   ```

3. 設定を反映するため、Agents ウィンドウを開き直す（`Developer: Reload Window`、または VS Code を再起動）
4. 撮影用リポジトリを開き、Agents ウィンドウ（`Chat: Open Agents window` または `code --agents`）を開く
5. 使えるモデルを確認する。ルーターに書くモデルは、**自分のアカウントで使えるもの**にする
   - 使えるモデル名のメモ: ____________（`/model-router` が `check_model_router` で一覧を出してくれる）

## デモ 1: 設定を有効にする（demo-01）

1. `Ctrl+,`（Mac は `Cmd+,`）で設定を開き、検索欄に `modelRouter` と入力する
2. `chat.copilot.modelRouter.enabled` をオンにする
3. 📸 **撮影タイミング**: チェックが入った状態の設定画面。`chat.copilot.modelRouter.decisionModel` が一緒に見えたら、それも入れる（Insiders のみ）

## デモ 2: ルーターを `/model-router` で作る（demo-02）

1. Agents ウィンドウで、ローカルのフォルダーを開き、**Copilot** のチャットを**新しく**始める
2. モデルピッカーを開く
3. 📸 **撮影タイミング①（demo-02）**: **Routers** タブを開いて、**Create a Router**（すでにルーターがあれば **New Router**）が見えている瞬間
4. **Create a Router** を選ぶと、入力欄に `/model-router` が入る。続けて次を書いて送る

   ```text
   /model-router Use a reasoning model for debugging and multi-file changes, and a faster model for small edits. Choose models available to my account. Add switching: auto.
   ```

5. スキルがファイルを作る。承認ダイアログが出たら内容を確認して許可する
6. 作られたファイルを開き、次の点を確認する（記事の説明と合っているか）
   - 置き場所: `~/.agents/model-routers/<name>.model-router.yaml`（Windows は `%USERPROFILE%\.agents\model-routers\`）
   - `routes` が 2 つ以上あるか、`when` が「仕事の種類」で書かれているか
   - `switching: auto` が入っているか
7. 記録: 生成された YAML を、ここに貼っておく（記事の例と比べる）

   ```yaml
   （貼り付け）
   ```

> 手でファイルを作る場合は、記事の「Daily Driver」の例を、使えるモデル名に変えて `daily.model-router.yaml` として保存してください。保存して数秒で、モデルピッカーに反映されます（リロード不要）。

## デモ 3: ルーターの Details を見る（demo-03）

1. モデルピッカーの **Routers** タブを開き、作ったルーターが出ているか確認する（警告アイコンが付いていたら、内容を読んで直す）
2. ルーターの **Details** を開く
3. 📸 **撮影タイミング**: route ごとのモデル・effort・コンテキストサイズ、`switching` の有無、ファイル名のリンクが見えている状態
4. ルーターを選択する

## デモ 4: 軽い依頼と重い依頼を送る（demo-04, demo-05）

目的は、「依頼の種類によって route が変わること」と、「回答のモデルが routing line と一致すること」を見せることです。

**重要**: `switching: auto` でない場合、route は最初のメッセージで決まります。まず **別々の新しいチャット**で、1通目に送って確認してください。

### 4-1. 軽い質問（demo-04）

1. 新しいチャットで、ルーターを選ぶ
2. 次を送る（ファイルは変更させない）

   ```text
   この README の最初の見出しは何？ 一文で答えて。
   ```

3. 回答の上に、`〇〇 picked its quick route on …` のような routing line が出ることを確認する
4. 📸 **撮影タイミング**: routing line と回答、回答フッターのモデル名が1画面に入っている状態

### 4-2. 重い依頼（demo-05）

1. **別の新しいチャット**で、ルーターを選ぶ
2. 次のような、複数ファイルにまたがる依頼を送る

   ```text
   このリポジトリの TODO を一覧にして、優先度をつけた改善計画を作って。まだコードは変えず、計画だけ出して。
   ```

3. routing line に deep（build）route が出ることを確認する
4. 📸 **撮影タイミング**: routing line が見えている状態
5. 記録: どの依頼が、どの route・モデル・effort に振られたか

   | 依頼 | 選ばれた route | モデル | effort | 期待どおり？ |
   | ---- | -------------- | ------ | ------ | ------------ |
   | ____ | ____ | ____ | ____ | ____ |
   | ____ | ____ | ____ | ____ | ____ |
   | ____ | ____ | ____ | ____ | ____ |

   この表の内容を、記事の「試してみる手順」にある `[TODO]` コメントの場所へ、表として書く。

### 4-3. `switching: auto` を確かめる（記事の裏取り）

1. 同じチャットで、続けて次を順に送る（`switching: auto` が入っているルーター）

   | 順 | 依頼 | 期待する動き |
   | -- | ---- | ------------ |
   | 1 | `この正規表現 ^\d{3}-\d{4}$ は何にマッチする？ 一文で。` | quick |
   | 2 | `続けて` | route は変わらず、routing line も出ない |
   | 3 | `同時実行に強い保存層の設計を、トレードオフ込みで考えて。コードはまだ書かないで。` | deep に移る（移らない場合は、もう少し重い依頼にして再試行） |

2. 3 で移らなかった場合は、何回目で移ったかを記録する（microsoft/vscode#351175 のテスターは、約5回かかったと報告している）
   - 移るまでの回数: ____________
3. 結果が記事の説明と違ったら、記事の「まだ荒削りなところ」の①を、自分の結果に合わせて書き換える

## デモ 5: 決定のスコアを見る（demo-06・Insiders）

1. Insiders で、`switching: auto` のルーターを選び、チャットで依頼を送る
2. 回答の上の routing line（ピル）を選ぶ
3. 「〇〇 routing decisions」という読み取り専用チャットが開く。各 route のスコアが見えることを確認する
4. 📸 **撮影タイミング**: スコアの表と、`This turn` の印が見えている状態
5. Stable で出ない場合は、`demo-06` の画像を記事から削除し、本文の「Insiders で入った変更」の表の記述が「Insiders のみ」で通じるかを確かめる

## デモ 6: クレジットを確かめる（demo-07）

1. 回答にマウスを重ね（ホバー）、そのターンのクレジット消費が出ることを確認する
2. チャット入力欄の**コンテキストウィンドウのコントロール**を選び、**Session Info** の **Session Cost** を見る
3. 📸 **撮影タイミング**: ホバーのクレジット表示。Session Info も同じ画像に入れられれば入れる
4. （任意・記事の裏取り）同じ依頼を、ルーター・単体モデル（重いほう）・Auto の3通りで別セッションに流し、クレジットを記録する

   | 方法 | 依頼 | クレジット | 所要時間 | 手戻り |
   | ---- | ---- | ---------- | -------- | ------ |
   | ルーター | ____ | ____ | ____ | ____ |
   | 単体（重いモデル） | ____ | ____ | ____ | ____ |
   | Auto | ____ | ____ | ____ | ____ |

   > クレジットが「表示されない」場合は、ゼロではなく**不明**として扱う（公式ガイドの注意）

## デモ 7: Model comparison の改善を撮る（demo-08）

1. Agents ウィンドウで、**New** > リポジトリを選び、モデルピッカーの **Compare Models**（天秤のアイコン）を選ぶ
2. 2つ以上のモデルを追加する（同じモデルを effort 違いで追加してもよい）。判定役を付けたいなら **Configure Judge** も設定する
3. **Compare Models に Fusion が出るかを確認する**（記事の「Model comparison の改善」で、公式ドキュメント同士の食い違いを書いている。結果をここに記録する）
   - Fusion の選択肢: 出た / 出なかった
   - Auto の選択肢: 出た / 出なかった
4. 軽い依頼で **Run N Attempts** を実行する

   ```text
   README の誤字を探して、見つけた箇所だけを直して。他のファイルは変えないで。
   ```

   > 注意: リポジトリでの比較は、worktree のセッションが **Allow all**（承認なし）で動く。撮影用の使い捨てリポジトリで行う
5. セッション一覧で、作成された比較にマウスを重ねる
6. 📸 **撮影タイミング**: **Original comparison settings** のホバーが開いて、リポジトリ・隔離方式・ベースブランチ・各試行のモデルと effort が見えている状態
7. 記録: 判定のスコアカードに、時間とトークン量は出たが、クレジットは出なかったか
   - スコアカードの内容: ____________

## 撮影後のチェック

- [ ] 画像を `images/` に置いた（ファイル名は一覧と完全一致）
- [ ] 個人情報・社内情報が写っていないか、拡大して確認した
- [ ] 記事の `[TODO]` コメントを、自分の結果で書き換えた
- [ ] 記事冒頭の HTML コメント（公開前 TODO）を、すべて消化して削除した
- [ ] `git add` → `commit` → `push` して、raw URL で画像が表示できることを確認した

  ```bash
  curl -sI https://raw.githubusercontent.com/shahin99991/Qiita-github/main/vscode-1-147-model-routers/images/demo-02-model-picker-routers.png | head -1
  ```

  `HTTP/2 200` が返れば OK です。

## 参考（撮影前に読んでおくとよいもの）

- [AI language models in VS Code（Use model routers）](https://code.visualstudio.com/docs/agent-customization/language-models#_use-model-routers)
- [microsoft/vscode#349730 Model routers（追跡 Issue）](https://github.com/microsoft/vscode/issues/349730)
- [microsoft/vscode#351045 Test: Model router decisions in chat（テスト手順）](https://github.com/microsoft/vscode/issues/351045)
- [Compare model results](https://code.visualstudio.com/docs/agents/run/compare-models)
- [Compare and choose models for your coding tasks](https://code.visualstudio.com/docs/agents/guides/choose-a-model)
