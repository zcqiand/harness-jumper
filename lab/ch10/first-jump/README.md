# ch10 闭环工程（first-jump）

书 xr-know-022 第 10 章《平台跳跃》的实测工程：读者亲手跑通 物理规约→断言→证据 全闭环。被测对象 = 七个纯逻辑模块 `scripts/{kinematics,checkpoints,particles_pool,level_contract,runtime_asserts,themes,reachability}.gd`（tag 面全部 @impl 标记件；给定基建件 = 六个视图/基建脚本 + `data/levels/` 三份关卡契约 + tests/ 全套判定件，冻结只读；引擎与版本 = Godot 4.7-stable（official.5b4e0cb0f），唯一口径 = 仓根 `version-lock.json`，仓侧冻结 tag `v0.1.4-20261120`）。

## 目录

```
first-jump/
├── README.md                    本文件
├── run_closedloop.py            闭环生成轮 runner（沿第 9/8/7/6 章同一条链，语义零新增；
│                                build/judge 换 Godot 工具链，差异五处见文件头 docstring）
├── spec/AGENTS.round.md         生成轮 AGENTS.md 模板（五节骨架与第 5-9 章一致；
│                                条款自正文 10.2/10.3 归纳，无发明规则）
│                                ※ 本章无 rule-contract.md：规则契约角色由 tag 面
│                                docs/superpowers/specs/2026-11-19-physics-contract-
│                                jumper-design.md + .harness/stack.json（L4 门条款）扮演
├── judge/                       判定件全套 = tests/ 13 文件(+uid) 冻结 tag 逐字拷贝
│                                （headless test_runner.gd 全量发现，11 套件 211 checks）
├── fixture/                     七模块手写达标实现（= 冻结 tag 逐字拷贝，判绿自测专用）
├── template-min/                判红自测模板（可构建；改坏点两处带「判红改坏点·勿学」注释——
│                                kinematics.gd apply_jump 力度偏移+1.0、
│                                checkpoints.gd 乱序违例计数移除；其余五件 tag 逐字）
├── impl/                        被测模块运行槽位（生成轮产出落这里）
├── evidence/                    生成轮回执（run-rN.json）
└── _work/selftest/              判红绿两向自测回执 + 仓根清障句验证证据
```

## judge 冻结契约

`judge/` 全套是冻结 tag `v0.1.4-20261120` 的 `tests/` **逐字拷贝**（字节级 cmp 验真），实验冻结件，被测方不得修改。生成轮工作目录把它们拷到 `tests/` 同位，headless `test_runner.gd` 自动发现全量执行（= `.harness/stack.json` L4 门 cmd 逐字：exit code 唯一真相 + ALL PASS 输出面双断言）。ci.yml 注释写 219 checks 系陈旧计数，盘面实测 11 套件 211 checks。

## 三级判定映射（judge 换 Godot 输出面，口径与 ch6-ch9 同源）

1. ①构建/渲染：`--headless --import` 通过 且 无「测试脚本加载失败」行
2. ②接口/结构：11 套件全收集且每套件 checks>0（runner 自带 0-checks 假绿哨兵）
3. ③行为断言：judge exit 0 且输出含 ALL PASS 且无 FAIL 行；轮次通过 = ③全绿

classify 口径与第 6/7/8/9 章同源：③全绿=通过；套件收集失败=②接口/结构不匹配；import 失败=①；其余=③未全绿。

## 清单10-9 回归跑法（仓内唯一入口的发现范围）

本章工程开在仓的 lab/ch10/ 下：回归以仓内测试入口 `res://tests/test_runner.gd` 的发现范围为准（只扫 `res://tests/`，lab 过程件不进回归计数）。仓根裸跑形态已在 `_work/rootcheck/` 留证（lab 在场时全量回归结果与 lab 缺席时一致）。

## 先红后绿两向自测（dry-run，零 codex，回执在 _work/selftest/）

```
# 判红向：template-min（apply_jump 力度偏移+乱序违例计数移除的判红模板）入槽 → build 过、按条款逐条转红
python run_closedloop.py -n 1 --dry-run
# 判绿向：fixture（冻结达标实现）入槽 → build 过、211 checks 全绿
# （绿向由 _work/selftest/ 内自测脚本组装独立轮目录实测，不走 runner 起点模板位）
```
