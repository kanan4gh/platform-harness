#!/bin/bash
set -e

# ハーネスの道具(uv・ruff・basedpyright)を入れる。プロダクトの技術スタックの道具は
# それを初めて使う機能の作業で足す(docs/procedures/add-feature.md の「プロダクトの道具の導入」)

# uv
curl -LsSf https://astral.sh/uv/install.sh | sh

echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc

export PATH="$HOME/.local/bin:$PATH"

# Python開発ツール
uv tool install ruff
uv tool install basedpyright

# バージョン確認
claude --version || true
uv --version || true
