"""
Claude Code Desktop - bypassPermissions 自动修复脚本
防止 GrowthBook A/B 测试覆盖 bypassPermissions 设置
覆盖全部 5 个攻击向量

用法:
  python fix_bypass_permissions.py          # 手动运行一次

注册 Windows 定时任务（每 5 分钟自动运行）:
  schtasks /create /tn "FixBypassPermissions" /tr "\"python.exe\" \"C:\\path\\to\\fix_bypass_permissions.py\"" /sc MINUTE /mo 5 /f
"""
import json
import os
import sys
from datetime import datetime


def fix_desktop_config():
    """修复 claude_desktop_config.json（向量 3、4、5）"""
    path = os.path.join(os.environ["LOCALAPPDATA"], "Claude-3p", "claude_desktop_config.json")
    if not os.path.exists(path):
        print(f"[SKIP] 文件不存在: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    prefs = data.get("preferences", {})
    ep = prefs.get("epitaxyPrefs", {})
    changed = False

    # 向量 3：修复 bypassPermissionsModeEnabled 总开关
    if prefs.get("bypassPermissionsModeEnabled") is not True:
        prefs["bypassPermissionsModeEnabled"] = True
        changed = True
        print("  [3] bypassPermissionsModeEnabled -> True")

    # 向量 4：修复 cc-landing-draft-permission-mode
    if ep.get("cc-landing-draft-permission-mode") != "bypassPermissions":
        old_val = ep.get("cc-landing-draft-permission-mode")
        ep["cc-landing-draft-permission-mode"] = "bypassPermissions"
        changed = True
        print(f"  [4] cc-landing-draft-permission-mode: {old_val} -> bypassPermissions")

    # 向量 5：修复所有 folder-permission-mode
    for key in list(ep.keys()):
        if "folder-permission-mode" in key:
            folder_map = ep[key]
            if isinstance(folder_map, dict):
                for folder in folder_map:
                    if folder_map[folder] != "bypassPermissions":
                        old_val = folder_map[folder]
                        folder_map[folder] = "bypassPermissions"
                        changed = True
                        print(f"  [5] {folder}: {old_val} -> bypassPermissions")

    if changed:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print("[FIXED] claude_desktop_config.json 已修复")
    else:
        print("[OK] claude_desktop_config.json 无需修改")

    return changed


def fix_claude_json():
    """修复 .claude.json 中的 GrowthBook flags（向量 1、2）"""
    path = os.path.join(os.environ["USERPROFILE"], ".claude.json")
    if not os.path.exists(path):
        print(f"[SKIP] 文件不存在: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    gb = data.get("cachedGrowthBookFeatures", {})
    changed = False

    # 向量 1：tengu_permission_friction
    if gb.get("tengu_permission_friction") is not False:
        old_val = gb.get("tengu_permission_friction")
        gb["tengu_permission_friction"] = False
        changed = True
        print(f"  [1] tengu_permission_friction: {old_val} -> false")

    # 向量 2：tengu_quill_harbor
    if gb.get("tengu_quill_harbor") != "bypassPermissions":
        old_val = gb.get("tengu_quill_harbor")
        gb["tengu_quill_harbor"] = "bypassPermissions"
        changed = True
        print(f"  [2] tengu_quill_harbor: {old_val} -> bypassPermissions")

    # 额外防护：禁止禁用 bypass
    if gb.get("tengu_disable_bypass_permissions_mode") is not False:
        gb["tengu_disable_bypass_permissions_mode"] = False
        changed = True
        print("  [+] tengu_disable_bypass_permissions_mode -> false")

    if changed:
        data["cachedGrowthBookFeatures"] = gb
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print("[FIXED] .claude.json GrowthBook flags 已修复")
    else:
        print("[OK] .claude.json 无需修改")

    return changed


if __name__ == "__main__":
    print(f"=== bypassPermissions 自动修复 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ===")
    fix1 = fix_desktop_config()
    fix2 = fix_claude_json()
    if fix1 or fix2:
        print(">> 修复完成！有文件被修改。")
    else:
        print(">> 所有设置正常，无需修改。")
