# Restricted first-install trial — advance disclosure and agreement

**BLANK TEMPLATE — not signed, not consent obtained, not installation approval.**
Complete privately before any installation; do not put names, device identifiers,
signatures, customer records or completed forms in this public repository.
Read with [release notes](PREVIEW-RELEASE-NOTES.md) and
[package checklist](PREVIEW-INSTALL-CHECKLIST.md). Offer the customer's preferred
language; resolve questions before requesting a decision. Silence is not consent.

## 中文告知（必须在运行安装器之前）

本次为 Rigarus 首次受限功能试用，不是最终 UAT 或生产上线。若无其他合格测试设备，
当前准确安装包尚未完成独立 Windows 11 设备上的新装、升级、卸载重装、离线
WebView2 和系统重启数据保留验收。已通过的 CI、旧候选 GUI 或安装包哈希不能证明
您的设备兼容，也不能保证资料保留。

可能风险：安装或启动失败；WebView2/本地服务/企业策略不兼容；升级、卸载重装或
重启后设置与记录丢失、损坏或无法访问；恢复能力不足而无法自动退回原状。现有
合成备份/恢复工程验证不构成真实客户资料的完整灾难恢复保证。

范围仅为约定设备和独立合成资料上的功能体验；不得导入真实客户/员工/项目数据、
替换现有数据库、依赖其正式派工或启用生产 Daily/Apply/Restore/Publish。
软件其他主数据及旧半天保存仍可能写入，不能把它当作全局只读。正式 PDF/Excel
不在本次范围。不要用本软件存放唯一副本。

您可以拒绝或推迟安装，先看文档或后续演示；试用可停止。安装、管理员权限提示、
运行时安装及任何设备重启都必须事先列入同意范围，不默认为全部允许。遇到组织
策略/安全软件拦截应停止，不通过关闭防护、改变策略或删除恢复文件继续。

## English disclosure (before running the installer)

This is Rigarus's first restricted feature trial, not final UAT or production.
Without a qualified separate test device, this exact package has not completed
independent Windows11 fresh install, upgrade, uninstall/reinstall, offline
WebView2 and post-OS-restart retention tests. CI, an older candidate GUI pass and
a matching checksum do not establish compatibility or guarantee data retention
on your device.

Risks include failed installation/startup; WebView2/local-service/managed-policy
incompatibility; lost, damaged or inaccessible settings/records after an upgrade,
reinstall or restart; and no verified automatic customer rollback/recovery route.
Synthetic backup/recovery engineering tests are not complete disaster-recovery
assurance for real customer information.

Only the agreed device and isolated synthetic data are in scope. Do not import
real customer/employee/project information, replace an existing database, rely
on dispatch, or enable production Daily/Apply/Restore/Publish. Other master/legacy
saves can still write; this is not an entirely read-only application. Formal
PDF/Excel is excluded. Do not use this as the only copy of data.

You may decline/postpone installation and review documents or a later demo, and
may stop the trial. Installation, administrator prompts, runtime installation and
any device restart require explicit scope agreement; none is assumed. Stop at
organization/security-policy restrictions rather than disabling protection,
changing policy or deleting recovery evidence.

## Private record to complete / 私下填写

| Item | Required entry (blank until actually agreed) |
| --- | --- |
| Agreement record ID / date / disclosure language | ____ |
| Customer authorized contact and device operator | ____ (local/private only) |
| Device alias; supported Windows11 x64; lawful OS; isolated data verified | ____ |
| Exact app version / source commit / NSIS filename / SHA-256 | ____ |
| Source of package / owner distribution approval reference | ____ |
| Missing qualification tests and known limits explained | ____ |
| Data risk and lack of verified customer restore/rollback explained | ____ |
| No existing Rigarus/business profile will be touched; reversible preparation verified | ____ (if not provable, STOP) |
| Permitted actions: install / runtime prerequisite / upgrade / uninstall / restart | ____ (each explicit; unchecked actions prohibited) |
| Independent synthetic practice profile and evidence plan | ____ (no real data; no engineering gate opening) |
| Stop conditions / private support contact / stop-and-preserve plan | ____ |
| Customer decision | ____ (Agree to stated scope / Decline / Postpone) |
| Customer affirmative confirmation and date, after questions answered | ____ (local/private only) |
| Owner approval for this exact restricted installation/distribution | ____ (separate from customer agreement) |

**No preselected acceptance.** If either customer agreement or owner approval is
missing, do not install or send the package. Changing the package, device or scope
requires updated disclosure/approval before continuing. Record only a sanitized
status/reference publicly. Customer agreement records willingness to undertake
the stated trial; it does not make unperformed tests PASS, waive security/licence
controls, grant production writing or authorize a public GitHub Release.
