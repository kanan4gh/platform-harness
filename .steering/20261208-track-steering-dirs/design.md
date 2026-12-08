# 設計書

## アーキテクチャ概要

正典(`platform-harness`)の `.gitignore` は、配布物の `.gitignore` の元でもある。v1.8.0 から、配布物は manifest の許可リスト(`include_paths`)で作られ、`.steering/` は `example/` の3ファイルだけが配布される。そのため、「過去の作業記録を配布しない」役割は許可リストが担っており、`.gitignore` の除外は要らない。

```
変更前: 正典 .gitignore(.steering/* を除外) --[変換: ブロックを消す]--> 配布物 .gitignore
変更後: 正典 .gitignore(除外なし)            --[変換なし]-------------> 配布物 .gitignore
                 └ 過去の作業記録を配布しない役割: include_paths(変更なし)
```

## 決めること(石原さんの承認で確定する)

**選択の結果(2026-12-08、ステップ4.5の質問への回答)**: 決めること1は **1-A**、決めること3は **(a)**、決めること5は**推奨(今の正典に合わせて直す)**。決めること2・4は下記のとおり。

### 決めること1: `.gitignore` の扱い

| 案 | 内容 | 配布物の `.gitignore`(v1.9.0 と比べて) |
|---|---|---|
| **1-A(推奨)** | ブロックの3行と、その直前の空行を消す。前後の節は空行1行で区切る | ignore の規則は同じ。**空行が1行減る**(v1.9.0 は変換の結果、空行が2行続いていた) |
| 1-B | ブロックの3行だけを消し、空行を2行残す | **バイト単位で一致** |
| 1-C | ブロックを「`.steering/` は追跡する(AGENTS.md)」という説明のコメントに置き換える | コメントの行が増える |

推奨は 1-A である。1-B のバイト一致は、v1.9.0 の変換が残した余分な空行を、正典の側に持ち込むことで得られる。1-C のコメントは、ignore の規則がないことを説明するだけで、配布物にも入る。規範の正は `AGENTS.md` にあるため要らない。

### 決めること2: manifest の変換

`transformations` の1つ目(`path: .gitignore`、`replace_exact_once`)を削除する。ほかの項目(`include_paths`、`.gitignore` 自体の配布など)は変えない。正典からブロックが消えると、この変換は `old` が見つからずに生成を失敗させるため、残す案はない。

確認: 使い捨てのクローンで、本ブランチのコミットに一時タグを付けて配布物を生成し、v1.9.0 のタグから生成した配布物(生成済み、`8dd7733`)と比べる。`.gitignore` はバイト単位で比べ、違いを記録する。

### 決めること3: ローカルにだけある7つのステアリング(最終判断は石原さん)

事実は requirements.md の「調査結果」の表のとおり(7つ、19ファイル、1,809行、すべて完了済みの旧形式、lint は通る、ホームのパスが1件ある(追跡済みの文書にも同じものがある))。

| 案 | 内容 | 利点 | 欠点 |
|---|---|---|---|
| **(a) この PR で追跡に入れる(推奨)** | 起動元からworktreeへコピーし、**別のコミット**にする(修正のコミットと分ける) | `AGENTS.md` の「履歴として保持」に沿う。除外の不具合で失われかけた記録を、除外をなくす PR で回収でき、因果が1つの PR にまとまる | PR の差分が約1,800行増える(コミットを分けてレビューしやすくする)。パス判定の基準2を満たさなくなる |
| (b) 入れずに、そのまま残す | 起動元のディスクにだけ残る | PR が小さい | 除外がなくなると、起動元で `git status` に未追跡として出続ける。ディスクが失われれば記録も失われる(U6 と同じ) |
| (c) 別の PR で入れる | 本 PR のマージ後に、記録だけの PR を作る | 修正の PR を小さく保てる | PR とレビューが1回増える。それまでは (b) と同じ状態 |

(a) の場合、ホームのパスは書き換えない(過去の記録をそのまま残す。同じパスは追跡済みの文書にもある)。書き換えを望む場合は、計画の修正で指示してもらう。

### 決めること4: 手順書・アダプタの記述

`git add -f`・`add --force` の記述や前提は、手順書とアダプタにない(requirements.md「背景」)。**変更しない。**

### 決めること5: 配布のテスト(`tests/distribution/test_template_distribution.py`)

`STEERING_IGNORE_BLOCK` は、正典の実物ではなく、合成のソースリポジトリのフィクスチャである。正典から除外が消えても、このテストは落ちない。ただし、フィクスチャが「正典の `.gitignore` に `.steering/*` の除外がある」という古い前提を表したままになる。

- **推奨**: フィクスチャの `.gitignore` から steering の除外をなくし、`replace_exact_once` の汎用の確かめには、正典だけにある中立の行(例: `# canonical-only` と `/canonical-only/`)を使う。`test_generated_project_tracks_new_steering_with_plain_git_add` は、変換に頼らずに成り立つことを確かめるテストとして残す
- 代案: フィクスチャを変えない(合成のデータで、変換の仕組みのテストとしては正しい)

実物(正典の manifest と `.gitignore`)の側は、既存の `test_real_manifest_paths_and_transform_preconditions_match_worktree` が、変換の `old` が見つかることを確かめている。変換を外さないまま `.gitignore` だけを直すと、このテストが落ちる。

## コンポーネント設計

### 1. `.gitignore`
- 12〜15行のブロックを、決めること1の形で消す

### 2. `distribution/template-manifest.json`
- `transformations[0]` だけを削除する

### 3. テスト
- `tests/lint/test_steering_tracking.py`(新規): `git check-ignore --no-index` で、`.steering/20991231-new-work/tasklist.md` などの日付付きのステアリングが無視されないことを確かめる。`--no-index` を使う理由は既存の `test_worktree_scan_exclusion.py` と同じ(index にある追跡済みのファイルは、常に「無視されない」と判定されるため)。入れ子の作業ツリーの中のステアリングは、引き続き無視されることも確かめる(既存のテストと重なるが、`.steering/` の規則と入れ子の規則の境界をこのファイルで示す)
- 文書の文言を固定するテストではない(git の ignore の解決という、ツールが実際に使う振る舞いを確かめる)
- `tests/distribution/test_template_distribution.py`: 決めること5

## データフロー

### 配布物の生成
```
1. build_template_distribution.py が tag の tree から include_paths のファイルを取り出す
2. transformations を適用する(.gitignore の変換はなくなる)
3. 出力に書き、.platform-harness-source.json を足す
```

## テスト戦略

### ユニットテスト
- `test_steering_tracking.py`: ignore の解決
- 配布の既存のテスト(合成のフィクスチャを更新)

### 統合テスト(段2で実際に動かす)
- 使い捨てのクローンで配布物を生成し、v1.9.0 と比べる
- 本ステアリングを `-f` なしの `git add` で追加し、`git ls-files` に出ることを確かめる

## 依存ライブラリ

なし

## ディレクトリ構造

```
.gitignore                                         (変更)
distribution/template-manifest.json                (変更: 変換1つを削除)
tests/lint/test_steering_tracking.py               (新規)
tests/distribution/test_template_distribution.py   (変更: フィクスチャ)
.steering/20261208-track-steering-dirs/            (新規: 本ステアリング)
.steering/<7つ>/                                   ((a) の場合のみ、起動元からコピー)
```

## 実装の順序

1. `.gitignore` と manifest を直す(同時に直さないと、実物の manifest のテストが落ちる)
2. テストを追加・更新する
3. (a) の場合、7つをコピーして別のコミットにする
4. 段2で配布物を生成して比べる

## コミットの計画

1. `fix(gitignore): track dated steering directories in the canonical repository`(`.gitignore`、manifest、テスト)
2. (a) の場合: `chore(steering): track seven steering records that were ignored`(7つ)
3. ステップ8: 本ステアリングと振り返り(`Refs` で Issue を参照)

## セキュリティ考慮事項

- (a) の7つは、秘密情報・個人情報のパターンを検査済み(requirements.md)。起動元のファイルは読むだけで、変更・削除しない

## パフォーマンス考慮事項

- なし(lint は既にディスク上の全ステアリングを走査している)

## 将来の拡張性

- WP-B で manifest を触るときに、`.gitignore` の変換を考える必要がなくなる
