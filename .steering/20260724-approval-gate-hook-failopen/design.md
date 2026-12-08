# 設計書

## アーキテクチャ概要

Stop hook の「未完了タスクがあれば block」契約を、「**着手済み(完了タスク1件以上)かつ未完了がある場合のみ block**」へ変更する。未着手(完了ゼロ)のtasklistは計画承認ゲート/作業前とみなし fail-open する。判定ロジックは3ハーネスhookが共有する `scripts/steering_lint.py` にヘルパとして集約する。

```
scripts/steering_lint.py (中立共有ロジック)
   ├─ find_incomplete_tasks(text)      … 既存(C3・hook共有)
   └─ has_completed_tasks(text)        … 新規(hook専用の未着手判定)
        │
        ▼
3ハーネスhook (.claude / .codex / .kiro / hooks/check_tasklist_complete.py)
   check(): incomplete あり かつ has_completed_tasks が False → None(fail-open)
                                          それ以外は従来どおり block

steering lint C3 (check_incomplete_tasks) … 変更なし。PR前ゲートは未着手でも未完了を検出
```

## コンポーネント設計

### 1. steering_lint.py: has_completed_tasks(text)

**責務**:
- tasklist本文に完了タスク(`- [x]` / `- [X]`)が1つ以上あるかを返す

**実装の要点**:
- `COMPLETED_PATTERN = re.compile(r"^\s*- \[[xX]\] ", re.MULTILINE)`
- スキップ表記 `- [x] ~~タスク名~~（理由: ...）` も `[x]` で始まるため完了として検出される(意図どおり: スキップは着手の一形態)
- C3の `check_incomplete_tasks` は変更しない(CIゲートは未着手でも未完了を検出し続ける)

### 2. 3ハーネスhook: 未着手フェイルオープンのガード

**責務**:
- 最新tasklistが未着手(完了ゼロ)なら block せず `None` を返す

**実装の要点**:
- 各hookの `check()` で `content` を1回読み、`incomplete = find_incomplete_tasks(content)` の後にガードを追加:
  ```python
  if not has_completed_tasks(content):
      return None  # 未着手 = 承認ゲート/作業前。fail-open
  ```
- **Claude**: `if not incomplete: return None` の直後に配置
- **Codex/Kiro**: `if not incomplete:`(完了時の状態リセット)ブロックの直後、連続ブロックガード(hash/状態ファイル)の**前**に配置。未着手時に状態ファイルを作らないため
- import 行に `has_completed_tasks` を追加

### 3. add-feature.md: 承認ゲートのfail-open挙動明記

**責務**:
- 承認ゲートでhookが割り込まない仕様をエージェント/利用者に伝える

**実装の要点**:
- ステップ4.5(承認ゲート)付近に「作りたてのtasklist(未着手)提示時はStop hookがfail-openするため承認待ちが割り込まれない。着手後は未完了を検出してblockする」旨を追記

## データフロー

### hookのblock判定(変更後)
```
1. find_latest_tasklist → なければ None
2. content 読込、incomplete = find_incomplete_tasks(content)
3. incomplete なし → None(従来どおり。Codex/Kiroは状態リセット)
4. has_completed_tasks(content) が False(未着手) → None(新規: fail-open)
5. (Codex/Kiro)連続ブロックガード判定
6. block JSON を返す
```

## エラーハンドリング戦略

- 既存の fail-open 思想を踏襲(ImportError・例外時は sys.exit(0))。本変更は fail-open を1条件追加するのみで、block方向の新規失敗経路は作らない

## テスト戦略

### ユニットテスト

**steering_lint(tests/lint/test_steering_lint.py)**:
- `has_completed_tasks`: `[x]`検出 / `[X]`検出 / スキップ表記検出 / 完了ゼロで False

**3ハーネスhook(tests/hooks/test_check_tasklist_complete{,_codex,_kiro}.py)**:
- 新規: 未着手(全 `[ ]`)tasklist → `None`(承認ゲート)
- 更新: 従来「未着手tasklistで block」を検証していたテストは、意図(latest dir検査・reason整形・状態ガード等)を保つため tasklist に `- [x] done` を足して「着手済み」に変更し block を維持する
  - Codex/Kiroの連続ブロックガード系テスト(未着手tasklistで3回ブロック等)は特に、着手済みtasklistへ置換しないとガード自体を検査できなくなるため必須

### 統合テスト
- ローカル品質ゲート(pytest全件)で3ハーネスhookとsteering lintの回帰を確認

## 実装の順序

1. `steering_lint.py` に `has_completed_tasks` を追加
2. steering lint テストにヘルパ検証を追加(緑を確認)
3. Claude hook にガード追加 → 対応テスト更新/追加
4. Codex hook にガード追加 → 対応テスト更新/追加
5. Kiro hook にガード追加 → 対応テスト更新/追加
6. add-feature.md に挙動明記
7. ローカル品質ゲートを全体でパス

## セキュリティ考慮事項

- なし(ローカルの規律hookの判定条件変更のみ)

## パフォーマンス考慮事項

- hookあたり正規表現1回分の増加。無視できる

## 将来の拡張性

- distill 候補5・6(検証/worktreeノウハウ)は本PRと独立。マージ後に別途環流する
