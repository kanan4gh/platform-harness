# 設計

## 決めること（選択肢と推奨）

### D1. 宣言の形

| 案 | 内容 | 1か所で済むか | 生成コードとテストへの影響 | I（チェックサム）の使いやすさ |
|---|---|---|---|---|
| **(a) manifest に `zones` を足す（推奨）** | `include_paths` はそのまま。`zones` が、その分け方だけを宣言する | 済む（manifest の中） | `load_manifest` のキー集合と検証を足す。`schema_version` を 2 にする | `zones` を読めば、ハーネスゾーンのファイルの集合が決まる |
| (b) `include_paths` をゾーンごとに分ける | `include_paths` を `{harness: [...], project: [...], mixed: [...]}` にする | 済む | 許可リストの形が変わり、生成・テスト・手順書（「`include_paths` で確認する」の記述）の変更が広がる | 使いやすい |
| (c) 別のファイルに宣言する | `distribution/zones.json` など | 2か所になる（許可リストとゾーンの整合を、ファイルをまたいで保つ） | 読み込みと照合のコードが増える | 2ファイルを読む |

**推奨 (a)**。配布の範囲（許可リスト）の形を変えずに、分け方だけを足せる。ファイルは manifest 1つのまま。

`schema_version`: **2 に上げる（推奨）**。キーの集合が変わる契約の変更のため。上げると、配布物の `.platform-harness-source.json` の `manifest_version` が 1 → 2 になる（配布物の唯一の違い。理由を記録する）。上げない案では、配布物の差がなくなる代わりに、同じ版番号で2つの形がある状態になる。

### D2. 宣言の単位

- **ファイル（`paths`）とディレクトリ（`prefixes`、`/` で終わる）の両方を使う（推奨）**。ハーネスゾーンの 88 件を `include_paths` と二重に書かずに済む（`.claude/`、`scripts/`、`docs/procedures/` などのプレフィックス 14 個と、ファイル 2 つ）。新しいファイルを `.claude/` などに足したときも、宣言の変更が要らない
- プレフィックスどうしの重なり（例: `tests/` と `tests/app/`）は「最長一致」にせず、`include_paths` の各パスが**ちょうど1つの宣言**に当たることを求める。そのため `tests/` はサブディレクトリ（`tests/adapters/` など）で宣言する
- 混在とプロジェクトは、ファイル単位で宣言する（数が少なく、後続の WP で1つずつ動かすため）
- **配布物にないプロジェクトのパス（`src/`、`tests/app/`、日付付きのステアリング、`docs/ideas/` など）は宣言しない（推奨）**。数が決まらず、検証もできない（`include_paths` と照合できない）。代わりに、手順書には今の rollout の規則（「対象にだけあり、正典から配布されたことのないpathは`Preserve`」）をそのまま使い、それがプロジェクトの持ち物だと書く。「`include_paths` にない」とは書かない（今回の版で正典から消えたパス（`Replace`＝削除）や、正典だけにあるパス（`Exclude`）まで含んでしまうため。上位の補足 2026-12-08）

### D3. 混在ファイルの扱い

- **第3のゾーン `mixed` にする（推奨）**。同期の分類の初期案は `Merge manually` のまま
- ただし、いま「想定済みの差分」が個別に決めている規則は保つ: `README.md` は派生の内容を保つ、`docs/derived-deviations.md` は初回だけ Add・以後 Preserve、`AGENTS.md` は節ごと、`uv.lock` は作り直す。これは所属の一覧ではなく統合の仕方の規則なので、手順書に残す
- どの WP で解消するかは、**この design.md に記録する**（manifest の JSON はコメントを書けず、一時的な情報のためにキーを足すと、検証の形が増える）。解消する WP が manifest のゾーンを動かす

| 混在ファイル | 解消する予定の WP |
|---|---|
| `AGENTS.md` | E1 |
| `docs/harness-guide.md` | E1 |
| `.gitignore` | K |
| `README.md` | K |
| `docs/derived-deviations.md` | K |
| `pyproject.toml` | L |
| `uv.lock` | L |
| `.devcontainer/devcontainer.json`、`.devcontainer/postCreate.sh` | L（devcontainer を含む。上位の補足 2026-12-08） |
| `.mcp.json.example` | K（上位の補足 2026-12-08） |

### D4. 同期の分類の導き方

| ゾーン | 同期の分類の初期案 |
|---|---|
| `harness` | `Replace`（対象にないときは `Add`） |
| `project` | `Preserve` |
| `mixed` | `Merge manually` |
| 対象にだけあり、正典から配布されたことのないパス（今の rollout の規則のまま） | `Preserve` |

- 「`include_paths` にないパス」とは書かない。今回の版で正典から消えたパス（`Replace`＝削除）と、正典だけにあるパス（`Exclude`）は、今の rollout の規則で扱う（上位の補足 2026-12-08）

- 優先関係は今の規則を保つ: `docs/derived-deviations.md` の行 ＞ ゾーンからの初期案。派生で変えた配布物が記録にない場合は `Merge manually`（G2）。正典で削除・改名したパスの規則も今のまま
- 手順書には、ゾーンの所属（パスの一覧）を書かない。正は同期元 release の manifest

### D5. 派生への伝わり方

- **今の形（同期の実行者が、同期元 release の manifest を読む）を保つ（推奨）**。manifest は正典のタグにあり、同期の実行者はいまも `include_paths` をそこで確認している
- 出所のファイル（`.platform-harness-source.json`）に入れる案は、配布物の中身を変える。I で派生側の検査に要るなら、I で決める

### D6. 検査

- **`load_manifest` の検証として入れる（推奨）**。生成は必ず `load_manifest` を通るため、宣言が壊れた manifest からは配布物を作れない。既存の検査（`required_paths` が含まれる、など）と同じ場所

## 実装

### `distribution/template-manifest.json`

```json
"schema_version": 2,
...
"zones": {
  "harness": {
    "paths": ["CLAUDE.md", "docs/external-automation-policy.md"],
    "prefixes": [".agents/", ".claude/", ".codex/", ".github/", ".kiro/",
                 ".steering/example/", "docs/procedures/", "scripts/",
                 "tests/adapters/", "tests/automation/", "tests/hooks/",
                 "tests/lint/", "tests/procedures/", "tests/scripts/"]
  },
  "mixed": {
    "paths": [".devcontainer/devcontainer.json", ".devcontainer/postCreate.sh",
              ".gitignore", ".mcp.json.example", "AGENTS.md", "README.md",
              "docs/derived-deviations.md", "docs/harness-guide.md",
              "pyproject.toml", "uv.lock"],
    "prefixes": []
  },
  "project": {
    "paths": ["docs/architecture.md", "docs/development-guidelines.md",
              "docs/functional-design.md", "docs/glossary.md",
              "docs/product-requirements.md", "docs/repository-structure.md"],
    "prefixes": []
  }
}
```

ゾーンごとのパスの数: harness 88、mixed 10、project 6（計 104）。

### `scripts/build_template_distribution.py`

- `ZONE_NAMES = ("harness", "mixed", "project")`
- `ZoneDeclaration(paths, prefixes)` と、`Manifest.zones`（ゾーン名 → 宣言）、`Manifest.path_zones`（`include_paths` の各パス → ゾーン名）を足す
- `load_manifest`:
  - キー集合に `zones` を足し、`schema_version == 2` を求める
  - `zones` のキーが3つのゾーン名と一致する。各ゾーンのキーは `paths`・`prefixes`
  - `paths`・`prefixes` はソート済み・重複なしの文字列の配列（既存の `_require_string_list`）。`paths` は正規化した相対パス、`prefixes` は `/` で終わる正規化したディレクトリ
  - `include_paths` の各パスに当たる宣言を数え、0 件（ゾーンがない）と 2 件以上（複数の宣言に当たる）を拒否する
  - `include_paths` にない `paths`、どのパスにも当たらない `prefixes` を拒否する（古い宣言を残さない）
- `_write_metadata` は `manifest.schema_version` を書く（今のまま。値が 2 になる）

### `tests/distribution/test_template_distribution.py`

- フィクスチャの manifest に `zones` を足し、`schema_version` を 2 にする。メタデータの期待値を `manifest_version: 2` にする
- 振る舞いのテストを足す: ゾーンのないパスの拒否、2つの宣言に当たるパスの拒否（ゾーンをまたぐ場合と、同じゾーンの中のファイルとプレフィックス）、`include_paths` にない宣言の拒否、使われないプレフィックスの拒否、ゾーン名の過不足の拒否、`/` で終わらないプレフィックスの拒否、`schema_version` 1 の拒否、生成（`build_distribution`）がゾーンのない manifest を拒否し出力を作らない
- 実物の manifest がゾーンを読み込め、`path_zones` が `include_paths` と同じ集合を覆うこと（文言ではなく、構造の検査）

### `docs/procedures/derived-project-rollout.md`（フェーズ2）

- 「ゾーンから分類の初期案を導く」規則を足す（D4 の表と優先関係）。配布の範囲の確認（`include_paths`）と並べて、ゾーンは同期元 release の manifest の `zones` で確かめる、と書く
- 「`derived-customization.md`の「想定済みの差分」を初期案にする」の記述は、ゾーンからの初期案と、混在ファイルの統合の規則を参照する形にする
- 既存のテストが固定する文言（`DEVIATIONS_SYNC_RULE`、「（`src/`、`tests/app/`等）は`Preserve`とする」など）は保つ

### `docs/procedures/derived-customization.md`（「想定済みの差分」）

- パスの一覧の表を、ゾーンと分類の初期案の表（D4）に置き換え、所属の正は同期元 release の manifest の `zones` だと書く
- 混在ゾーンのファイルの統合の規則（README、AGENTS.md の節、derived-deviations.md、uv.lock）は、規則として残す。テストが固定する「派生にない初回だけAdd、以後はPreserve（Replaceしない）」を保つ
- 「記録するもの・しないもの」の表で「想定済みの差分（下の表）のうち…」と書いている2行を、ゾーンで言い換える

## 配布物の比較の方法

1. 変更前: e80f3f3 の clone（一時ディレクトリ）に一時タグを付け、`build_template_distribution.py` で生成した（実施済み。105 ファイル）
2. 変更後: 実装をコミットした後、同じ方法で、変更後のコミットから生成する
3. ファイルの集合と中身を比べる。`.platform-harness-source.json` は、`manifest_version`・`source_commit`・`publisher_revision` 以外のキーが一致することを確かめる
4. 生成先は一時ディレクトリ（リポジトリの外）に置き、比較の後で捨てる

## 変換（transformations）とゾーンの関係（記録）

- 変換の対象のうち、`CLAUDE.md` と `docs/procedures/derived-project-rollout.md` はハーネスゾーンにある。この2つは、正典の blob と配布物の中身が違う。I（チェックサム）は、正典のファイルではなく、**生成した配布物**からチェックサムを作る必要がある
- ほかの変換の対象（`AGENTS.md`、`README.md`、`docs/harness-guide.md`）は混在ゾーンで、どれも「正典だけにある参照」を消すための変換である。K・E1 で分離すると、変換が要らなくなるものがある

## ゾーンで気づいたこと（記録）

- `.claude/settings.json`（ハーネス）は、派生でプロジェクトの MCP の許可を足す可能性がある（Outfit パイロットでは Merge manually だった）。I で「ハーネスゾーンは release と同一」を求めると、ここが引っかかる可能性がある
- `scripts/metered_automation_policy.json`（ハーネス）は、派生がアダプタを外すときに直す前提がある（`derived-customization.md`）。記録（`derived-deviations.md`）の優先で扱える

## 影響範囲

```
distribution/template-manifest.json                      (変更: zones を追加、schema_version 2)
scripts/build_template_distribution.py                   (変更: ゾーンの読み込みと検証)
tests/distribution/test_template_distribution.py          (変更: フィクスチャと振る舞いのテスト)
docs/procedures/derived-project-rollout.md                (変更: フェーズ2)
docs/procedures/derived-customization.md                  (変更: 想定済みの差分、記録の表の2行)
.steering/20261208-manifest-zones/                        (新規)
```
