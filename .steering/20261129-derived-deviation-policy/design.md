# 設計書

## 概要

| 読む時期 | 文書 | 役割 | 同期での扱い |
|---|---|---|---|
| 外す・変えるとき | `docs/procedures/derived-customization.md`(新規) | 判断基準、修正箇所の一覧、想定済みの差分、記録の方法 | Replace(正典の更新が届く) |
| 差分を決めたとき | `docs/derived-deviations.md`(新規・空の雛形) | その派生が決めた差分の記録 | Preserve |
| 同期するとき | `docs/procedures/derived-project-rollout.md` | 上の2つを読んで manifest を作る | Replace |
| 技術スタックを決めるとき | `docs/procedures/tech-stack-switch.md` | テストの置き場の指針 | Replace |

## 方針の選択肢

### 項目1: 残す・外すの基準

| 案 | 内容 | 評価 |
|---|---|---|
| **1-A(推奨)** | 残すのが既定。理由があるときだけ外し、修正箇所の修正と差分の記録を同じPRで行う | 正典との差が最小になる。外す道も残る |
| 1-B | 使わないものは自由に外す | 検査が落ち、同期のたびに差が増える |
| 1-C | 外すことを禁止する | 使わない devcontainer 等まで残り、task3 の実例と合わない |

置き場は、新しい手順書 `derived-customization.md`(**推奨**)と、`derived-project-rollout.md` の中の2案がある。展開手順書は同期のときに読むもので、外す判断は日常の開発で起きるため、分ける。

基準には次を含める。

- 共通ゲート、状態管理、有料自動化の禁止を弱める変更は、派生の変更にしない。必要なら正典へ提案する
- **検査で落ちないことは、外してよい理由にならない**
- テストの削除や skip だけで通さない。外した機能の契約だけを直し、残る機能の検査は維持する
- アダプタを外すときは、add-feature ステップ4の基準で G3 の要否を判定する
- `external-automation-policy.md` は方針の正典なので残す。任意ワークフローは使わないなら外せるが、既定では残す

一覧の列は「対象 / 既定 / 落ちる検査 / 検査で検出されない参照」。落ちる検査は、配布物相当から**1つずつ外した**実測を根拠とし、複数を外すときは全ゲートを実行すると書く。依頼書の3か所に加え、`.claude/skills/development-guidelines/guides/process.md` も `external-automation-policy.md` を参照している(実測で判明)。

### 項目2: ワークフローの改名

| 案 | 内容 | 評価 |
|---|---|---|
| **2-A(推奨)** | `local-quality-gate.yml` へ改名し、移行の注記を書く | 名前と中身が一致する |
| 2-B | 改名せず注記だけを書く | 既存の派生に影響しないが、誤解が残る |
| 2-C | 新旧の両方を置く | ワークフローが二重になる |

- ファイル名の参照は `distribution/template-manifest.json` と `tests/automation/test_workflow_structure.py` の2か所。過去の `.steering/` は履歴なので変えない
- 配布するテストで、旧名のファイルがないことも検査する(同期での旧名の消し忘れを防ぐ)
- **既存の派生**: 旧名の削除、新名の追加、テストの更新を、同じ同期で行う。ワークフローを外した派生では再追加しない。旧名は同じワークフローを指すものと読み替える
- **無効の状態**: 正典の旧ワークフローは GitHub 上で `disabled_manually`(2026-11-29 に `gh workflow list --all` で確認)。改名すると新しいワークフローとして有効な状態で登録される可能性がある。トリガーは `workflow_dispatch` だけなので自動では起動しないが、「既定では無効」の方針からは外れる。default branch に載った後に状態を確認し、人の承認を得て無効にする。展開手順書のフェーズ5と、`template-distribution.md` の公開後の確認に書く

### 項目3: アプリのテストの置き場

| 案 | 内容 | 評価 |
|---|---|---|
| **3-A(推奨)** | `tech-stack-switch.md` に書き、setup-project が使う `.claude/skills/repository-structure/template.md` に1行の注記を足す | 配置は setup-project で先に決まるため、注記がないと指針を読む前に決まる |
| 3-B | `tech-stack-switch.md` だけに書く | スキルを変えないが、配置を決めた後に読むことになる |
| 3-C | `derived-project-rollout.md` に書く | 同期まで読まれない |

指針: Python のアプリのテストは `tests/app/` 配下に置く。ハーネスが使う `adapters`、`automation`、`hooks`、`lint`、`procedures`、`scripts` には置かない。共通の `conftest.py` は `tests/app/` 以下に置く(`tests/` 直下ではハーネスのテストにも効く)。`__init__.py` は置かず、ファイル名は `tests/` 全体で重ならない名前にする(例: `test_app_*.py`)。Python 以外は各言語の標準の配置でよい。既存の派生は移動しなくてよい。

### 項目4: 差分の記録場所

| 案 | 内容 | 評価 |
|---|---|---|
| **4-A(推奨)** | `docs/derived-deviations.md` の空の雛形を正典と配布物に置く | 場所が決まり、配布直後からある。正典の `docs/` に空の雛形を置く前例がある(`repository-structure.md` 等)。AGENTS.md の文書一覧に1行足す |
| 4-B | `docs/procedures/templates/` に雛形を置き、最初の差分で派生が作る | 正典の AGENTS.md を変えずに済む。派生が作成と一覧の更新を行う。ファイルがないとき、差分なしか未記録かを区別できない |
| 4-C | AGENTS.md の中に節を作る | 毎回読む AGENTS.md が長くなり、同期で競合しやすい |

**AGENTS.md の変更(4-A の場合だけ。要承認)**: 文書一覧の `derived-projects.md` の行の前に、次の1行だけを足す。汎用層は変えない。台帳の行を消す配布の変換はそのまま使える。

```markdown
- **derived-deviations.md** - 派生プロジェクトが正典から意図的に変えた箇所の記録（正典では空の雛形）
```

- **書式**: 1つの表に「対象(path または文書の節) / 種類(削除・変更) / 内容 / 理由 / 同期時の分類 / 記録(Issue・PR)」を書く。分類は展開手順の既存の `Preserve` か `Merge manually` を使い、新しい分類は作らない
- **外したファイル**: 「不在のまま Preserve」とする(Exclude にはしない)。親ディレクトリを Replace / Add に入れるときは、外した path を例外に書き、復活を防ぐ。参照を直したテストや設定は、別の行に Merge manually で書く
- **記録しないもの**: アプリのコードなど派生が新しく足した path(正典にないため差分に当たらない)と、想定済みの差分
- **想定済みの差分**: README、6つの永続文書、AGENTS.md のプロダクト固有層・技術スタック固有層、`pyproject.toml` 等を、`derived-customization.md` に分類つきで一覧にする。雛形に入れると Preserve になり、正典の更新が届かないため。ただし、`pyproject.toml` の個別の変更など、Merge manually の中身は記録に残す
- **記入のタイミング**: 差分を作る・変える・なくすPRと、G2 の裁定を反映する同期PR。解消した行は削除する(履歴は Git と PR に残る)
- **同期での使い方**: フェーズ1で記録を、フェーズ2で manifest の初期案にする。記録の分類は初期案で、競合すれば G2 で裁定する
- **記録ファイル自体の同期分類(承認時の追加指示)**: 派生にない初回だけ Add、以後は Preserve とし、Replace しない。展開手順書の切り詰め位置より前に明記する。契約テストで、正典と配布用の変換後の両方を検査する
- **既存の派生**: 初回の同期では、雛形の追加と AGENTS.md の一覧への1行の追加を一緒に行う(片方だけでは文書一覧のテストが落ちる)。記録がない差分は、台帳の `Local caution`、過去の展開完了記録、実際の差分から候補を出し、G1 / G2 で確認する
- **有料自動化 lint**: policy の `include_paths` には足さない。存在しない path は lint を異常終了させるため、policy だけを先に同期した派生で落ちる。この文書は lint の対象外になるので、コマンド例を書かない文書とする

### 項目5: 申し送り

- 旧223行: 「platform-harnessのdevcontainer（中立な既定）や空の永続docsで、outfit固有の設定・文書を盲目的に上書きしない」とする。配布では切り詰められる範囲で、正典だけの修正になる
- ruff: I001 の3ファイルは、その3ファイルだけを指定して直す。E501 の1ファイル4行は手で折り返し、検査する文字列は変えない。改名と同じファイルが重なるため、改名の後に直し、最後に `pyproject.toml` の表とそのコメントを削除する

## 変更対象ファイル

| 区分 | ファイル |
|---|---|
| 新規 | `docs/procedures/derived-customization.md`、`docs/derived-deviations.md` |
| 手順書 | `docs/procedures/derived-project-rollout.md`、`docs/procedures/tech-stack-switch.md`、`docs/procedures/template-distribution.md` |
| 永続文書・規範 | `AGENTS.md`(1行)、`docs/harness-guide.md`(手順書と記録への案内) |
| スキル本文 | `.claude/skills/repository-structure/template.md`(1行の注記。3-A の場合だけ) |
| 配布・設定 | `distribution/template-manifest.json`(改名1件、追加2件)、`pyproject.toml`(一時除外の表とコメントの削除だけ) |
| 改名 | `.github/workflows/steering-lint.yml` → `local-quality-gate.yml`(中身は変えない) |
| テスト(新規) | `tests/procedures/test_derived_customization.py`(正典専用で配布しない。`test_tech_stack_neutrality.py` と同じ扱い) |
| テスト(更新) | 一時除外の4ファイル。うち `test_workflow_structure.py` は改名の反映も行う |

## テスト戦略

- **新規の契約テスト**: policy の全 `include_paths` が一覧にある / 一覧が指すテストとファイルが実在する / 差分記録の列が正しく、データ行がない / 新文書2件が配布対象で、このテストは対象外 / 展開手順書の追記が配布時の切り詰め位置より前にある / 旧223行の記述がない / 一時除外の表がない / `tests/app/` の指針がある
- **段2(実挙動)**:
  - 正規の `build_template_distribution.py` で配布物を生成する。scratchpad に単独のコマンドで clone し、仮タグは clone にだけ付ける。clone の origin を正典の URL に変えるが、fetch・push はしない。元のリポジトリにはタグを作らない。生成は2回行って一致を確かめる
  - 生成物を使い捨ての git リポジトリにして、ローカル品質ゲートを実行する。git を使わない事前の実験では `test_worktree_scan_exclusion.py` の2件が落ちた。git リポジトリでないためかどうかも、ここで確かめる
  - 一覧の主な行を実際に外して照合する。複数を同時に外す例も試す
  - `tests/app/` にテストを置き、収集と同名ファイルの衝突を観察する
- **ガードへの対応**: 拒否されたコマンドは、スクリプトに入れるなどの方法で通さない。実行できなければ「未確認」と記録し、石原さんに実行を依頼する。計画段階では、clone・git・生成を1つのスクリプトにまとめるコマンドが拒否された。その後、git を使わない実験と、単独の `git clone` を実行した

## 実装の順序

1. 改名と参照の更新
2. 新文書2件、AGENTS.md の1行、配布の許可リスト(文書一覧のテストが途中で落ちないよう、まとめて行う)
3. 展開手順書、切り替え手順書、配布手順書、ガイド、スキルの注記
4. ruff の違反の修正と一時除外の削除
5. 契約テスト

## リスク

- U9 がフックのテストを変えると、修正箇所の一覧の一部が古くなる。一覧では path の参照にとどめ、U9 のマージ後に見直すことを申し送る
- 一覧は、今後のテストの変更で古くなりうる。契約テストで検出できるのは path の不足と参照切れだけで、外したときの影響までは証明しない
