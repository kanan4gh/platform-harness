# 要求内容

## 概要

計画承認ゲートでStop hookが未着手tasklistを「作業放棄」と誤判定して割り込む問題(distill 2026-07-17 候補3)を、Option B(未着手フェイルオープン)で3ハーネス(Claude/Codex/Kiro)揃えて修正する。

- **関連Issue**: https://github.com/kanan4gh/platform-harness/issues/28
- **使用ハーネス**: Claude Code

## 背景

add-featureの計画承認ゲートでは、エージェントが作りたてのtasklist(全タスク `[ ]`)を提示して承認待ちで停止する。このときStop hookが「未完了タスクだらけ」と判定して終了をブロックし、承認UIを押し流してトークンを消費する。hookは「承認待ち/作業前」と「作業放棄」を区別できない。outfitではCodex系hookの `MAX_CONSECUTIVE_BLOCKS=3` により3回割り込んだ実例が記録された。

## ユースケースの軸

「エージェントが計画承認ゲートで未着手のtasklistを提示して停止するとき、Stop hookは割り込まず、ユーザーは承認UIをそのまま見られる。着手後(1つ以上完了)に未完了を残して停止した場合のみhookがblockする」

## 実装対象の機能

### 1. 共有ロジックへの完了タスク判定の追加
- `scripts/steering_lint.py` に `has_completed_tasks(text)` を追加する(ハーネス中立)。C3(`check_incomplete_tasks`)は変更しない

### 2. 3ハーネスhookの未着手フェイルオープン
- Claude/Codex/Kiro の各 `check_tasklist_complete.py` に、最新tasklistの完了タスクがゼロ(未着手)なら `None` を返すガードを追加する
- Codex/Kiroでは状態ファイル(連続ブロックガード)ロジックより前にガードを置き、未着手時に状態ファイルを作らない

### 3. 手順書への挙動明記
- `docs/procedures/add-feature.md` に、承認ゲート(未着手tasklist提示)ではStop hookが割り込まない挙動を明記する

## 受け入れ条件

- [ ] `has_completed_tasks` が `[x]`/`[X]`(スキップ表記 `[x] ~~...~~` 含む)を完了として検出する
- [ ] 3ハーネスhookとも、未着手(完了ゼロ)tasklistで `None` を返す
- [ ] 3ハーネスhookとも、着手済み(完了1件以上＋未完了)tasklistで従来どおり `block` する
- [ ] Codex/Kiroで未着手時に状態ファイルが作られない
- [ ] steering lint C3 は従来どおり未完了を検出する(hookの契約変更がCIゲートに波及しない)
- [ ] add-feature.md に承認ゲートのfail-open挙動が記載されている
- [ ] ローカル品質ゲートが全体でパスする

## 成功指標

- 承認ゲート(未着手tasklist)でhookが割り込まない(3ハーネス共通)
- 着手済み作業の放置検出は維持される

## スコープ外

- Option A(状態ファイル方式) — エージェント協力依存・stale リスクのため不採用
- C3(steering lint本体)の挙動変更 — PR前ゲートは維持する
- distill 候補5・6 — 別PRで環流する

## 参照ドキュメント

- outfit-studio `.steering/distill-20260717.md`(候補3)
