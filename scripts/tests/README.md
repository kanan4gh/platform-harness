# 道具の単体テスト

ハーネスの道具の動きを、合成した入力で確かめるテストである。道具が変わらなければ結果も変わらないため、毎回のローカル品質ゲートには含めず、派生にも配らない。次のときに、リポジトリのルートで動かす。

| 動かすとき | コマンド |
|---|---|
| 道具（`scripts/`、`distribution/template-manifest.json`）か、このディレクトリのテストを変えた | `uv run pytest scripts/tests` |
| `pyproject.toml` の pytest の設定か、Python の版を変えた | `uv run pytest scripts/tests` |
| 同期の道具（`scripts/sync_derived_project.py`）、それが読む `scripts/build_template_distribution.py`・`scripts/harness_checksum_lint.py`・`distribution/template-manifest.json`、または同期のテストを変えた | 上に加えて `uv run pytest distribution/tests`（数分かかる） |
| リリースの前 | 両方 |

`tests/` とは別のコマンドで動かす。道具のテストはここに置き、リポジトリの実物（文書・設定・一覧）を見る検査は `tests/` に置く。
