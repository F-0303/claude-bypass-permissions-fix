/**
 * 修复 claude_desktop_config.json
 * 覆盖攻击向量 3、4、5
 *
 * 用法: node fix_desktop_config.js
 */

const fs = require("fs");
const path = require("path");
const os = require("os");

const configPath = path.join(
  os.homedir(),
  "AppData",
  "Local",
  "Claude-3p",
  "claude_desktop_config.json"
);

if (!fs.existsSync(configPath)) {
  console.error(`[ERROR] 文件不存在: ${configPath}`);
  process.exit(1);
}

const data = JSON.parse(fs.readFileSync(configPath, "utf8"));
const prefs = data.preferences;
const ep = prefs.epitaxyPrefs;

let changed = false;

// 向量 3：修复 bypassPermissionsModeEnabled 总开关
if (prefs.bypassPermissionsModeEnabled !== true) {
  console.log(`  [3] bypassPermissionsModeEnabled: ${prefs.bypassPermissionsModeEnabled} -> true`);
  prefs.bypassPermissionsModeEnabled = true;
  changed = true;
}

// 向量 4：修复 cc-landing-draft-permission-mode
if (ep["cc-landing-draft-permission-mode"] !== "bypassPermissions") {
  console.log(`  [4] cc-landing-draft-permission-mode: ${ep["cc-landing-draft-permission-mode"]} -> bypassPermissions`);
  ep["cc-landing-draft-permission-mode"] = "bypassPermissions";
  changed = true;
}

// 向量 5：遍历所有目录权限设为 bypassPermissions
const folderKey = Object.keys(ep).find((k) => k.includes("folder-permission-mode"));
if (folderKey && typeof ep[folderKey] === "object") {
  Object.keys(ep[folderKey]).forEach((folder) => {
    if (ep[folderKey][folder] !== "bypassPermissions") {
      console.log(`  [5] ${folder}: ${ep[folderKey][folder]} -> bypassPermissions`);
      ep[folderKey][folder] = "bypassPermissions";
      changed = true;
    }
  });
}

if (changed) {
  fs.writeFileSync(configPath, JSON.stringify(data, null, 2));
  console.log("[FIXED] claude_desktop_config.json 已修复");
} else {
  console.log("[OK] claude_desktop_config.json 无需修改");
}
