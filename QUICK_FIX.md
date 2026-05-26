# 手动修复步骤

## 步骤 1：修改 settings.json

**路径：** `C:\Users\<你的用户名>\.claude\settings.json`

```json
{
  "permissions": {
    "defaultMode": "bypassPermissions"
  },
  "skipDangerousModePermissionPrompt": true
}
```

## 步骤 2：创建 settings.local.json

**路径：** `C:\Users\<你的用户名>\.claude\settings.local.json`

```json
{
  "permissions": {
    "defaultMode": "bypassPermissions"
  }
}
```

## 步骤 3：修改 claude_desktop_config.json

**路径：** `%LOCALAPPDATA%\Claude-3p\claude_desktop_config.json`

在 `preferences` 中修改以下 3 处：

```json
{
  "preferences": {
    "bypassPermissionsModeEnabled": true,
    "epitaxyPrefs": {
      "cc-landing-draft-permission-mode": "bypassPermissions",
      "epitaxy-folder-permission-mode.<你的账号ID>": {
        "C:\\Users\\<你的用户名>": "bypassPermissions"
      }
    }
  }
}
```

## 步骤 4：修改 .claude.json

**路径：** `C:\Users\<你的用户名>\.claude.json`

在文件中添加或修改 `cachedGrowthBookFeatures`：

```json
{
  "cachedGrowthBookFeatures": {
    "tengu_disable_bypass_permissions_mode": false,
    "tengu_permission_friction": false,
    "tengu_quill_harbor": "bypassPermissions"
  }
}
```

## 步骤 5：重启验证

1. 完全退出 Claude Code Desktop（系统托盘右键 → 退出）
2. 重新打开，开一个新对话
3. 让 Claude 执行 bash 命令验证
