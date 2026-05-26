# Claude Code Desktop — Bypass Permissions Fix

> A toolkit to fix `bypassPermissions` mode being silently reverted to **Accept Edits** by Anthropic's GrowthBook A/B testing system.

## The Problem

When using Claude Code Desktop, setting `permissions.defaultMode: "bypassPermissions"` in your config files does **not** persist. New sessions still start in **Accept Edits** mode with the message:

> "Bypass Permissions mode isn't enabled. The session started in Accept Edits — enable Bypass Permissions in Settings to use it."

## Root Cause

Anthropic uses a **GrowthBook A/B testing** system that syncs feature flags from their servers to local config files approximately every **9 minutes**. This overwrites your manually configured permission settings across **5 attack vectors** — local config keys that GrowthBook silently resets to restrictive defaults.

## The 5 Attack Vectors

GrowthBook overwrites settings in **two files**. All 5 must be patched simultaneously for bypass mode to stick:

| # | File | Key | What It Does |
|---|------|-----|--------------|
| 1 | `~/.claude.json` | `cachedGrowthBookFeatures.tengu_permission_friction` | Blocks permission mode switching when truthy |
| 2 | `~/.claude.json` | `cachedGrowthBookFeatures.tengu_quill_harbor` | Forces new sessions to use `acceptEdits` when not `"bypassPermissions"` |
| 3 | `claude_desktop_config.json` | `preferences.bypassPermissionsModeEnabled` | **Master switch** — must be `true` for bypass mode to work at all |
| 4 | `claude_desktop_config.json` | `preferences.epitaxyPrefs.cc-landing-draft-permission-mode` | Default permission mode for new sessions |
| 5 | `claude_desktop_config.json` | `preferences.epitaxyPrefs.epitaxy-folder-permission-mode.<accountId>` | Per-folder permission mode lock |

**Important:** Vector 3 is the master switch. Without `bypassPermissionsModeEnabled: true`, none of the other settings take effect.

## File Locations (Windows)

| Config File | Path |
|------------|------|
| User settings | `%USERPROFILE%\.claude\settings.json` |
| Local settings | `%USERPROFILE%\.claude\settings.local.json` |
| Desktop config | `%LOCALAPPDATA%\Claude-3p\claude_desktop_config.json` |
| GrowthBook cache | `%USERPROFILE%\.claude.json` |

## Two Solutions

### Solution A: Node.js Scripts (Manual)

Two separate scripts that fix different files. Run them manually whenever permissions revert.

**Fix vectors 3, 4, 5** (Desktop config):
```bash
node fix_desktop_config.js
```

**Fix vectors 1, 2** (GrowthBook flags):
```bash
node fix_growthbook_flags.js
```

### Solution B: Python Script + Windows Task Scheduler (Fully Automated)

One script that fixes **all 5 vectors** in a single run. Register it as a Windows Scheduled Task to run every 5 minutes, defeating GrowthBook's ~9-minute sync cycle.

```bash
# Run once manually to test
python fix_bypass_permissions.py

# Register as Windows Scheduled Task (runs every 5 minutes)
schtasks /create /tn "FixBypassPermissions" /tr "\"python.exe\" \"C:\path\to\fix_bypass_permissions.py\"" /sc MINUTE /mo 5 /f
```

## Quick Start

### Step 1: Patch Config Files Manually

Modify the following 4 files. See `QUICK_FIX.md` for exact JSON snippets.

1. **`~/.claude/settings.json`** — Add `permissions.defaultMode` and `skipDangerousModePermissionPrompt`
2. **`~/.claude/settings.local.json`** — Create with `permissions.defaultMode: "bypassPermissions"`
3. **`%LOCALAPPDATA%\Claude-3p\claude_desktop_config.json`** — Set `bypassPermissionsModeEnabled: true`, change permission mode keys to `"bypassPermissions"`
4. **`~/.claude.json`** — Add `cachedGrowthBookFeatures` with `tengu_permission_friction: false`, `tengu_quill_harbor: "bypassPermissions"`

### Step 2: Set Up Anti-Revert Script

Choose one:

```bash
# Option A: Node.js (manual)
node fix_desktop_config.js
node fix_growthbook_flags.js

# Option B: Python (automated)
python fix_bypass_permissions.py
```

### Step 3: Verify

1. Fully quit Claude Code Desktop (system tray → Quit)
2. Reopen and start a new conversation
3. Ask Claude to run a bash command like `echo "hello world"`
4. If it executes **without asking for confirmation**, bypass mode is working

## Solution Comparison

| Criteria | Solution A (Node.js) | Solution B (Python + Task Scheduler) |
|----------|---------------------|-------------------------------------|
| Scripts needed | 2 (run separately) | 1 (all-in-one) |
| Automation | Manual only | Windows Task Scheduler every 5 min |
| Runtime dependency | Node.js | Python |
| Attack vector coverage | Split across 2 scripts | All 5 in one script |
| Anti-revert protection | None (must remember to run) | Automatic, defeats GrowthBook sync |

## Files in This Repo

| File | Description |
|------|-------------|
| `README.md` | This file |
| `fix_bypass_permissions.py` | Solution B: Python script — fixes all 5 attack vectors |
| `fix_desktop_config.js` | Solution A: Node.js — fixes vectors 3, 4, 5 (Desktop config) |
| `fix_growthbook_flags.js` | Solution A: Node.js — fixes vectors 1, 2 (GrowthBook flags) |
| `QUICK_FIX.md` | Manual config file patching guide with exact JSON |

## How the Scripts Work

### Python (`fix_bypass_permissions.py`)

Reads both target JSON files, checks each of the 5 attack vectors, and writes back corrected values only if something changed. Outputs a log of what was fixed (or confirms everything is already correct). The script uses `%USERPROFILE%` and `%LOCALAPPDATA%` environment variables so it works for any Windows user without modification.

### Node.js (`fix_desktop_config.js` / `fix_growthbook_flags.js`)

Same logic as the Python script, but split into two files matching the two target config files. Uses `os.homedir()` for cross-user compatibility.

## Managing the Scheduled Task

```powershell
# Create (every 5 minutes)
schtasks /create /tn "FixBypassPermissions" /tr "\"python.exe\" \"C:\path\to\fix_bypass_permissions.py\"" /sc MINUTE /mo 5 /f

# Check status
schtasks /query /tn "FixBypassPermissions" /fo LIST

# Run immediately
schtasks /run /tn "FixBypassPermissions"

# Delete
schtasks /delete /tn "FixBypassPermissions" /f
```

## Alternative: CLI Mode

If the Desktop app continues to fight you, bypass the entire issue with CLI mode. The CLI is **not** affected by GrowthBook:

```bash
claude --dangerously-skip-permissions
```

This gives you the same unrestricted permission mode without any config file patching, but you lose the Desktop GUI.

## Known Related Issues

- [#61860](https://github.com/anthropics/claude-code/issues/61860) — Primary issue report
- [#62205](https://github.com/anthropics/claude-code/issues/62205) — Root cause analysis (GrowthBook)
- [#61415](https://github.com/anthropics/claude-code/issues/61415) — macOS: can't enable bypass, reverts to Accept Edits
- [#61436](https://github.com/anthropics/claude-code/issues/61436) — Desktop always starts in Accept Edits despite settings.json
- [#61958](https://github.com/anthropics/claude-code/issues/61958) — Notification fires on every session despite correct settings
- [#36168](https://github.com/anthropics/claude-code/issues/36168) — Bypass permissions broken in versions newer than v2.1.77
- [#62267](https://github.com/anthropics/claude-code/issues/62267) — Desktop toggle ON but worker spawns with acceptEdits

## License

MIT
