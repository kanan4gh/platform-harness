# 道具の単体テスト

ハーネスの道具の動きを、合成した入力で確かめるテストである。道具が変わらなければ結果も変わらないため、毎回のローカル品質ゲートには含めない。次のときに、リポジトリのルートで動かす。

| 動かすとき | コマンド |
|---|---|
| 道具（`scripts/`、`.claude/hooks/`、`scripts/metered_automation_policy.json`、`distribution/template-manifest.json`）か、このディレクトリのテストを変えた | `uv run pytest scripts/tests` |
| `pyproject.toml` の pytest の設定を変えた | `uv run pytest scripts/tests` |
| 派生で、正典の新しい版を同期した、または Python の版を変えた | `uv run pytest scripts/tests` |
| 正典だけ: 同期の道具（`scripts/sync_derived_project.py`）、それが読む `scripts/build_template_distribution.py`・`scripts/harness_checksum_lint.py`・`distribution/template-manifest.json`、または同期のテストを変えた | 上に加えて `uv run pytest distribution/tests`（数分かかる） |
| 正典だけ: リリースの前 | 両方（配布物の検証コピーでの実行は、正典の `docs/procedures/template-distribution.md` に従う） |

`tests/` とは別のコマンドで動かす。道具のテストはここに置き、リポジトリの実物（文書・設定・一覧）を見る検査は `tests/` に置く。
