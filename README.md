# Claude Code Desktop Bypass Permissions Fix

> 解决 Claude Code Desktop 中 `bypassPermissions` 模式被 GrowthBook A/B 测试覆盖的问题

## 问题描述

在 Claude Code Desktop 中，即使设置了 `permissions.defaultMode: "bypassPermissions"`，新会话仍以 **Accept Edits** 模式启动。

**根本原因：** Anthropic 使用 GrowthBook A/B 测试系统，每约 9 分钟从服务器同步 feature flags 到本地文件，覆盖用户的权限设置。

## 5 个攻击向量

| # | 文件 | 字段 | 作用 |
|---|------|------|------|
| 1 | `~/.claude.json` | `cachedGrowthBookFeatures.tengu_permission_friction` | 阻止切换权限模式 |
| 2 | `~/.claude.json` | `cachedGrowthBookFeatures.tengu_quill_harbor` | 强制新会话使用 acceptEdits |
| 3 | `claude_desktop_config.json` | `preferences.bypassPermissionsModeEnabled` | Bypass 总开关 |
| 4 | `claude_desktop_config.json` | `preferences.epitaxyPrefs.cc-landing-draft-permission-mode` | 新会话默认权限模式 |
| 5 | `claude_desktop_config.json` | `preferences.epitaxyPrefs.epitaxy-folder-permission-mode` | 每个目录的权限模式锁定 |

## 两种修复方案

### 方案一：Node.js 脚本（手动运行）

需要分别运行两个脚本修复不同文件：

```bash
# 修复 claude_desktop_config.json（向量 3、4、5）
node fix_desktop_config.js

# 修复 .claude.json GrowthBook flags（向量 1、2）
node fix_growthbook_flags.js
```

### 方案二：Python 脚本 + Windows 定时任务（全自动）

一个脚本修复全部 5 个攻击向量，并通过 Windows 任务计划程序每 5 分钟自动运行：

```bash
# 手动运行一次测试
python fix_bypass_permissions.py

# 注册 Windows 定时任务（每 5 分钟自动运行）
schtasks /create /tn "FixBypassPermissions" /tr "\"python.exe\" \"C:\path\to\fix_bypass_permissions.py\"" /sc MINUTE /mo 5 /f
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `fix_bypass_permissions.py` | 方案二：Python 修复脚本（修复全部 5 个向量） |
| `fix_desktop_config.js` | 方案一：Node.js 脚本（修复向量 3、4、5） |
| `fix_growthbook_flags.js` | 方案一：Node.js 脚本（修复向量 1、2） |
| `QUICK_FIX.md` | 手动修复 4 个配置文件的步骤 |
| `FIX_GUIDE.md` | 完整的两种方案对比文档 |

## 快速开始

### 1. 手动修复配置文件

参考 `QUICK_FIX.md` 修改以下文件：

- `~/.claude/settings.json` — 添加 `permissions.defaultMode`
- `~/.claude/settings.local.json` — 创建并设置 bypassPermissions
- `%LOCALAPPDATA%\Claude-3p\claude_desktop_config.json` — 修改 3 处配置
- `~/.claude.json` — 添加 GrowthBook flags

### 2. 设置防回退脚本

**选择方案一（Node.js）：**

```bash
node fix_desktop_config.js
node fix_growthbook_flags.js
```

**或选择方案二（Python + 定时任务）：**

```bash
python fix_bypass_permissions.py
```

### 3. 重启验证

1. 完全退出 Claude Code Desktop（系统托盘右键 → 退出）
2. 重新打开，开一个新对话
3. 让 Claude 执行 bash 命令，如：`echo "hello world"`
4. 如果**不需要确认就直接执行**，说明绕过权限模式已生效

## 方案对比

| 对比项 | 方案一（Node.js） | 方案二（Python + 定时任务） |
|--------|------------------|--------------------------|
| 脚本数量 | 2 个 | 1 个 |
| 自动化 | 手动运行 | Windows 定时任务每 5 分钟自动运行 |
| 依赖 | Node.js | Python |
| 攻击向量覆盖 | 分两个脚本覆盖 | 一个脚本覆盖全部 |

## 备选方案

如果 Desktop 版本始终有问题，可以直接用 CLI 模式，不受 GrowthBook 影响：

```bash
claude --dangerously-skip-permissions
```

## 相关 Issue

- [#61860](https://github.com/anthropics/claude-code/issues/61860) — 官方 Issue
- [#62205](https://github.com/anthropics/claude-code/issues/62205) — 根本原因 Issue
- #61415 — macOS: can't enable bypass, reverts to Accept Edits
- #61436 — Desktop always starts in Accept Edits despite settings.json
- #36168 — Bypass permissions broken in all versions newer than v2.1.77

## License

MIT
