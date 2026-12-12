# 設計書

> **決定事項だけを書く**: 永続文書(機能設計・アーキテクチャ・リポジトリ構造など)にある構成は書き写さず、参照する。実装の順序は tasklist.md のフェーズの順で表し、ここには書かない。

## 決定事項

### 決定1: 状態の規則に「凍結・置き換えなら、どの状態からでも人の裁定で `excluded`」を足す(依頼書の C)

- **決定**: `docs/derived-projects.md` の State の節の図に、どの状態からでも凍結・置き換えで `excluded` へ移る枝を1行足し、規則の箇条に1項を足す。趣旨は「凍結・置き換えで同期をやめる場合は、どの状態からでも人の裁定を `Decision / next action` に記録して `excluded` にしてよい。`Strategy` も `excluded`、`Priority` は `-` にし(既存の `excluded` 行にそろえる。段4の文書レビューの推奨2)、`Last source` は同期をやめた時点の記録として残す」。既存の「`decision-required` は人の裁定を記録して `candidate` または `excluded` へ遷移する」は変えない(B はこの規則に当たる)
- **理由**: State を見ただけで同期の対象かどうかが分かるようにするため(上位の見立て)。`synced` のまま Decision に凍結を書くと、State の `synced` は「次回の対象指定を待つ」(State の節の規則)と読め、次の同期の候補に数えられてしまう。`Last source` を残すことで、凍結した時点の版は失われない
- **却下案**: 規則を変えず、neo を `synced` のまま Decision に凍結を書く案。台帳の変更は行だけになり記録例外(軽量パス)に近づくが、State と Decision が食い違い、State で同期の対象を絞る読み方ができなくなるため却下した
- **更新が要る永続文書**: `docs/derived-projects.md`(State の節)。Strategy の表の `excluded` の意味(「重複コピー、配布資産等」)は「等」で凍結・置き換えを含むと読めるため変えない。手順書(`docs/procedures/derived-project-rollout.md`)は台帳の状態の規則を写していない(`excluded` に触れない)ため変えない

### 決定2: neo の Local caution は1文にまとめる

- **決定**: 「凍結のため同期しない。v1.7.0 時点の差分の記述は、この行の変更前の版(git 履歴)にある」の趣旨の1文にする
- **理由**: Local caution は次の preflight のための参考情報(State の節の規則)であり、同期しない行では読む場面がない。詳細は git 履歴(main の 126c001 の版)と neo PR #48 に残り、失われない。残すと、凍結した行に同期の注意が並び、同期の対象と読み違える
- **却下案**: そのまま残す案。情報は失われないが、上の読み違いの理由で却下した

### 決定3: project-ouroboros の Last inspected は 2026-12-13 にし、確かめた範囲を Decision に書く

- **決定**: `Last inspected` を 2026-12-13 にする。Decision に、2026-12-13 は GitHub の metadata だけを確かめた(archive されていない、最終 push は 2026-07-07 で前回の確認日 2026-07-15 より前)こと、中身とローカルの checkout は確かめていないことを書く
- **理由**: 2026-12-13 に GitHub の metadata を実際に確かめ、裁定を記録した。日付を古いまま残すと裁定の日が行から読めない。確かめた範囲を書くことで、中身を確かめたと誤読されない。Local caution(「localはfeature branch上」)は 2026-07-15 時点の記述で確かめていないため変えない
- **却下案**: 2026-07-15 のまま残し、Decision に裁定日を書く案。行の日付と裁定の日がずれ、`Last inspected` の列で最後に手を入れた日を探せなくなるため却下した

## 新しい依存

なし

## 実装上の注意

- 台帳の形の検査(`tests/procedures/test_derived_project_rollout.py`)は列・値の集合・`Last source` と日付の書式と、既存の規則の文言(「`decision-required`は人の裁定を記録」等)を確かめる。既存の文言は消さない。新しい文言を固定するテストは足さない
- 表のセルに `|` を書かない(検査が列を `|` で分けるため)
