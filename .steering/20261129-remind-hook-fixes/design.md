# 設計書

## 確認した事実(2026-11-29)

| 項目 | 結果 | 確認方法 |
|---|---|---|
| 不具合1 | `/usr/bin/python3`(3.9.6)では57行目で `TypeError` になり、終了コード1 | 模擬のイベントで直接実行 |
| `CLAUDE_PROJECT_DIR` | worktree に入っても起動元のまま。**起動されるスクリプトも起動元の checkout のもの** | 公式ドキュメント(worktrees) |
| 不具合2 | worktree の `.steering/` に書いたとき、起動元の `edit_count.json` の更新時刻が変わり(06:22:33 → 06:56:24)、worktree に `state/` はできなかった | このセッションで実際に動いたフック |
| イベントの `cwd` | 存在する。worktree に追従するが、`cd` でも変わる | 公式ドキュメント(hooks、worktrees)。実際のイベントの JSON は記録していない(記録にはフックの登録の変更が必要なため) |
| `tool_input.file_path` | Edit と Write では常に絶対パス | 公式ドキュメント(hooks)の PreToolUse の節。PostToolUse の節の記述は未確認 |
| `ast.parse(feature_version=(3, 9))` | `match` と `except*` は検出するが、注釈の `X \| None` は検出しない | Plan エージェントの報告。実装時にテストで確かめる |
| このフックで 3.10 以上が必要な箇所 | 注釈の `\|` の1か所だけ。`match` や、3.10 以降の標準ライブラリは使っていない | コードを読んで確認 |
| `.codex/hooks/`、`.kiro/hooks/` | Git 管理下のファイルはない。起動元に古い `__pycache__` と、`.codex/hooks/` に空の `state/` がある | `git ls-files`、`ls` |
| フックと状態ファイルの扱い | `.claude/hooks/state/` は `.gitignore` の対象。フックとテストは配布 manifest に記載済み | ファイルを読んで確認 |

## 方針と選択肢

### A. 不具合1の直し方: `from __future__ import annotations` を追加する

`scripts/*.py` と同じ方法である。`Optional[...]` に書き換える案は、先例と書き方がそろわず、別の注釈で再発しやすいため採らない。

### B. ルートの決め方: 起動元と同じリポジトリに属する、最寄りの作業ツリー

`CLAUDE_PROJECT_DIR` で**どのリポジトリか**を決め、`file_path` で**どの作業ツリーか**を決める。同じリポジトリかどうかは、git の共通ディレクトリ(common dir)が一致するかで判定する。git コマンドは起動せず、`.git` と `commondir` のファイルを読む。

| 案 | 判断 |
|---|---|
| **B1. common dir の照合** | **採用**。内側・外側の worktree と無関係のリポジトリを同じ照合で区別できる。submodule には、C の2の規則を加える。`.git` の配置に依存する十数行が増える |
| B2. `.steering/` を持つ最寄りの祖先 | 不採用。`.steering/` がない内側の worktree で、起動元の `.steering/` を拾う。無関係のリポジトリに状態ファイルを書くおそれもある |
| B3. `.git` を持つ最寄りの祖先 | 不採用。短く書けるが、submodule で止まり、無関係のリポジトリに状態ファイルを書くおそれがある |
| B4. `git rev-parse` | 不採用。編集のたびにプロセスを起動し、git の有無や環境変数に左右される |
| B5. イベントの `cwd` | 不採用。`cd` で変わり、編集したファイルの作業ツリーと一致するとは限らない |

### C. フォールバックと「範囲外では何もしない」の両立

依頼書の「見つからなければ `CLAUDE_PROJECT_DIR` を使う」と「範囲外では何もしない」は、そのままでは両立しない。範囲外のファイルも起動元の編集として数えてしまうためである。次のように使い分ける。

1. 起動元は `CLAUDE_PROJECT_DIR` とし、未設定ならプロセスの cwd とする(現行と同じ)
2. 起動元の common dir が分かるときは、B の照合だけで決める。別リポジトリの `.git` が見つかったら、そこで止めて何もしない。通り過ぎるのは、起動元の common dir の `modules/`(worktree ごとの `worktrees/<名前>/modules/` を含む)を使う submodule だけである
3. 起動元に `.git` がないとき(git 管理外など)は、ファイルが起動元の配下にあれば起動元をルートとし、なければ何もしない。途中に別の `.git` があれば何もしない
4. `.git` が不正なとき、または `gitdir` の参照先がないときは、外側を探さず何もしない(起動元の `.git` が不正な場合も同じ)

**動作の変更**: メモリ、一時ファイル、別リポジトリ(派生プロジェクトの clone を含む)の編集は、数えなくなる。現行では、起動元に未完了のステアリングがあれば数えている。

**既知の制限**: リポジトリのサブディレクトリから起動すると 3 になるため、外側の worktree は対象外になる。

### D. 状態ファイルの置き場所: 決めたルートの下

| 案 | 判断 |
|---|---|
| **D1. 決めたルートの `.claude/hooks/state/`** | **採用**。作業ツリーごとにカウントが分かれ、並行作業で混ざらない。worktree を消せば一緒に消える。`check()` を変えずに済む。`.gitignore` の対象なので差分に出ない |
| D2. 起動元に置く | 不採用。ルートごとのキー、削除済み worktree の掃除、同じファイルへの同時書き込みへの対処が必要になる |

### E. 再発の検出: 静的検査と実行の両方

| 案 | 判断 |
|---|---|
| E1. `/usr/bin/python3` での実行だけ | 不採用。3.9 がない環境(devcontainer など)では検出できない |
| E2. 静的検査だけ | 不採用。標準ライブラリの非互換など、実行時の問題を検出できない |
| **E3. 両方** | **採用** |

- 静的検査だけでは、新しい書き方の f-string や 3.10 以降の標準ライブラリなどを検出できない。README にもそう書く
- 静的検査は、`.claude/hooks/*.py` のすべてが 3.9 の構文で解析でき、`from __future__ import annotations` を持つことを確かめる。対象が0件なら失敗させる
- 実行のテストは、`sys.executable` では常に行い、`/usr/bin/python3` では使えるときだけ行う(使えなければ理由を付けて skip)。fail-open がエラーを隠すので、終了コードだけでなく、リマインドの出力、カウント、空の stderr も確かめる
- macOS で Command Line Tools がないと、`/usr/bin/python3` は起動するだけでインストールのダイアログを出す。そのため、先に `/usr/bin/xcode-select -p` が成功することを確かめる
- `/usr/bin/python3` が 3.10 以上なら、通っても 3.9 で動く証拠にはならない。3.9.6 で動いたことは段2で記録する

### F. 前提の書き場所: `.claude/README.md` のフックの節

| 案 | 判断 |
|---|---|
| **F1. `.claude/README.md`** | **採用**。フックの追加方法など、フックの決まりがすでに書かれている |
| F2. `docs/harness-guide.md` | 不採用。利用者向けの文書で、フックの作り方は扱っていない |
| F3. `AGENTS.md`、`tech-stack-switch.md` | 不採用。どちらもハーネス中立の文書である。そこに書かれた Python 3.12 は開発用の版で、フックを実行する版の下限とは別である。この違いは README に書く |
| F4. 書かない | 不採用。書かないと、3.10 以上の構文や外部ライブラリが再び入りやすい。テストは理由までは伝えない |

README には、構文エラーや import 時のエラーは fail-open では防げないことも書く。

## コンポーネント設計

`.claude/hooks/remind_tasklist_update.py`:

- `git_common_dir(root: Path) -> Path | None`
  - `.git` がディレクトリなら、その resolve 後のパスを返す
  - `.git` がファイルなら `gitdir:` を読む(相対パスは `root` を基準にする)。その中に `commondir` があれば gitdir を基準に解決し、なければ gitdir を返す
  - `.git` がない、形式が不正、または参照先がないなら None を返す
- `resolve_project_root(file_path: Path, launch_root: Path) -> Path | None`
  - 上の B と C の規則に従う。相対パスは起動元を基準にする。ファイルのパスを resolve してから祖先をたどり、パスは `samefile` で比べる
  - **レビュー後の変更**: 当初は resolve せずにたどる設計だった。しかし、リポジトリ外のリンクから編集すると対象から漏れ、リポジトリ内のリンクから別リポジトリを編集すると起動元の編集として数えた。文字列での比較では、大文字・小文字だけが違うパスも一致しなかった(macOS)。どちらもテストで再現した
- `is_submodule_of(common_dir: Path, parent_common_dir: Path) -> bool`(レビュー後に追加)
  - C の2の submodule かどうかを、common dir の場所で判定する
- `main()` は、`file_path` があり、ルートが決まったときだけ `check(event, root)` を呼ぶ。処理はすべて既存の try の中に置く
- `check()`、閾値、状態の形式は変えない

## データフロー

1. `python3` が起動元のスクリプトを起動し、stdin でイベントの JSON を渡す
2. `file_path` と起動元から、作業ツリーのルートを決める(決まらなければ何も出さず、終了コード0)
3. そのルートの `.steering/` と状態ファイルを使って判定し、必要なら `additionalContext` を出す

## テスト戦略

`tests/hooks/test_remind_tasklist_update.py` に追加する(既存のテストケースは変えず、冒頭の import とパスの定数だけを変える。新しいファイルを作らないので、配布 manifest も変えない)。

- 一時 git リポジトリで `git worktree add` を実行し、内側と外側の worktree を確かめる。ほかに、起動元が worktree の場合、`.steering/` がない内側の worktree、`.steering/` の編集によるリセット、別リポジトリ、どのリポジトリにも属さないファイル、submodule 形式の `.git`、相対パスの `gitdir`、不正な `.git`、git 管理外の起動元、相対パスの `file_path`、`CLAUDE_PROJECT_DIR` が未設定の場合も確かめる
- subprocess で起動し、5回目のリマインド、カウントのリセット、未完了のステアリングがない場合、不正な入力を確かめる
- 上の E の静的検査と、`/usr/bin/python3` での実行を確かめる

- レビュー後に、起動元の中の別リポジトリ、参照先のない `gitdir`、起動元の不正な `.git`、worktree の submodule、シンボリックリンク、大文字・小文字の違い、git 管理外の起動元の中のリポジトリを追加した
- テスト用の git には `GIT_*` と利用者の git 設定を引き継がない(`GIT_DIR` があると、実際のリポジトリを変更するため)

テストを先に追加し、修正前のフックで該当するテストが失敗することを確かめる。

## 依存ライブラリ

追加しない。

## 変更するファイル

```
.claude/hooks/remind_tasklist_update.py
.claude/README.md
tests/hooks/test_remind_tasklist_update.py
.steering/20261129-remind-hook-fixes/
```

## 実装の順序

1. テストを追加し、修正前のフックで失敗することを確かめる
2. フックを修正する
3. README を更新する

## セキュリティ・パフォーマンス

- 外部コマンドは起動せず、祖先ごとに `.git` を調べ、必要に応じて小さなファイルを読むだけである
- 起動元と無関係のリポジトリでは、`.git` の情報を読むだけで、`.steering/` は読まず、何も書かない
