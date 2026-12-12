# harness-jumper

[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | 日本語

書籍『Harnessエンジニアリング：Codex AIゲーム開発入門』（xr-know-022）の連動リポジトリ——Godot のプラットフォームジャンプゲームです。

| 項目 | 値 |
|------|------|
| 紐付け章 | ch10 プラットフォームジャンプ |
| 技術スタック | GDScript（Godot 4.x）+ JSON レベル契約 |
| 状態 | 3画面クローズドループ（2026-11-19 physics-contract バッチ収官：物理契約イコールレベルの二重ゲート認証＋3テーマのレベルセット） |

エンジニアリング規律は [CLAUDE.md](CLAUDE.md) を参照してください。

## プレイ方法

- 3状態クローズドループ：ステージ選択画面 → ゲーム画面 → リザルト画面。ステージ選択画面は `data/levels/*.json` を自動走査してレベルカードを生成します。
  テーマ（classic/moon/candy）はステージ替えとともに配色が切り替わり、物理パラメータ（gravity/jump_speed/move_speed）はステージ替えとともに操作感が切り替わります
- 左右を押し続けて移動、ジャンプボタンで跳躍。プラットフォームは上面からのみ衝突します
- チェックポイントは順番どおりに発動する必要があり、順序違反は違例として数えられます（成績は記録されません）。下部境界外への落下で deaths+1 となり、
  最後に有効化されたチェックポイントでリスポーンします
- 実行時アサーション（認証の第2ゲート）：空中ピークが理論上限（jump_speed²/2g＋許容誤差）を超えた場合、または着地点が足場区間外に出た場合、
  その対局の成績は記録されません

## レベルセット

| レベル | テーマ | 物理フィンガープリント | 説明 |
|------|------|------|------|
| jump_001 | classic | 980/-450/220 | 導入用の階段レベル。チェックポイント 2 つ |
| jump_002 | candy | 980/-450/220 | チェックポイント 2 つ＋落下ショートカット：上層プラットフォームから飛び降りると goal への距離がより短くなります |
| moon_001 | moon | 160/-260/200 | 月面ショーケース：低重力・大跨距の三連ジャンプチェーン。同じ配置に classic パラメータを与えると到達不能（認証ゲートがロード拒否）——ステージ替えイコール物理世界の切替を示せる実証サンプルです |

## テスト

```bash
"D:/qiand-life/3-resources/8-ego/software/godot/Godot_v4.7-stable_win64_console.exe" --headless --path . --script res://tests/test_runner.gd
```

exit code が唯一の真実です：0＝全グリーン（11 スイート）、0 以外＝FAIL 行に従って修正します。

## レベルセット認証ゲート

`tests/test_levels.gd` が `data/levels/*.json` を走査し、各レベルごとにアサーションを行います：

- 契約が正当であること（`validate==""`）
- 全プラットフォームに到達可能であること（`certify.ok==true`）——到達不能レベルは認証ゲート（`load_level`）でその場でロード拒否されます
- レベルセットに 3 レベルが揃っていること。moon_001 はさらに gravity==160 のアサーションに加え、同じ配置に classic パラメータを与えた場合は必ず到達不能で
  あることも検証します（「classic では遊べず moon では遊べる」というショーケースの約束を双方向で釘付けにしています）

レベルの追加・変更は runner を一度実行するだけです：認証ゲートスイートが新しいレベルを自動的に拾います。

## デプロイ

tag push（`v*`）→ CI deploy job（agent ファミリーの web-only バリアント、docs/families/agent.md のゲームセクション）：
Godot headless が Web 成果物をエクスポート → 単一イメージ `zcqiand/harness-jumper-web`（latest と tag の二本立て）→
VPS がイメージを取得してコンテナを起動（host 127.0.0.1:5310）→ `https://hjumper.xiangru.uk`。

ローカルエクスポート（成果物は `_work/` に落ちます。gitignore 済み）：

```bash
"D:/qiand-life/3-resources/8-ego/software/godot/Godot_v4.7-stable_win64_console.exe" --headless --path . --export-release "Web" _work/build-web/index.html
```

## 連動書籍と章対応マップ

> 同一ケースリポジトリを今後他の書籍でも利用する場合は、この節の下に書籍小節を追加してください。

### 書籍1『Harnessエンジニアリング：Codex AIゲーム開発入門』

- 書籍位置づけ：xr-know-022。第10章の本文コードブロックに本リポジトリの `source=` アンカーを付けています
- 対応バージョン：`v0.1.4-20261120`（registry凍結タグ。コードはこのタグを基準とします）

| 章 | 章題 | 対応ソースファイル |
| :--- | :--- | :--- |
| 10 | プラットフォームジャンプ | `scripts/select_view.gd` + `scripts/game_view.gd` + `scripts/kinematics.gd` + `scripts/checkpoints.gd` + `scripts/main.gd` + `scripts/result_view.gd` + `scripts/scorebook.gd` + `scripts/file_storage.gd` + `scripts/level_contract.gd` + `scripts/themes.gd` + `scripts/reachability.gd` + `scripts/runtime_asserts.gd` + `scripts/particles_pool.gd` |
