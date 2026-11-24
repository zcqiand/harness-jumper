# impl/ — 被测模块运行槽位

生成轮（codex）产出的七模块快照落这里（`_work/runs/rN/impl-snapshot/` 为过程件旁路，
本目录为人工查验正式位）。实现位路径 = 轮工作目录 `scripts/{kinematics,checkpoints,
particles_pool,level_contract,runtime_asserts,themes,reachability}.gd`，接口面以
`judge/`（tests/ 冻结判定件）与给定六个脚本（main/game_view/result_view/select_view/
file_storage/scorebook）的调用面为准。
