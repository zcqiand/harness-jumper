#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ch10 first-jump closed-loop round runner (codex generation rounds).

沿第 9 章 harness-maze lab/ch09/first-maze/run_closedloop.py（再上溯 = 第 8 章
harness-snake first-snake、第 7 章 first-game、第 6 章 first-loop）同一条链：
组装轮工作目录 → codex exec 递单 → build → judge → 回执落盘，五段禁改语义。
差异仅五处，逐条声明：
  1. REPO = harness-jumper 仓根；TEMP_BASE = ch10jump；递单提示词与正文 10.5
     逐字一致：「阅读 docs/superpowers/specs/2026-11-19-physics-contract-jumper-design.md
     与 .harness/stack.json 的 L4 门条款，按其完成本任务。」——本章无 rule-contract.md /
     仓根 AGENTS.md（tag 面没有），由 spec 设计文档 + stack.json L4 门扮演规则契约角色，
     AGENTS.md 按生成轮模板（spec/AGENTS.round.md，条款自正文 10.2/10.3 归纳）落轮内。
  2. 被测对象 = 七个纯逻辑模块 scripts/{kinematics,checkpoints,particles_pool,
     level_contract,runtime_asserts,themes,reachability}.gd（tag 面全部 @impl 标记件）；
     给定基建件只读 = 六个视图/基建脚本（main/game_view/result_view/select_view/
     file_storage/scorebook）+ data/levels 三份关卡契约 + tests/ 全套判定件 13 文件 +
     脚手架（project.godot / icon.svg+import / fonts 子集字体+import / scenes/main.tscn）
     + spec 设计文档 + stack.json + 空 _work/ 目录（test_reachability 落 fixture 用）。
     轮工作目录起点模板 = template-min 判红模板七件，codex 从零重写七模块。
  3. build/judge 换 Godot 工具链（探针实测 2026-11-23）：build = headless --import
     （exit 0，10.5s）；judge = headless 跑 res://tests/test_runner.gd 全量（=stack.json
     L4 门 cmd 逐字；11 套件 211 checks，exit 0 + 输出面 ALL PASS 双断言，3.0s；
     ci.yml 注释写 219 checks 系陈旧计数，以盘面实测 211 为准）。
  4. 三级判定映射（ch6-ch9 同源口径，judge 换 Godot 输出面）：
     ①render_ok = build（--import exit 0）过 且 无「测试脚本加载失败」行
     ②structure_ok = 11 套件全收集且每套件 checks>0（runner 自带 0-checks 假绿哨兵）
     ③behavior_ok = judge exit 0 且 输出含 ALL PASS 且 无 FAIL 行；轮次通过 = ③全绿。
     classify 口径与 ch6/7/8/9 同源。
  5. CODEX_TIMEOUT_S = 2700（守卫窗，沿 ch8/ch9）。

Usage:
  python run_closedloop.py -n 1            # run round 1 (real codex exec)
  python run_closedloop.py -n 3            # rounds 1..3
  python run_closedloop.py -n 1 --dry-run  # self-test, codex never touched
  python run_closedloop.py -n 1 --keep     # keep the round workdir after run

Round workdir: %TEMP%/ch10jump/impl-r<N>, composed at prepare time（自 REPO 仓根
verbatim 拷贝，组装前断言仓工作区零改动——未跟踪仅 handoff.json 与 lab/）：
  - 脚手架：project.godot / icon.svg(+import) / fonts/noto_sc_subset.otf(+import) /
    scenes/main.tscn
  - 给定基建脚本：scripts/{main,game_view,result_view,select_view,file_storage,scorebook}.gd(+uid)
  - 起点模板：scripts/{kinematics,checkpoints,particles_pool,level_contract,
    runtime_asserts,themes,reachability}.gd(+uid) ← template-min 判红模板
  - 判定件：tests/ 全套 13 文件(+uid) ← lab judge/ 冻结拷贝（tag 逐字）
  - 关卡契约：data/levels/{jump_001,jump_002,moon_001}.json
  - 规约件：docs/superpowers/specs/2026-11-19-physics-contract-jumper-design.md +
    .harness/stack.json（提示词指名，逐字）+ AGENTS.md（spec/AGENTS.round.md 模板）
  - 空 _work/ 目录（test_reachability 写临时 fixture）

codex exec params frozen from ch5-ch9 precedent (零改动照抄):
  -C <workdir> -s workspace-write --skip-git-repo-check --color never -o <msg>
  codex resolves to the codex.CMD shim -> cmd /c (CreateProcess can't exec .cmd).
  --dry-run never invokes codex in any form (no --version either).

Judge: Godot headless res://tests/test_runner.gd（全量 11 套件 211 checks）。
  输出面只打 FAIL 标签行与逐套件计数行；13 骨架键（清单10-10 tests 键）逐一
  映射：标签未出现在 FAIL 行 = passed。Evidence: evidence/run-r<N>.json —
  three-level verdict + 13-key tests map + suites 计数 + stage timings（正式件）。
  Round artifacts (import/test logs, impl snapshot) go to _work/runs/r<N>/（transient）。
  --dry-run receipts go to _work/dryrun/ and never block real rounds.

detect_infra_fail(): codex 401/auth-type failures are recorded as infra_fail
  — a separate category that never pollutes game-verdict statistics
  (ch5 B2 试跑判例, ch6-ch9 同款). On infra_fail the round workdir is kept
  for debugging even without --keep.

Idempotent: a real round whose evidence/run-r<N>.json exists is skipped.
Default cleans the round workdir after a normal run; --keep preserves it.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../harness-jumper/lab/ch10/first-jump
REPO = HERE.parents[2]                          # .../harness-jumper
TEMPLATE = HERE / "template-min"
JUDGE = HERE / "judge"
SPEC = HERE / "spec"
EVIDENCE = HERE / "evidence"
RUNS = HERE / "_work" / "runs"
DRYRUN_OUT = HERE / "_work" / "dryrun"
TEMP_BASE = Path(os.environ.get("TEMP", os.environ.get("TMP", "."))) / "ch10jump"

# Godot 4.7-stable（version-lock 冻结串；--version 实测 = 4.7.stable.official.5b4e0cb0f）
GODOT_EXE = r"D:\qiand-life\3-resources\8-ego\software\godot\Godot_v4.7-stable_win64_console.exe"
IMPORT_TIMEOUT_S = 300
JUDGE_TIMEOUT_S = 600

# ch5 dual-arm 实测定版参数（零改动照抄；超时沿 ch8/ch9 守卫窗 2700s）
CODEX_SANDBOX_FLAGS = ["-s", "workspace-write"]
CODEX_EXTRA_FLAGS = ["--skip-git-repo-check", "--color", "never"]
CODEX_TIMEOUT_S = 2700

# 正文 10.5 递单提示词（逐字）
ROUND_PROMPT = (
    "阅读 docs/superpowers/specs/2026-11-19-physics-contract-jumper-design.md "
    "与 .harness/stack.json 的 L4 门条款，按其完成本任务。"
)

# 待实现七模块（tag 面 @impl 标记件；起点 = template-min 判红模板）
IMPL_MODULES = [
    "kinematics", "checkpoints", "particles_pool", "level_contract",
    "runtime_asserts", "themes", "reachability",
]
# 给定基建脚本（只读；消费七模块的视图/存储层）
GIVEN_SCRIPTS = [
    "main", "game_view", "result_view", "select_view",
    "file_storage", "scorebook",
]
# 脚手架（自仓根 verbatim）
SCAFFOLD_FILES = [
    "project.godot",
    "icon.svg", "icon.svg.import",
    "fonts/noto_sc_subset.otf", "fonts/noto_sc_subset.otf.import",
    "scenes/main.tscn",
    "data/levels/jump_001.json", "data/levels/jump_002.json", "data/levels/moon_001.json",
    "docs/superpowers/specs/2026-11-19-physics-contract-jumper-design.md",
    ".harness/stack.json",
]
# 清单10-10 回执骨架 13 键（tests 字段）
SKELETON_KEYS = [
    "free fall 60 frames位移=0.5*g*t^2",
    "input_x=1 60 frames vx=move_speed",
    "apply_jump vy=-420",
    "find_landing hits platform 0",
    "check_peak 89.9 within cap",
    "check_landing 653 off platform",
    "out-of-order violation counted",
    "respawn latest activated = points[1]",
    "池空 acquire → -1",
    "双释放 free 不重复入队",
    "unknown theme -> unknown-theme",
    "jump_001 certifies reachable",
    "moon_001 gravity=160",
]
EXPECTED_SUITES = 11
# 全量账面：判定件冻结后 checks 总数恒 219（11 套件盘面实测，与 ci.yml 注释一致）。
# 哨兵：GDScript 无 try/catch，套件中途脚本崩（如 res://_work 缺目录致 FileAccess
# 返回 null 后 abort）会留下「部分 checks + 0 failed」假绿形态——总账对不上即结构红。
# （2026-11-23 探针实录：git archive 树缺空 _work/ 目录 → test_reachability 10/18
# checks 假绿 ALL PASS；round 工作目录恒带空 _work/，跑满 219。）
EXPECTED_CHECKS = 219

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def run(cmd, **kw):
    """subprocess.run that resolves .cmd/.bat shims via cmd /c on Windows."""
    exe = Path(cmd[0])
    if exe.suffix.lower() in (".cmd", ".bat"):
        cmd = ["cmd", "/c"] + cmd
    return subprocess.run(cmd, text=True, encoding="utf-8", errors="replace", **kw)


def codex_exe():
    found = shutil.which("codex")
    if not found:
        raise RuntimeError("codex CLI not found on PATH")
    return found


def codex_version():
    p = run([codex_exe(), "--version"], capture_output=True, timeout=30)
    return (p.stdout or p.stderr or "").strip()


def assert_repo_clean():
    """组装前置断言：仓工作区零改动（未跟踪仅 handoff.json 与 lab/，无跟踪文件改动）。"""
    p = subprocess.run(["git", "status", "--porcelain"], cwd=str(REPO),
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=30)
    for line in p.stdout.splitlines():
        if not line.startswith("??"):
            raise RuntimeError(f"repo working tree modified: {line}")
        path = line[3:].strip().rstrip("/")
        if path == "handoff.json" or path == "lab" or path.startswith("lab/") or path.startswith("lab\\"):
            continue
        raise RuntimeError(f"unexpected untracked path: {path}")


def prepare_workdir(round_no: int) -> Path:
    assert_repo_clean()
    work = TEMP_BASE / f"impl-r{round_no}"
    if work.exists():
        shutil.rmtree(work)
    for d in ("scripts", "tests", "data/levels", "scenes", "fonts",
              "docs/superpowers/specs", ".harness", "_work"):
        (work / d).mkdir(parents=True)
    for rel in SCAFFOLD_FILES:
        shutil.copy2(REPO / rel, work / rel)
    for name in GIVEN_SCRIPTS:
        shutil.copy2(REPO / "scripts" / f"{name}.gd", work / "scripts" / f"{name}.gd")
        shutil.copy2(REPO / "scripts" / f"{name}.gd.uid", work / "scripts" / f"{name}.gd.uid")
    for name in IMPL_MODULES:  # 起点模板 = template-min 判红模板
        shutil.copy2(TEMPLATE / f"{name}.gd", work / "scripts" / f"{name}.gd")
        shutil.copy2(TEMPLATE / f"{name}.gd.uid", work / "scripts" / f"{name}.gd.uid")
    for item in JUDGE.iterdir():  # 判定件全套（13 .gd + 13 .uid）冻结逐字
        if item.is_file():
            shutil.copy2(item, work / "tests" / item.name)
    shutil.copy2(SPEC / "AGENTS.round.md", work / "AGENTS.md")
    if (work / "fixture").exists() or (work / "template-min").exists():
        raise RuntimeError("fixture/template leaked into round workdir")  # 防答案泄漏红线
    return work


def run_codex(work: Path, artifacts: Path) -> int:
    prompt = ROUND_PROMPT
    exe = codex_exe()
    cmd = [
        exe, "exec",
        "-C", str(work),
        *CODEX_SANDBOX_FLAGS,
        *CODEX_EXTRA_FLAGS,
        "-o", str(artifacts / "codex-last-message.txt"),
        prompt,
    ]
    if exe.lower().endswith((".cmd", ".bat")):
        cmd = ["cmd", "/c"] + cmd  # CreateProcess can't exec .cmd/.bat directly
    with open(artifacts / "codex-stdout.log", "w", encoding="utf-8") as logf:
        try:
            p = subprocess.run(
                cmd, stdout=logf, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                cwd=str(work), timeout=CODEX_TIMEOUT_S,
            )
            return p.returncode
        except subprocess.TimeoutExpired:
            logf.write(f"\n[codex timed out after {CODEX_TIMEOUT_S}s]\n")
            return 124


def detect_infra_fail(artifacts: Path, codex_exit) -> str | None:
    """ch5 B2 试跑判例：codex 认证过期等基础设施失败不得计入游戏判定类别。

    codex_exit != 0 且 stdout 呈 401/token 过期特征、last-message 为空 → 本轮作废。
    """
    if codex_exit in (None, 0):
        return None
    try:
        log = (artifacts / "codex-stdout.log").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    auth_markers = (
        "refresh token has expired",
        "status=401",
        "invalid_jwt",
        "Unauthorized",
    )
    if not any(m in log for m in auth_markers):
        return None
    msg = artifacts / "codex-last-message.txt"
    if msg.exists() and msg.stat().st_size > 0:
        return None
    return "codex_infra_fail（认证/运行时失败，本轮无效，不计入游戏判定）"


def run_build(work: Path, artifacts: Path):
    """Godot headless --import（探针实测 exit 0 / 10.5s）。"""
    t0 = datetime.now()
    p = run([GODOT_EXE, "--headless", "--path", str(work), "--import"],
            capture_output=True, timeout=IMPORT_TIMEOUT_S)
    sec = round((datetime.now() - t0).total_seconds(), 1)
    (artifacts / "build.log").write_text(
        (p.stdout or "") + "\n--- stderr ---\n" + (p.stderr or ""), encoding="utf-8")
    return p.returncode == 0, p.returncode, sec


def run_judge(work: Path, artifacts: Path, build_ok: bool):
    """Godot headless 全量判定（= stack.json L4 门 cmd 逐字）。

    返回 (exit, tests, collection_error, 三级布尔, suites 计数, 耗时)。
    """
    t0 = datetime.now()
    p = run([GODOT_EXE, "--headless", "--path", str(work),
             "--script", "res://tests/test_runner.gd"],
            capture_output=True, timeout=JUDGE_TIMEOUT_S)
    sec = round((datetime.now() - t0).total_seconds(), 1)
    out_text = (p.stdout or "") + "\n--- stderr ---\n" + (p.stderr or "")
    (artifacts / "judge-run.log").write_text(out_text, encoding="utf-8")
    judge_exit = p.returncode

    fail_labels: list[str] = []
    suites: dict[str, dict] = {}
    load_failures: list[str] = []
    all_pass_line = None
    for line in out_text.splitlines():
        line = line.strip()
        if line.startswith("FAIL: 测试脚本加载失败") or "测试脚本加载失败" in line:
            load_failures.append(line)
        elif line.startswith("FAIL: "):
            fail_labels.append(line[len("FAIL: "):].strip())
        elif line.startswith("[suite] "):
            m = re.match(r"\[suite\] (\S+) — (\d+) checks, (\d+) failed", line)
            if m:
                suites[m.group(1)] = {
                    "checks": int(m.group(2)), "failed": int(m.group(3))}
        elif line.startswith("ALL PASS"):
            all_pass_line = line
        elif line.startswith("FAILED ("):
            all_pass_line = None if "0 failures" not in line else all_pass_line

    tests = {}
    for key in SKELETON_KEYS:
        tests[key] = "failed" if any(key in f for f in fail_labels) else "passed"

    n_suites = len(suites)
    total_checks_now = sum(s["checks"] for s in suites.values())
    structure_ok = (
        n_suites == EXPECTED_SUITES
        and total_checks_now == EXPECTED_CHECKS
        and not load_failures
        and all(s["checks"] > 0 for s in suites.values())
    )
    render_ok = build_ok and not load_failures
    behavior_ok = (judge_exit == 0 and all_pass_line is not None
                   and not fail_labels and structure_ok)
    levels = {"render_ok": render_ok, "structure_ok": structure_ok,
              "behavior_ok": behavior_ok}
    collection_error = None
    if load_failures:
        collection_error = "; ".join(load_failures)[:800]
    elif n_suites != EXPECTED_SUITES:
        collection_error = f"expected {EXPECTED_SUITES} suites, got {n_suites}"
    return judge_exit, tests, fail_labels, suites, all_pass_line, collection_error, levels, sec


def classify(build_ok: bool, levels: dict) -> str:
    if levels["behavior_ok"]:
        return "通过（③全绿）"
    if not levels["structure_ok"]:
        return "接口/结构不匹配（②）"
    if not build_ok:
        return "构建失败（①）"
    return "行为断言未全绿（③）"


def run_round(round_no: int, ver: str, dry_run: bool, keep: bool) -> dict:
    tag = f"r{round_no}"
    receipt_path = (EVIDENCE if not dry_run else DRYRUN_OUT) / f"run-{tag}.json"
    if receipt_path.exists() and not dry_run:
        print(f"[skip] run-{tag}: evidence already exists")
        return {}
    artifacts = RUNS / tag
    artifacts.mkdir(parents=True, exist_ok=True)
    print(f"[prep] run-{tag}{' (dry-run)' if dry_run else ''}: composing workdir ...")
    work = prepare_workdir(round_no)
    t0 = datetime.now()

    if dry_run:
        codex_exit = None
        codex_sec = 0.0
        (artifacts / "codex-stdout.log").write_text(
            "[dry-run] codex exec skipped (auth blocked / self-test mode)\n",
            encoding="utf-8")
        print(f"[skip] run-{tag}: codex exec skipped (dry-run)")
    else:
        tc = datetime.now()
        codex_exit = run_codex(work, artifacts)
        codex_sec = round((datetime.now() - tc).total_seconds(), 1)

    build_ok, build_exit, build_sec = run_build(work, artifacts)
    (judge_exit, tests, fail_labels, suites, all_pass_line,
     coll_err, levels, judge_sec) = run_judge(work, artifacts, build_ok)
    infra_fail = detect_infra_fail(artifacts, codex_exit)
    category = infra_fail or classify(build_ok, levels)
    t1 = datetime.now()

    src = work / "scripts"
    if src.exists():
        shutil.copytree(src, artifacts / "impl-snapshot", dirs_exist_ok=True)

    total_checks = sum(s["checks"] for s in suites.values())
    receipt = {
        "round": round_no,
        "dry_run": dry_run,
        "codex_skipped": dry_run,
        "infra_fail": infra_fail is not None,
        "workdir": str(work),
        "workdir_kept": bool(keep or infra_fail),
        "start": t0.isoformat(timespec="seconds"),
        "end": t1.isoformat(timespec="seconds"),
        "duration_sec": round((t1 - t0).total_seconds(), 1),
        "codex_sec": codex_sec,
        "build_sec": build_sec,
        "judge_sec": judge_sec,
        "codex_exit": codex_exit,
        "codex_version": ver,
        "build_ok": build_ok,
        "build_exit": build_exit,
        "godot_version": "4.7.stable.official.5b4e0cb0f",
        "judge_cmd": f'Godot_v4.7-stable_win64_console.exe --headless --path . --script res://tests/test_runner.gd',
        "levels": levels,
        "passed": bool(levels["behavior_ok"]),
        "category": category,
        "judge_collection_error": coll_err,
        "judge_exit": judge_exit,
        "suites": suites,
        "total_checks": total_checks,
        "fail_labels": fail_labels,
        "all_pass_line": all_pass_line,
        "tests": tests,
    }
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")

    if keep or infra_fail:
        print(f"[keep] run-{tag}: workdir kept at {work}")
    else:
        shutil.rmtree(work, ignore_errors=True)
    print(f"[done] run-{tag}{' (dry-run)' if dry_run else ''}: "
          f"build={build_ok} structure={levels['structure_ok']} "
          f"behavior={levels['behavior_ok']} -> {category}")
    print(f"       checks={total_checks} failed_labels={len(fail_labels)} "
          f"evidence: {receipt_path}")
    return receipt


def main():
    ap = argparse.ArgumentParser(description="ch10 first-jump closed-loop round runner")
    ap.add_argument("-n", "--rounds", type=int, default=1,
                    help="round count; round i uses workdir impl-r<i>")
    ap.add_argument("--keep", action="store_true",
                    help="keep round workdir after run (default: clean up)")
    ap.add_argument("--dry-run", action="store_true",
                    help="self-test mode: compose workdir + build/judge chain only, "
                         "codex is never invoked (no exec, no --version)")
    args = ap.parse_args()

    if args.dry_run:
        ver = "dry-run (codex not touched)"
    else:
        ver = codex_version()
    print(f"codex: {ver}  repo: {REPO}  temp base: {TEMP_BASE}")
    for i in range(1, args.rounds + 1):
        run_round(i, ver, args.dry_run, args.keep)


if __name__ == "__main__":
    main()
