# 設計書

> [design.md の書き方](../../docs/procedures/steering.md#designmd-の書き方)

## 決定事項

### 作業ツリーの tree を一時領域で求める

- Git が解決した作業ツリーのルート、index、Git ディレクトリ、共通 Git ディレクトリ、オブジェクトパスを使う。開始時に参考情報の HEAD と tree を取得し、6項目がすべて成功した直後に tree を再取得する。
- 作業ツリー外の一時領域へ実 index をコピーし、初回などで index がなければ未作成の一時 index を指定する。`GIT_INDEX_FILE` と `GIT_OBJECT_DIRECTORY` を一時領域へ向け、実オブジェクトは alternate として参照する。作業ツリーのルートから `git add -A` と `git write-tree` を実行する。Git のステージ規則を利用するため、強制追跡済みの無視対象や削除にも通常の Git と同じ規則が働く。
- split index は、コピーだけでは Git が実 `sharedindex.*` の更新時刻を書き換えることを一時リポジトリで確認した。共有 index の写しと HEAD を持つ一時 Git ディレクトリでコピーを通常の index に展開し、`core.splitIndex=false` で一時 index を更新する。一時 index を扱う Git 呼び出しでは fsmonitor と Git フックを無効にし、実 Git ディレクトリへの補助的な書き込みを避ける。
- `steering_lint.py` の環境分離を参考に、Git が列挙するリポジトリ固有の環境変数と `GIT_NAMESPACE` を tree 取得時だけ除く。実リポジトリの設定と Git の除外規則は参照する。トレースの出力先にも書き込まないよう、補助処理の Git トレースを無効にする。6項目の runner と引数を保つため、Git 処理は専用の補助関数に置く。別ファイルへの共通化は既存の steering lint まで変更範囲が広がるため見送る。
- 外部 clean/process フィルターが候補パスに設定されている場合は、フィルターによる実リポジトリへの書き込み等を避けるため、その時点の tree を取得不可として扱う。組み込みの属性変換とステージ規則は Git 本来の処理を使う。Git 障害や一時領域の入出力エラーも取得不可として表示し、6項目の合否を維持する。作業途中で失敗した場合も一時領域は片付ける。
- HEAD だけの表示ではゲート後にコミットする変更が漏れる。`HEAD` を一時 index の起点とするとステージ済みの追跡状態が漏れる。ファイル一覧と内容を独自にハッシュすると Git の属性・無視規則・tree 構造と二重管理になる。
- 更新が要る永続文書はなし。照合の説明は steering 手順の「最終ゲート」の箇条に置く。

### ログ形式

既存の各検査と総合結果の行を維持する。次は追加行だけの例で、`<head>` と `<tree>` は実際には完全な SHA が入る。同じ tree が開始・終了で取れたときは、最後の行に検査した tree を示す。

| 場面 | 開始時 | 6項目成功後の末尾 |
|---|---|---|
| 通常 | `local quality gate: HEAD commit: <head>` / `local quality gate: starting worktree tree: <tree>` | `local quality gate: checked worktree tree: <tree>` |
| 初回コミット前 | `local quality gate: HEAD commit: none (before first commit)` / `local quality gate: starting worktree tree: <tree>` | `local quality gate: checked worktree tree: <tree>` |
| Git リポジトリ外など | `local quality gate: HEAD commit: unavailable (<reason>)` / `local quality gate: starting worktree tree: unavailable (<reason>)` | `local quality gate: checked worktree tree: unavailable (start: <value>; end: <value>)` |
| 内容が変化 | `local quality gate: HEAD commit: <head>` / `local quality gate: starting worktree tree: <old>` | `local quality gate: worktree tree changed during checks (start: <old>; end: <new>)` |

一方だけ取得できた場合も末尾で両方の結果が分かる。検査が失敗した場合は従来どおりその項目で停止し、成功を示す末尾の行は出さない。

## 新しい依存

なし。Python 標準ライブラリと既存の Git を使う。

## 実装上の注意

- 取得するのは開始時と終了時の値であり、検査中に変更されて元に戻ったケースを検出する仕組みではない。
- 最終ゲートのログとコミット後の照合結果は作業ツリー外へ保存する。add-feature ステップ8の実行手順はそのまま適用する。WP-P18 のコミット・PR の参照は依頼書に従って `Refs #93`。
