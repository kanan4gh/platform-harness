# 要求内容

## 概要

`.steering/` の作業ディレクトリをGit管理対象から除外し、テンプレート複製時に過去の作業記録が引き継がれないようにする。

## 背景

テンプレートとして複製した際に、`.steering/` 配下の過去作業記録が新プロジェクトに引き継がれてしまう。ステアリングファイルは「このリポジトリでの過去の作業記録」であり、複製先プロジェクトには無関係。テンプレートとして引き継ぐべきは `.steering/example/`（ひな形）のみ。

関連Issue: https://github.com/kanan4gh/platform-harness/issues/4

## ユースケースの軸

> **テンプレート利用者が "Use this template" でリポジトリを作成したとき、`.steering/example/`（ひな形）だけが引き継がれ、過去の作業記録は含まれない。**

## 実装対象の機能

### 1. `.gitignore` に `.steering/*` を追加（`example/` は除外）

- `.steering/*` を除外対象に追加
- `!.steering/example/` で example ディレクトリを除外の例外にする

### 2. 既存の `.steering/20260627-readme-template/` をGitから削除

- `git rm -r` でステージングエリアから削除（ローカルファイルは保持）

## 受け入れ条件

- [ ] `.gitignore` に `.steering/*` と `!.steering/example/` が追加されている
- [ ] `.steering/20260627-readme-template/` がGit管理対象から除外されている
- [ ] `.steering/example/` は引き続きGit管理対象である

## スコープ外

- `.steering/` 以外の `.gitignore` 設定の変更

## 参照ドキュメント

- `docs/repository-structure.md`
