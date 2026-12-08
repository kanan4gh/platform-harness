# 設計書

## アーキテクチャ概要

`.gitignore` の変更と `git rm` によるファイル削除のみ。コードの変更なし。

## 実装の要点

### `.gitignore` への追加

```
.steering/*
!.steering/example/
```

- `.steering/*` で作業ディレクトリ全体を除外
- `!.steering/example/` で example のみを例外として追跡対象に戻す
- この順番が重要（`!` は直前の除外ルールに対する例外）

### 既存ファイルの削除

```bash
git rm -r --cached .steering/20260627-readme-template/
```

- `--cached` でローカルファイルは残しつつGit管理から除外
- ローカルには作業記録として残る

## ディレクトリ構造（変更後）

```
.steering/
  example/        ← Git管理対象（テンプレートとして引き継がれる）
  20260627-*/     ← Git管理対象外（ローカルのみ）
```

## 実装の順序

1. `.gitignore` に追加
2. `git rm --cached` で既存の作業ディレクトリを削除
