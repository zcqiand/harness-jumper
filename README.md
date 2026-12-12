# harness-jumper

English | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md)

Companion repo for the book *Harness Engineering: Getting Started with Codex AI Game Development* (xr-know-022) — a Godot platformer game.

| Field | Value |
|------|------|
| Bound chapters | ch10 Platformer |
| Tech stack | GDScript (Godot 4.x) + JSON level contracts |
| Status | Three-screen closed loop (2026-11-19 physics-contract batch wrapped: physics-contract-as-level dual-gate certification + three themed level sets) |

See [CLAUDE.md](CLAUDE.md) for engineering discipline.

## Gameplay

- Three-state closed loop: level-select screen → game screen → result screen. The level-select screen auto-scans `data/levels/*.json` to build level cards;
  switching levels switches the theme (classic/moon/candy) color scheme, and switching levels switches the physics parameters (gravity/jump_speed/move_speed) for a different feel
- Hold left/right to move, jump button to leap; platforms collide only on their top face
- Checkpoints must be triggered in order; out-of-order triggers count as violations (the run is not recorded). Falling below the bottom boundary adds deaths+1 and
  respawns you at the most recently activated checkpoint
- Runtime assertions (the second certification gate): if the airborne peak exceeds the theoretical bound (jump_speed²/2g + tolerance) or the landing point leaves the
  supporting platform span, the run is not recorded

## Level sets

| Level | Theme | Physics fingerprint | Notes |
|------|------|------|------|
| jump_001 | classic | 980/-450/220 | Introductory staircase level with two checkpoints |
| jump_002 | candy | 980/-450/220 | Two checkpoints + a drop shortcut: jumping down from the upper platform reaches the goal faster |
| moon_001 | moon | 160/-260/200 | Moon showcase: a low-gravity, long-span triple-jump chain; the same layout is unreachable with classic parameters (the certification gate refuses to load it) — a demonstrable sample that switching levels switches the physics world |

## Tests

```bash
"D:/qiand-life/3-resources/8-ego/software/godot/Godot_v4.7-stable_win64_console.exe" --headless --path . --script res://tests/test_runner.gd
```

The exit code is the single source of truth: 0 = all green (11 suites); non-zero = fix according to the FAIL lines.

## Level-set certification gate

`tests/test_levels.gd` scans `data/levels/*.json` and asserts, for every level:

- The contract is valid (`validate==""`)
- All platforms are reachable (`certify.ok==true`) — unreachable levels are rejected on the spot by the certification gate (`load_level`)
- The level set contains all three levels; moon_001 additionally asserts gravity==160, and that the same layout must be unreachable when fed classic parameters
  (the showcase promise — "unplayable in classic, playable in moon" — is pinned in both directions)

To add or modify a level, just run the runner once: the certification-gate suite automatically picks up new levels.

## Deployment

tag push (`v*`) → CI deploy job (the agent-family web-only variant, games section of docs/families/agent.md):
Godot headless exports the Web build → single image `zcqiand/harness-jumper-web` (both latest and tag) →
the VPS pulls the image and starts the container (host 127.0.0.1:5310) → `https://hjumper.xiangru.uk`.

Local export (artifacts go to `_work/`, gitignored):

```bash
"D:/qiand-life/3-resources/8-ego/software/godot/Godot_v4.7-stable_win64_console.exe" --headless --path . --export-release "Web" _work/build-web/index.html
```

## Companion Books and Chapter Mapping

> When this case repo is later adopted by other books, add a new book subsection under this section.

### Book 1: *Harness Engineering: Getting Started with Codex AI Game Development*

- Book: xr-know-022; code blocks in the body text of chapter 10 carry `source=` anchors bound to this repo
- Companion version: `v0.1.4-20261120` (frozen tag in the registry; the code follows this tag)

| Ch | Chapter title | Source files |
| :--- | :--- | :--- |
| 10 | Platformer | `scripts/select_view.gd` + `scripts/game_view.gd` + `scripts/kinematics.gd` + `scripts/checkpoints.gd` + `scripts/main.gd` + `scripts/result_view.gd` + `scripts/scorebook.gd` + `scripts/file_storage.gd` + `scripts/level_contract.gd` + `scripts/themes.gd` + `scripts/reachability.gd` + `scripts/runtime_asserts.gd` + `scripts/particles_pool.gd` |
