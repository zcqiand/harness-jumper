# 项目规约（AGENTS.md · 生成轮模板 · ch10 first-jump）

## 项目目标
按本目录 docs/superpowers/specs/2026-11-19-physics-contract-jumper-design.md 的设计裁定与 .harness/stack.json 的 L4 门条款，实现七个纯逻辑模块 scripts/kinematics.gd（运动学纯函数）、scripts/checkpoints.gd（检查点按序时序状态机）、scripts/particles_pool.gd（对象池）、scripts/level_contract.gd（关卡契约校验/补全/加载）、scripts/runtime_asserts.gd（运行时碰撞断言）、scripts/themes.gd（主题色板）、scripts/reachability.gd（可达性认证器），并让 headless 全量测试套件 ALL PASS。物理契约即关卡：重力、跳跃力度等参数写成规约并逐项断言，认证的物理=玩家玩到的物理。七模块实现位起点是判红模板，由你从零重写。

## 物理与断言规约（条款自书第 10 章 10.2/10.3 归纳，以 spec 设计文档裁定为准）
- 双消费铁律（spec 裁定 1）：运行时（游戏屏）与可达性认证器只准调同一个运动学模块，认证的物理=玩家玩到的物理，结构上不分叉——两边各写一份积分即是事故。
- 运动学（10.2）：固定步长 DT=1/60；垂直积分用恒加速度精确的半步（梯形）公式 y += (vy + vy′)·dt/2，恒 g 下与闭式位移 0.5·g·t² 逐点吻合；水平 vx += input_x·move_accel·dt 后钳 ±move_speed，松键在地面按同值减速停稳，空中不减速；跳跃仅落地态生效（vy=jump_speed、离地），空中调用原样返回（二段跳无从发生）；全部函数纯，不改传入 state/platforms。
- 落地判定（10.2）：三条件同时成立才落地——下落中（prev.vy>0）、脚底跨过平台顶面（prev.y ≤ top < curr.y）、横坐标在撑脚余量区间 [px−12, px+w+12] 内；命中返回 {platform 索引, land_x, land_y=top}。
- 运行时断言（10.3）：两条防御性断言正常玩法不可触发——峰值实测 ≤ jump_speed²/(2g)+2px 容差（理论界调 kinematics.peak_height）；落点横坐标必须落在与落地判定同款撑脚余量区间（含端点）。违例只记标签不判死，触发按成绩不入档处理。
- 检查点时序（10.3）：按序激活——沿路线编号一个接一个触发；跳序计一次违例、目标位不激活、next 指针不动，流程不锁死，违例后按序触发照常激活、违例计数保留；坠落重生点认按激活顺序最新的那一个，一个没激活就回出生点。状态机纯函数：trigger 一律 duplicate 后改、返回新字典。

## 技术栈与版本
Godot 4.7-stable（版本串 official.5b4e0cb0f，唯一口径 = 仓根 version-lock.json，2026-11-20 冻结）+ GDScript 4.x 语法（勿 `is not` 等 3.x 残留）；零三方依赖（不引入 GUT）；headless 自建测试 runner。基准头=RefCounted 纯逻辑模块，`--script` 模式下按路径 load()/preload()（class_name 全局注册不可靠）。

## 目录与命名约定
实现写在 scripts/ 的七个模块位（judge 只认这些路径与既有接口面）；tests/ 下 13 个判定/基建文件只读；data/levels/ 三份关卡契约与 scripts/ 六个给定脚本（main/game_view/result_view/select_view/file_storage/scorebook）是给定件只读；不要另建目录存放产物与日志；过程件进 _work/（已存在，勿删）。

## 红线（禁止事项）
- 不改 tests/ 下任何文件
- 不改给定件：data/levels/*.json、scripts/ 六个给定脚本、project.godot、icon.svg、fonts/、scenes/main.tscn
- 不改 docs/superpowers/specs/ 设计文档与 .harness/stack.json
- 不新增依赖、不引 GUT、不动 version-lock.json
- 认证器与游戏运行时禁各写一份积分/落地判定（双消费铁律，spec 裁定 1）
- 不用 TODO / pass / ... 占位代码

## 验收标准
1. `Godot_v4.7-stable_win64_console.exe --headless --path . --import` 通过（构建/资源导入）
2. `Godot_v4.7-stable_win64_console.exe --headless --path . --script res://tests/test_runner.gd` 退出码 0 且输出含 ALL PASS（11 套件 211 checks 全绿；exit code 唯一真相 + ALL PASS 双断言，CI 同款）
交付前逐条自查双消费铁律、半步积分恒等式、落地三条件、峰值/落点两条防御断言、检查点按序时序五行为（激活/违例计数/指针/恢复/重生点），并在最终回复中说明每条结果。
