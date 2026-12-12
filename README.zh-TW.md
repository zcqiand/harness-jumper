# harness-jumper

[English](README.md) | [简体中文](README.zh-CN.md) | 繁體中文 | [日本語](README.ja.md)

書《Harness 工程：Codex 智慧遊戲開發入門》（xr-know-022）配套倉——Godot 平臺跳躍遊戲。

| 欄位 | 值 |
|------|------|
| 繫結章節 | ch10 平臺跳躍 |
| 技術棧 | GDScript（Godot 4.x）+ JSON 關卡契約 |
| 狀態 | 三關閉環（2026-11-19 physics-contract 批次收官：物理契約即關卡雙閘認證+三主題關卡集） |

工程紀律見 [CLAUDE.md](CLAUDE.md)。

## 玩法

- 三態閉環：選關屏 → 遊戲屏 → 結算屏。選關屏自動掃描 `data/levels/*.json` 生成關卡卡片；
  主題（classic/moon/candy）換關即換配色，物理引數（gravity/jump_speed/move_speed）換關即換手感
- 按滿左/右移動，跳躍鍵起跳；平臺單向頂面碰撞
- 檢查點必須按序觸發，亂序觸發計違例（成績不入檔）；墜落出底界 deaths+1、
  回最近啟用檢查點重生
- 執行時斷言（認證第二閘）：空中峰值超過理論界（jump_speed²/2g+容差）或落點出
  撐腳區間，本局成績不入檔

## 關卡集

| 關卡 | 主題 | 物理指紋 | 說明 |
|------|------|------|------|
| jump_001 | classic | 980/-450/220 | 入門階梯關，雙檢查點 |
| jump_002 | candy | 980/-450/220 | 雙檢查點+墜落捷徑：從上層平臺跳下去直通 goal 更近 |
| moon_001 | moon | 160/-260/200 | 月球 showcase：低重力大跨度三連跳鏈，同一佈局 classic 引數不可達（認證閘會拒載）——換關即換物理世界的可證樣本 |

## 測試

```bash
"D:/qiand-life/3-resources/8-ego/software/godot/Godot_v4.7-stable_win64_console.exe" --headless --path . --script res://tests/test_runner.gd
```

exit code 是唯一真相：0=全綠（11 套件），非 0=按 FAIL 行修。

## 關卡集認證門檻

`tests/test_levels.gd` 掃描 `data/levels/*.json`，每關斷言：

- 契約合法（`validate==""`）
- 全平臺可達（`certify.ok==true`）——不可達關卡在認證閘（`load_level`）當場拒載
- 關卡集三關齊全；moon_001 額外斷言 gravity==160，且同一佈局喂 classic 引數必須不可達
  （「classic 玩不了、moon 玩得了」的 showcase 承諾雙向釘住）

加關/改關跑一次 runner 即可：認證門檻套件自動掃到新關。

## 部署

tag push（`v*`）→ CI deploy job（agent 家族 web-only 變體，docs/families/agent.md 遊戲段）：
Godot headless 匯出 Web 產物 → 單映象 `zcqiand/harness-jumper-web`（latest+tag 雙份）→
VPS 拉映象起容器（host 127.0.0.1:5310）→ `https://hjumper.xiangru.uk`。

本地匯出（產物落 `_work/`，gitignore）：

```bash
"D:/qiand-life/3-resources/8-ego/software/godot/Godot_v4.7-stable_win64_console.exe" --headless --path . --export-release "Web" _work/build-web/index.html
```

## 配套書籍及章節對映

> 同一案例倉後續接入其他書籍時，在此節下新增書籍小節。

### 書一《Harness 工程：Codex 智慧遊戲開發入門》

- 書稿定位：xr-know-022，第 10 章正文程式碼塊掛本倉 `source=` 錨點
- 配套版本：`v0.1.4-20261120`（registry 凍結 tag，程式碼以此為準）

| 章 | 章題 | 對應原始檔 |
| :--- | :--- | :--- |
| 10 | 平臺跳躍 | `scripts/select_view.gd` + `scripts/game_view.gd` + `scripts/kinematics.gd` + `scripts/checkpoints.gd` + `scripts/main.gd` + `scripts/result_view.gd` + `scripts/scorebook.gd` + `scripts/file_storage.gd` + `scripts/level_contract.gd` + `scripts/themes.gd` + `scripts/reachability.gd` + `scripts/runtime_asserts.gd` + `scripts/particles_pool.gd` |

