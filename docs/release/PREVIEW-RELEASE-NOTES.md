# First Preview — release notes and short operating guide

**DRAFT / NOT PUBLISHED.** 中文与 English below describe the inspected main
`41f8271cefcca300d7a511a0c33faa7270dc56f8`, application0.1.0. This is not a named
Release Candidate or distribution approval. `v0.1.0-preview.1` remains a proposed
tag; app/sidecar/installer version alignment must be resolved before publication.
Use the [current audit](../acceptance/2026-12-01-issue-143-preview-readiness.md)
and [installer checklist](PREVIEW-INSTALL-CHECKLIST.md), not an older PASS.

## 中文 — 客户应先了解

本版用于有限功能体验及反馈，正式 PDF/Excel 不在范围内，后续在首次反馈后开发。
它不是正式派工、生产软件批准或最终 UAT。默认 Daily/Apply/Restore/Publish
生产门禁继续关闭；**软件并非全局只读**，项目、员工及旧半天等既有保存仍可能写入。
仅使用维护人员核实的独立合成资料，不输入真实员工、项目或客户数据。

没有合格独立测试设备时，首次客户安装属于**未经完整安装验证的受限试用**。
新装、离线 WebView2、升级、卸载重装及系统重启后的数据保留尚未验证。
可能出现安装/启动失败、运行时或企业策略不兼容、升级后无法读取资料、设置或
记录丢失、以及当前不具备已验证的客户回滚/恢复路径。不要把它作为唯一资料副本。
客户必须在安装前阅读并明确同意[风险与试用范围](PREVIEW-TRIAL-CONSENT.md)，
所有者还须独立批准准确的包及分发/安装范围。没有同意则不安装；可以先审阅文档。

### 可以查看什么

- 首次就绪九步引导；Previous/Next/Skip/Finish/Close/Escape；Help 重播。
- Project/WorkItem、People/Crew/Foreman、Rig 台账与搜索；只在合成资料中练习保存。
- Job Schedule、Crew Board、Employee Week：保留 FullDayDraft 和 Legacy AM/PM；
  按类型、ID、修订 Locate。Home Crew 和默认 Rig 不代表当天实际安排。
- Working Calendars/Availability：只读 Full Day Daily Evidence 对照旧 AM/PM；
  未记录不等于可用，两个旧半天正面状态不证明全天合格。
- Auto-Recommend 的明确正整数 Remaining Days、最早完工/开工排序、资源告警。
- Preview Impact / Preview Downstream Impact：Before/After、独立锁、原因、
  Current/Stale、取消；连锁使用匹配的临时合成审核 JSON，不是正式依赖管理器。
- 已支持的 Draft 历史/版本只读检查、Help/外观设置。备份浏览/校验与工程测试
  恢复应按可用范围理解；普通客户不能据此创建生产备份或恢复数据库。

### 建议的线性体验

只有上述安装前条件完成后：核对版本/哈希 → 安装并记录退出码 → 启动/引导 →
查看合成项目及人员 → 对照每日/半天证据 → 查看混合周历与类型化搜索 →
检查只读推荐/影响比较并取消 → 读取已有历史 → 正常退出/重开并核对资料。
空数据库没有排班或推荐证据是正常情况，不能伪造样例；没有已审核练习资料时
先做空库导航，不开启工程开关来补齐功能。

## English — scope and risks before installation

This Preview is for limited feature feedback before formal PDF/Excel development.
It is not approved production dispatch or final UAT. Daily/Apply/Restore/Publish
production gates remain closed. **The whole app is not read-only:** master-data
and legacy workflows can save. Use only a maintainer-verified isolated synthetic
environment; do not enter real people, projects or customer information.

If no qualified separate test device is available, the first customer install is
an **installation-unqualified restricted trial**. Fresh/offline WebView2 install,
upgrade, uninstall/reinstall and data retention after an OS restart are untested
for this package. Installation/startup may fail, local runtime or managed-device
policies may be incompatible, and upgrade/reinstall/restart may lose or render
data/settings inaccessible. A verified customer rollback/recovery procedure is
not currently available. Do not rely on this software as the only copy of data.
The customer must agree to the [advance disclosure](PREVIEW-TRIAL-CONSENT.md)
before installation; separate owner approval must identify the exact package,
recipient/device and distribution/install scope. No agreement means no install.

### Available review areas

Nine-step tour and Help replay; synthetic Project/WorkItem/People/Crew/Foreman/Rig
management; mixed Full Day/Legacy weekly boards and Employee Week; typed search/
Locate; read-only daily calendar/Availability alongside legacy evidence; explicit
positive Remaining Days, Earliest Finish/Start, warnings; single/multi-WorkItem
Before/After preview with temporary synthetic inputs; supported read-only history;
Help and Appearance. Current is scoped freshness at a read, not a resource
reservation. Missing evidence stays Pending; all proposals remain unconfirmed.

No chain save, lock-override editor, completion workflow, formal Publish/export,
customer-data import, customer whole-DB recovery or complete disaster recovery is
included. Synthetic test switches are maintainer engineering controls, not
customer enablement instructions. Do not copy foreign-profile JSON into the review.

After approved installation: verify version/hash → tour → synthetic projects and
resources → daily/legacy evidence → mixed week/typed Locate → read-only proposal/
impact/cancel → existing history → close/reopen and inspect persistence. Empty
data is not an error. If no reviewed fixture is available, limit the session to
empty-data navigation; do not manufacture permissions or demo records.

## Shared limitations and feedback / 限制及反馈

The [audit](../acceptance/2026-12-01-issue-143-preview-readiness.md) lists incomplete
Narrator/DPI/performance, current installed-main and recovery qualifications.
Old164 candidate native4/4 and main CI are different evidence layers.
Keep130 D10 and all uncertain pending/request/receipt files untouched. Do not
change security/licensing policies, delete WAL/SHM or reinstall to force recovery.

On error: stop saves/upgrade/reinstall; record the displayed result and original
request ID locally, close normally if safe, and contact the owner through the
agreed private channel. Unknown/NotFound is not proof of failure. Do not click
Save repeatedly or reset a profile. No rollback success is promised.

Feedback record: candidate version + source/hash, safe device alias/OS/WebView2,
module, expected/actual result, minimal synthetic steps, PASS/FAIL/BLOCKED/NOT RUN,
impact, and Bug / Change Request / Question / Training. Keep full logs, screenshots,
paths, agreements and databases local/private; public Issues receive sanitized
reproductions only. Never post customer/personnel information or recovery files.

Reviewer outcome is blank until actually reviewed: **Accepted / Accepted with
conditions / Rejected**. State conditions, owner, retest and date. Limited feature
feedback does not satisfy final UAT, production approval or Release approval.
