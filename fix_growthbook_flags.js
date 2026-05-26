/**
 * 修复 .claude.json 中的 GrowthBook flags
 * 覆盖攻击向量 1、2
 *
 * 用法: node fix_growthbook_flags.js
 */

const fs = require("fs");
const path = require("path");
const os = require("os");

const claudeJsonPath = path.join(os.homedir(), ".claude.json");

if (!fs.existsSync(claudeJsonPath)) {
  console.error(`[ERROR] 文件不存在: ${claudeJsonPath}`);
  process.exit(1);
}

const data = JSON.parse(fs.readFileSync(claudeJsonPath, "utf8"));
const gb = data.cachedGrowthBookFeatures || {};

let changed = false;

// 向量 1：tengu_permission_friction
if (gb.tengu_permission_friction !== false) {
  console.log(`  [1] tengu_permission_friction: ${gb.tengu_permission_friction} -> false`);
  gb.tengu_permission_friction = false;
  changed = true;
}

// 向量 2：tengu_quill_harbor
if (gb.tengu_quill_harbor !== "bypassPermissions") {
  console.log(`  [2] tengu_quill_harbor: ${gb.tengu_quill_harbor} -> bypassPermissions`);
  gb.tengu_quill_harbor = "bypassPermissions";
  changed = true;
}

// 额外防护：禁止禁用 bypass
if (gb.tengu_disable_bypass_permissions_mode !== false) {
  console.log(`  [+] tengu_disable_bypass_permissions_mode: ${gb.tengu_disable_bypass_permissions_mode} -> false`);
  gb.tengu_disable_bypass_permissions_mode = false;
  changed = true;
}

if (changed) {
  data.cachedGrowthBookFeatures = gb;
  fs.writeFileSync(claudeJsonPath, JSON.stringify(data, null, 2));
  console.log("[FIXED] .claude.json GrowthBook flags 已修复");
} else {
  console.log("[OK] .claude.json 无需修改");
}
