# タスクリスト

## 作業状態

- **状態**: complete
- **状態更新日時**: 2026-12-16T05:47:52+09:00
- **使用ハーネス**: Codex

## 作業履歴

_記録なし_

## フェーズ1: Python の既定選択（実装フェーズ / ステップ5）

- [x] .python-version を追加し、distribution/template-manifest.json の配布対象・必須・混在ゾーンに登録
- [x] derived-customization.md の統合規則と derived-project-rollout.md の同期時の参照を更新し、派生への影響を記録

## フェーズ2: 共通手順（実装フェーズ / ステップ5）

- [x] add-feature.md、setup-project.md、distill.md、review-docs.md、validate-implementation.md、steering.md の対応箇所を中立化
- [x] 既存アダプタ本文と harness-acceptance.md を照合し、対応表を実績で更新。既存の手順検査に影響がある場合のみ最小更新

## フェーズ3: 4段検証（ステップ6）

- [x] 段1: pytest、ruff、basedpyright、steering と外部有料自動化の lint、ハーネスチェックサム検査
  - pytest 702 件合格、ruff 合格、basedpyright エラー・警告 0 件。steering と外部有料自動化の lint は合格。チェックサム比較は正典の所定のスキップ。
- [x] 段2: 一時領域で配布物を生成し、新規コピーで版指定なしの uv run と別版を必要とする派生のケースを観察。変換後の手順と参照を確認
  - 一時リポジトリの試験用タグを正規の生成スクリプトで2回生成し、103ファイルのパス・バイト列・実行ビットが一致した。チェックサム87件に混在ゾーンの .python-version は含まれない。
  - 配布コピーの .venv と uv キャッシュを新規にし、3.14.6 と 3.12.12 の両方が探索可能な状態で版指定なしの uv run --no-sync が 3.12.12 を選んだ。requires-python が >=3.14 で .python-version が 3.14 の一時ケースでは 3.14.6 を選んだ。このケースでは版選択を確認した。
  - 変更対象の共通手順の本文と、変換後の展開手順から統合の規則への参照を照合した。
- [x] 段3: PR base との差分を独立レビューし指摘に対応
  - 版を再選択する場合は統合後の互換範囲と実行要件を両方適用し、範囲や実行要件が変わる場合も同期計画で照合するよう修正した。追加差分も再レビュー済み。
- [x] 段4: ステアリングへの準拠と文書の独立レビューを行い指摘に対応
  - 独立検証で範囲・設計との整合を確認した。文書レビューで G3 の共通規則の重複、対応表の行番号、Kiro の承認選択肢の再掲を指摘された。共通規則への参照と固有の割当に整理し、追加差分を再レビューした。影響範囲の238件が合格した。

## フェーズ4: 振り返りとドキュメント更新（ステップ7）

- [x] 永続ドキュメントと README の更新要否を判断し、必要な更新とレビューを完了
- [x] 実装後の振り返りに検証結果、G3 判定、所要時間、Codex での試行（4回目）、不備、リリース判断を記録

## Python 3.14 が選ばれた原因

- v1.12.2 の正典コミット 86c7a6c と公開済み配布コミット 931ebfda の両方で pyproject.toml と uv.lock が存在し、.python-version は存在しない。requires-python は >=3.12 なので 3.14 も候補になる。 [v1.12.2 の配布検証記録 #107](https://github.com/kanan4gh/platform-harness/issues/107)
- uv はプロジェクトで互換の最初のインタープリターを使用する。明示要求を出す .python-version がなく、システム Python の探索では互換のものが見つかった順に使われる。 [uv のプロジェクト Python](https://docs.astral.sh/uv/concepts/python-versions/#project-python-versions)・[uv の探索規則](https://docs.astral.sh/uv/concepts/python-versions/#discovery-of-python-versions)
- 2026-12-16 JST、uv 0.9.18。v1.12.2 を再生成し、新しい検証コピーで env -u UV_PYTHON -u VIRTUAL_ENV uv run --no-sync python3 -c 'import sys; print(sys.version); print(sys.executable)' を実行した。3.12.12 も探索可能な環境で /opt/homebrew/opt/python@3.14/bin/python3.14 が選ばれ、新規 .venv は 3.14.6 だった。今回の事前再現は版選択まで。#107 に記録された pytest 中断の別原因は未調査。

## 派生への影響

- pyproject.toml と uv.lock は今回の配布差分に含まれない。派生が既存の依存や版の範囲を統合する場合は、引き続き pyproject.toml を統合してから uv.lock を再生成する。
- .python-version は配布必須の混在ゾーンのファイルとなる。新規配布物の既定を設定し、派生の上書きはハーネスゾーンのチェックサム比較にかからない。
- 3.13 以降が必要な派生は、取り込み時に統合済みの requires-python とアプリ要件を見て、互換のある自前の版指定を維持・選択できる。ハーネスの標準検証版は AGENTS.md のとおりで、別の版での品質ゲートの成否は派生側で確認する。

## WP-P8 の対応表

現行 main は 86c7a6c。パスは docs/procedures/ 配下。先頭が .claude/ または .kiro/ のパスはリポジトリルートからの相対パス。

| main の箇所 | 扱い |
|---|---|
| add-feature.md:3、distill.md:3、review-docs.md:3、validate-implementation.md:3 | 各ファイルの冒頭を更新。具体の呼び出し方は .claude/README.md、.codex/README.md、.kiro/README.md と既存の各定義を参照する |
| setup-project.md:3,61 | 各アダプタの割当に委ねるよう setup-project.md の冒頭とステップ1〜6を更新。Claude Code のスキル読み込みは .claude/commands/setup-project.md にある |
| setup-project.md:44 | setup-project.md の承認ゲートで AGENTS.md とアダプタの案内を参照。文書ごとの選択肢と回答待ちを維持。Claude Code はコマンド本文、Codex と Kiro は setup-project スキル本文に承認手段がある。Kiro は場面ごとの選択肢を共通手順から参照するよう更新した |
| steering.md:53,105 | steering.md の「規律の担保」と「最新のステアリング」の選択を中立化。フックの詳細と選択規則への参照は .claude/README.md にある |
| add-feature.md:41–42 | add-feature.md のステップ4を設定の役割で記述。判定規則と記録先は共通手順へ集約し、.claude/commands/add-feature.md のステップ4は共通手順へのリンクと固有ファイルの対応を示す。既存の G3 検査をこの分担に合わせた |
| harness-acceptance.md:20–22,106–137,160 | 維持。実セッションごとの起動、権限の観察、付与した信頼の後片付けに固有の操作が必要 |
| .kiro/skills/add-feature/SKILL.md:16–18 | 記録のみ。段3の独立レビューの割当と作業ツリー分離の実装差は今回の文書中立化と別のため |
| .claude/commands/add-feature.md:208 | 記録のみ。レビュー機能が使えない環境での段3フォールバックは今回の G3 の記述と別のため |
| .claude/skills/steering/SKILL.md:9–15 | 記録のみ。単独呼び出しのガード案内は今回のリマインドの記述と別のため |

---

## 実装後の振り返り

### 実装完了日

2026-12-16

### 計画と実績の差分

- レビューで .claude/commands/add-feature.md と .kiro/skills/setup-project/SKILL.md の本文も更新した。今回扱う G3 判定規則と承認選択肢の記述を共通手順に集約するため。
- G3 は不要。アダプタ構成・定義メタデータ、権限、フックの登録・実装を変更せず、Python の選択と文書本文を調整した。
- 新たな依存、永続的なプロダクト設計や README の更新、技術的スキップはなし。

### 学んだこと

- 3.12 と 3.14 が共存する環境でも、uv の版指定ファイルとプロジェクトの互換範囲を独立して扱うと、配布直後の既定と派生の実行要件を両立できる。
- 共通の判定規則を参照させるときは、既存検査も規則の所有元とアダプタの割当に合わせる。今回追加した文言固定テストは 0 件。

### Codex での試行（4回目）

- 依頼書の実行条件は GPT-6.2 Sol、推論 medium。開始は 2026-12-16 05:33 JST。使用量は石原さんが計画承認前と PR 作成後の /status で記録する。
- 計画の承認は初回と、Issue 参照の補足を反映して再提示した後の2回。コミット本文と PR 本文は Refs #107 と Refs #93 を使う。
- 振り返り時点でサンドボックス外実行の指定は9回。読み取り2回（uv の一覧、basedpyright）、作業ツリーへの書き込み7回（fetch、worktree、変更前の版選択再現、uv sync、pytest、ruff、配布コピー生成と版選択）、外部への書き込み0回。うち5回は既存の許可規則に該当する。許可済みの呼び出しで確認画面が出たかは判別できない。
- 最終品質ゲート、コミット、push、PR 作成までの回数は作業完了後に approvals.md と report.md で集計する。

### 次回への改善提案

- 検証コピーに新しい仮想環境が作られる時点で、選ばれた Python の版を観察すると、依存関係の検証と版選択の問題を切り分けられる。

### リリース判断

| 観点 | 評価 |
|---|---|
| ユーザー価値のあるまとまりか | Yes |
| 未解決の重大バグ | なし |
| 適切なバージョン種別 | PATCH |

修正を新規派生へ届けるには正典のリリースと配布側の更新が必要。v1.12.2 の次がこの修正のみなら v1.12.3 が候補。既存派生は同期時に新しい版指定と自分の Python 要件を照合する。
