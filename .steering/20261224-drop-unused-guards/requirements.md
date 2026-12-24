# 要求内容

## 概要

WP-Q3 として、効いた記録がなく保守の手間だけが残っている道具3つ（有料自動化の検査、PR のファイルの重なり検査、tasklist の更新を促すフック）を捨て、派生の同期のレビューを、手で直した部分に絞る。方針と決まりは残す。

- **関連Issue**: https://github.com/kanan4gh/platform-harness/issues/93 （新しい Issue は作らず `Refs #93` で参照する）

## G3受け入れの要否判定

- **G3受け入れ**: Claude Code は要、Codex・Kiro は不要。
  - Claude Code: `.claude/settings.json` のフックの登録（PostToolUse）を外し、`.claude/hooks/remind_tasklist_update.py` を消すため。権限（allow・deny・ask）と、スキル・エージェント・コマンドの定義メタデータは変えない
  - Codex: 変えるのは `.agents/skills/add-feature/SKILL.md` の本文と `.codex/README.md` だけで、設定・定義メタデータは変わらない
  - Kiro: 変えるのは `.kiro/README.md` だけで、設定・定義メタデータは変わらない

## 背景

3つの思想（1つの情報は1か所に、責任の分離、軽量に俊敏に）による整理の3回目である。有料自動化の検査は誤検出の記録しかなく、実行も止められない。重なり検査は作ったときのほかに使った記録がない。フックは不具合の修正が4回あり、更新の漏れは `finish` とゲートが止める。task3b の v1.14.0 への同期では、人が書き換えたのは3か所だけだったのに、段3・段4は変更の全体を対象にした。何を捨てるかは石原さんが決めた（2026-12-24）。

## 対象

- **要求の出どころ**: WP-Q3 依頼書、計画前の確認への回答4点（2026-12-24）、Issue #93
- **対象の ID**: なし
- **分岐元**: `c0a52600cf9ad9984fa8d8fe77dfeeddf56ed903`（着手時の origin/main と一致）

## 範囲の差分

- **追加**: 依頼書の A〜E。依頼書の一覧にない参照のうち、`docs/procedures/steering.md` の「6項目」、`docs/procedures/add-feature.md` のフックの例、`docs/procedures/harness-acceptance.md` の自動検証の表、`tests/lint/test_type_check_scope.py`。空の `.claude/hooks/.gitkeep`（design.md の決定2）
- **除外**: ゲートの tree の記録、`steering_lint.py`・`steering_state.py`・`harness_checksum_lint.py`・同期 CLI の動き、権限の設定、`pyproject.toml`、`uv.lock`、承認ゲート G0〜G4、G3 の要否の基準、`docs/ideas/` と過去の `.steering/`（履歴）、毎回読む手順の短縮（Q4）、リリース、Issue の操作、マージ、派生プロジェクトと配布テンプレートの変更。捨てた検査の代わりになる新しい検査・文書は足さない
- **今回だけの条件**:
  - **S-AC1**: 消したものへの参照が、過去の `.steering/`、`docs/ideas/`、移行の説明のほかに残っていない
  - **S-AC2**: 「従量課金型の自動実行を使わない」決まり、Stop フックがないことの検査、ゲート自身が LLM・GitHub・ネットワークを呼ばないことの検査が残り、規則を崩すと落ちる
  - **S-AC3**: `.claude/settings.json` の差分が、フックの登録の削除だけである
  - **S-AC4**: 変更後の配布物のコピーで、ローカル品質ゲートと `uv run pytest scripts/tests` が成功する
  - **S-AC5**: v1.14.0 の配布物から作った使い捨ての派生に後の版を取り込むと、何も変えていない派生は裁定0で終わってゲートが通り、有料自動化の設定とその差分の記録を持つ派生は、移行の説明のとおりに進めて通る
  - **S-AC6**: `uv run pytest scripts/tests` と `uv run pytest distribution/tests` が成功する
  - **S-AC7**: Claude Code の G3 が、候補コミットで合格する
  - **S-AC8**: `--steering` を付けた最終ゲートが終了コード0で成功し、ログの tree と PR の先頭の `HEAD^{tree}` が一致する。従量課金型 headless mode と GitHub Actions の起動は0件
  - **S-AC9**: テストとスクリプトの文字数、配布物の文字数が減る
  - **S-AC10**: 派生の同期のレビュー範囲の決まりは `derived-project-rollout.md` のフェーズ4だけにあり、`add-feature.md` は1文で参照する。派生の同期以外の作業の決まりは変わらない
  - **S-AC11**: `distill.md` の7に、同じファイルを変える PR の扱い（まとめる・分け直す・共通の部分を先にマージする）と、各 PR を単独でレビュー・ロールバックできることが残り、2段の検査と証跡の決まりがない
  - **S-AC12**: `derived-customization.md` の「落ちる検査」の列が、対象を1つずつ外した実測と一致する

## 確認方法

| キー | 確認方法 | 確かめること |
|---|---|---|
| S-AC1 | エージェントの実機操作、文書レビュー | ファイル名と呼び名（有料自動化lint、非重複検査、リマインド、PostToolUse、6項目）を `git grep` で探し、残りを1件ずつ分類する |
| S-AC2 | 自動テスト、エージェントの実機操作 | `test_stop_hook_absence.py`・`test_command_list_has_no_llm_...`・`test_workflow_structure.py`・`test_harness_acceptance.py` が通る。`/private/tmp` の複製で規則を1つずつ崩して落ちることを `mutation.txt` に残す |
| S-AC3 | エージェントの実機操作 | 分岐元との差分と、JSON の `hooks` 以外のキーの一致を見る |
| S-AC4 | エージェントの実機操作 | 複製に仮のタグを付けて配布物を作り、コピーで両方を動かす |
| S-AC5 | エージェントの実機操作 | 2種類の派生で plan の件数、適用結果、取り込み後のゲートを見る。`settings.json` を変えた派生も、統合後に権限が残りフックの登録が消えることを見る |
| S-AC6 | 自動テスト | 両方を動かす。`distribution/tests` は1回だけ |
| S-AC7 | 人の確認 | 石原さんが `g3-steps.md` に従って対話で行う。`/hooks` にプロジェクトの設定から来るフックがなく、編集を1回許可してフックのエラーが出ない |
| S-AC8 | 自動テスト、エージェントの実機操作 | ログの全文と終了コード、PR の先頭の tree、Actions の実行履歴を照合する |
| S-AC9 | エージェントの実機操作 | 前後を同じ方法で数える |
| S-AC10 | 文書レビュー | 段4で、決まりの重複と、ほかの作業への影響がないことを見る |
| S-AC11 | 文書レビュー | 段4で、残す2点と消す決まりを照らす |
| S-AC12 | エージェントの実機操作 | 配布物の複製から表の対象を1つずつ外し、ゲートの各検査を動かして表と比べる |
