# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-20T12:44:44+09:00
- **使用ハーネス**: Codex

## 作業履歴

_記録なし_

## フェーズ1: 同期手順と品質検査の修正（実装フェーズ / ステップ5）

- [x] A1: `docs/derived-projects.md` の outfit-studio 行を更新する
- [x] A2: `docs/procedures/derived-project-rollout.md` のフェーズ5に通常 checkout 更新時の手順を反映する
- [x] A3: `docs/procedures/derived-customization.md` の Codex 行を更新し、`scripts/metered_automation_policy.json` と `tests/lint/test_metered_automation_lint.py` に走査範囲を反映する
- [x] A4: `tests/adapters/test_stop_hook_absence.py` から旧 Kiro 状態の物理的不在条件を外す
- [x] B2: `AGENTS.md` の見出しと `CLAUDE.md`・`docs/procedures/setup-project.md` の参照名を更新する
- [x] B3: `.github/pull_request_template.md` のリンク欄に案内を追加する

## フェーズ2: 4段検証（ステップ6）

- [x] 段1: pytest（700件合格）、ruff、basedpyright、steering lint、外部有料自動化 lint が成功。ハーネス同一性 lint は正典のため正常スキップ。
- [x] 段2: 変換後の配布検証コピーで、Codex の実走査・模擬違反と .agents 欠落、Kiro の旧状態・登録・スクリプトを観察。
  - 正常配布の全6検査が成功し、Codex スキル5件を実走査。模擬違反は対象ファイルと行を表示して exit 1。
  - .agents 欠落時は pytest が想定した2件で失敗し、外部有料自動化 lint と同一性 lint も失敗。ruff・型・steering は成功。変換の検索文と目印は各1件で、変換後もフェーズ5の追記を保持。
  - 旧状態のみは4件合格。登録を追加すると1件失敗し、旧スクリプトを追加すると2件失敗。
- [x] 段3: base からの全差分を独立レビュー。指摘なし。
- [x] 段4: 独立のスペック準拠検証と文書レビューで対象条件を確認。派生カスタマイズ一覧の再測定日を補い、関連53テストが合格。
  - Codex 向けの既存検査を調整する規則は一覧前の共通説明と削除時の判断基準で足りるため、テスト名の再掲は見送った。任意ミラーの無効化状態はマージ後の依頼書記載を採用した。

## フェーズ3: 振り返りとドキュメント更新（ステップ7）

- [x] 対応表を確定。修正済みの永続文書と手順に今回の結果が揃っており、README とその他の永続文書の更新は不要。
- [x] 振り返りとリリース判断を記録。

## 対応表

| # | 直した場所 | 直さなかった理由 |
|---|---|---|
| A1 | `docs/derived-projects.md` の outfit-studio 行 | 該当なし |
| A2 | `docs/procedures/derived-project-rollout.md` フェーズ5 | 旧登録が残った理由は確認できないため、観測と対処だけを記載した。 |
| A3 | `scripts/metered_automation_policy.json`、`tests/lint/test_metered_automation_lint.py`、`docs/procedures/derived-customization.md` の一覧 | 外部自動化ポリシー本文は現行スキルを既に対象にしている。 |
| A4 | `tests/adapters/test_stop_hook_absence.py` の Kiro 旧状態条件 | 該当なし |
| B1 | 変更なし | 承認時に見送り。フェーズ5と add-feature 8-B の G3 実施条件、人が未実施を判断する箇所の整合を次の課題とする。 |
| B2 | `AGENTS.md` の見出しと `CLAUDE.md`・`docs/procedures/setup-project.md` の参照 | 該当なし |
| B3 | `.github/pull_request_template.md` の記録リンク欄 | 該当なし |

---

## 実装後の振り返り

### 実装完了日

2026-12-20

### 計画と実績の差分

**計画と異なった点**:

- 石原さんの承認に従い B2 の見出し参照2箇所と B3 を含めた。レビューで A3 の測定日を一覧の既存注記に反映した。

**新たに必要になったタスク**:

- なし。

**技術的理由でスキップしたタスク**:

- なし。B1 は計画承認で対象外とした。

### 学んだこと

**技術的な学び**:

- 指示面の検査範囲は policy の設定値に加えて実走査と禁止呼び出しの検出で確認できる。フックの実行契約はローカルの旧状態と切り離して検証できる。

**プロセス上の改善点**:

- 通常 checkout 更新の直前までに記録を保存すると、更新後のセッション終了と再開を同期中のエージェントにも適用できる。

### 次回への改善提案

- B1 は G3 要のまま未使用ハーネスを見送るときの判断、証跡、再確認時期を既存ゲートとの接続とともに検討する。

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | Yes |
| 未解決の重大バグ | なし |
| 適切なバージョン種別 | PATCH |

**提案**:

v1.13.3 の変更記録に、派生の走査範囲の統合と通常 checkout 更新時の手順を含める。
