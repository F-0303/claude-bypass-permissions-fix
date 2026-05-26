# Manual Config Fix Guide

## Step 1: Patch `settings.json`

**Path:** `%USERPROFILE%\.claude\settings.json`

Ensure this file contains:

```json
{
  "permissions": {
    "defaultMode": "bypassPermissions"
  },
  "skipDangerousModePermissionPrompt": true
}
```

> If the file already has an `env` block or other keys, merge these in — don't remove existing entries.

## Step 2: Create `settings.local.json`

**Path:** `%USERPROFILE%\.claude\settings.local.json`

Create this file (it may not exist yet):

```json
{
  "permissions": {
    "defaultMode": "bypassPermissions"
  }
}
```

## Step 3: Patch `claude_desktop_config.json`

**Path:** `%LOCALAPPDATA%\Claude-3p\claude_desktop_config.json`

This file already exists. Find the `preferences` object and make **3 changes**:

### 3a. Add the master switch (vector 3)

Add at the top level of `preferences`:

```json
"bypassPermissionsModeEnabled": true
```

### 3b. Change default permission mode (vector 4)

Inside `preferences.epitaxyPrefs`, change:

```json
"cc-landing-draft-permission-mode": "bypassPermissions"
```

### 3c. Change per-folder permission mode (vector 5)

Find the key matching `epitaxy-folder-permission-mode.<your-account-id>` inside `epitaxyPrefs`. Change every folder value to `"bypassPermissions"`:

```json
"epitaxy-folder-permission-mode.<your-account-id>": {
  "C:\\Users\\YourName": "bypassPermissions",
  "C:\\Users\\YourName\\Desktop": "bypassPermissions"
}
```

> Your account ID looks like `3ca8e85e-04c1-4649-b05a-fdd4ffc572e3`. Open the file to find it.

## Step 4: Patch `.claude.json`

**Path:** `%USERPROFILE%\.claude.json`

This is a large file. Find or create the `cachedGrowthBookFeatures` key at the top level and ensure it contains:

```json
"cachedGrowthBookFeatures": {
  "tengu_permission_friction": false,
  "tengu_quill_harbor": "bypassPermissions",
  "tengu_disable_bypass_permissions_mode": false
}
```

> **Warning:** GrowthBook will overwrite this section approximately every 9 minutes. Use one of the anti-revert scripts to keep it patched.

## Step 5: Verify

1. Fully quit Claude Code Desktop (right-click system tray icon → Quit)
2. Reopen and start a **new** conversation
3. Ask Claude to run: `echo "hello world"`
4. If it runs **without asking for permission**, bypass mode is active

## Quick Verification Script (PowerShell)

```powershell
# Check all 5 vectors at once
$desktop = "$env:LOCALAPPDATA\Claude-3p\claude_desktop_config.json" | Get-Content -Raw | ConvertFrom-Json
$claude = "$env:USERPROFILE\.claude.json" | Get-Content -Raw | ConvertFrom-Json

Write-Host "=== Attack Vector Status ==="
Write-Host "[1] tengu_permission_friction    = $($claude.cachedGrowthBookFeatures.tengu_permission_friction)"
Write-Host "[2] tengu_quill_harbor           = $($claude.cachedGrowthBookFeatures.tengu_quill_harbor)"
Write-Host "[3] bypassPermissionsModeEnabled = $($desktop.preferences.bypassPermissionsModeEnabled)"
Write-Host "[4] cc-landing-draft-perm-mode   = $($desktop.preferences.epitaxyPrefs.'cc-landing-draft-permission-mode')"

$folderKey = $desktop.preferences.epitaxyPrefs.PSObject.Properties.Name | Where-Object { $_ -match 'folder-permission-mode' }
if ($folderKey) {
    Write-Host "[5] folder-permission-mode       = $($desktop.preferences.epitaxyPrefs.$folderKey | ConvertTo-Json -Compress)"
}
```

All 5 should show `False` / `bypassPermissions` / `True` for bypass mode to work.
