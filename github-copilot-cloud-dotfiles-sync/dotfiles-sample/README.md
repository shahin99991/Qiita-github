# dotfiles（デモ用のサンプル）

Copilot in the cloud の dotfiles 同期を試すための、ダミーの `.copilot` ディレクトリです。

- `.copilot/copilot-instructions.md`：個人用の指示（印として 🧳 を付けさせる）
- `.copilot/skills/repo-tour/SKILL.md`：リポジトリの構成を5行で説明する skill
- `.copilot/agents/readonly-explainer.agent.md`：読み取り専用の custom agent

Copilot は、`.copilot` がルートにある dotfiles リポジトリを、**リポジトリ全体**ごとサンドボックスのホームにコピーします。
この README も、サンドボックスの `~/README.md` に入ります。秘密情報は置かないでください。
