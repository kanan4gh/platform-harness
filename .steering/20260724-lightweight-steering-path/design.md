# 設計書

## アーキテクチャ概要

本作業は手順書(ドキュメント)と決定論的lint(スクリプト)の2層への変更で構成される。ランタイムのアプリケーションコードは持たず、SDDプロセスのメタ定義を更新する。

```
手順層 (docs/procedures/, .claude/commands/, AGENTS.md, templates/)
   │  軽量パスの適用基準・2ファイル構成・増分検証を人間/エージェント向けに定義
   ▼
機構層 (scripts/steering_lint.py)
   │  軽量パス宣言を決定論的に検出し、C1(3ファイル存在チェック)を緩和
   ▼
検証層 (tests/lint/test_steering_lint.py)
      宣言検出・非適用の誤許容防止・行末アンカーを回帰テストで固定
```

## コンポーネント設計

### 1. steering_lint.py(機構層)

**責務**:
- requirements.md に軽量パス宣言があるかを決定論的に判定する
- 宣言がある場合、C1 の design.md 欠落を許容する

**実装の要点**:
- `LIGHTWEIGHT_PATTERN = re.compile(r"軽量パス\**\s*[:：]\s*適用\s*$", re.MULTILINE)`
  - 行末アンカー `$` により「非適用」「適用外」や後続テキスト付きを宣言と見なさない
  - `\**` で `**軽量パス**` の太字装飾、`[:：]` で全角/半角コロンを許容
- `has_lightweight_declaration(steering_dir)`: requirements.md を読み、パターン一致を bool で返す。ファイル欠落時は False
- `check_required_files`: 欠落集合から、design.md のみ宣言がある場合に除外する。requirements.md 自体の欠落は宣言判定以前の問題として従来どおり報告
- **移植対象外**: `PLACEHOLDER_PATTERN` の文字クラス変更、`LEGACY_WITHOUT_ISSUE_URL` の grandfather 処理(outfit固有・非中立)

### 2. 手順書層(docs/procedures/add-feature.md, steering.md)

**責務**:
- 軽量パスの適用基準4項目・選択方法・エスカレーション・増分検証を定義する

**実装の要点**:
- 適用基準4項目(すべて満たす場合のみ軽量パス): 新アーキテクチャ要素/新規依存なし・変更3ファイル以下(テスト除く)・docs更新不要・破壊的変更なし
- エスカレーション: 実装中に基準逸脱したら通常パスへ昇格(design.md追加作成・requirements.md欄更新・段6を4段フル)。基準を破ったまま押し切ることを禁止
- 増分検証: 各段の指摘修正は影響範囲に限定。最後の実装変更後にローカル品質ゲートを全体で1回パスすることを完了条件とする。段3・段4は並列可

### 3. テンプレート層(templates/requirements.md)

**責務**:
- 軽量パス宣言欄と判定チェックリストを提供し、宣言行の書式を固定する

**実装の要点**:
- 宣言行は `- **軽量パス**: 適用` で行を完結(行内に説明を続けない)。lint が行末一致で判定するため
- 判定チェックリスト4項目(基準の正は add-feature 手順)

### 4. 同期層(.claude/commands/add-feature.md, AGENTS.md)

**責務**:
- Claude Code アダプタと併用規約を手順書と整合させる

**実装の要点**:
- `.claude/commands/add-feature.md`: パス判定・空ファイル作成タイミング・承認ゲート・エスカレーション・4段検証・完了条件を手順書と同期
- AGENTS.md: 併用規約「`.steering/` の3ファイル」→「通常パス3ファイル・軽量パス2ファイル」

## データフロー

### 軽量パス宣言の判定
```
1. steering_lint が .steering/[日付]-*/ を走査
2. check_required_files が REQUIRED_FILES の欠落を集計
3. design.md が欠落 かつ has_lightweight_declaration が True → 欠落集合から design.md を除外
4. 残った欠落のみ C1 違反として報告
```

## テスト戦略

### ユニットテスト(tests/lint/test_steering_lint.py に追加)
- 宣言あり+design.md欠落 → 違反なし
- 宣言あり+design.md存在 → 違反なし
- 宣言なし+design.md欠落 → C1
- 「非適用」「適用外」宣言+design.md欠落 → C1(誤許容しない)
- 後続テキスト付き宣言+design.md欠落 → C1(行末アンカー)
- requirements.md自体の欠落+design.md欠落 → C1×2(宣言判定以前)

## 実装の順序

1. steering_lint.py に軽量パス判定を追加(機構層)
2. tests/lint/test_steering_lint.py に軽量パステストを追加し、緑を確認
3. 手順書(add-feature.md, steering.md)を更新
4. テンプレート(requirements.md)を更新
5. .claude/commands/add-feature.md を同期
6. AGENTS.md 併用規約を更新
7. ローカル品質ゲートを全体で1回パス

## セキュリティ考慮事項

- なし(外部入力・認証・機密を扱わないプロセスメタ定義の変更)

## パフォーマンス考慮事項

- steering_lint の1ディレクトリあたり requirements.md 1回読み込みが増える。走査対象は数十件規模で無視できる

## 将来の拡張性

- distill 候補2〜6(C3自己参照・承認待ちhook・PR作成扱い・検証ノウハウ)は本PRマージ後のmainを基準に段階的に環流する
