# #168 第一阶段所有者验收决定草案

**状态：DRAFT / NOT APPROVED。** 以下文字供项目所有者审核；不是代签、授权记录，
也不因文档或PR合并自动生效。没有开始#169/#175产品开发。

依据：[正式工程审查](2026-12-04-issue-168-stage-one-final-review.md)，main
`1884c254c8f3bb602a9440da93164e94d4bf51d9`，应用0.1.0。
工程建议为 **Accepted with conditions**；所有者可接受、修改条件或拒绝。

## 可直接确认的决定正文

> 我接受#168第一阶段当前已实现的桌面UI与导航能力，结论为
> **Accepted with conditions**。标准是操作清楚、真实数据正确、导航连贯、
> 不存在关键误导，不以L01–L25全部原型功能实现为前提。
>
> 接受范围包括：实际保存的Schedule/Job/Crew/Rig视图、Employee Week、
> Projects搜索/选择/具体WorkItem入口、员工目录/月历、独立Full Day与Legacy
> AM/PM证据、明确的Unknown/Source Error/Pending/Blocked状态、准确Locate、
> 已支持推荐/检查的只读入口及安全关闭、来源超限/Busy后的已测恢复。
> 我理解报告中局部未验证路径并未被认定全部原生PASS。
>
> 标识符自然排序归#45；合成审核JSON及错误文案易用性、剩余键盘/布局优化归
> #19/#143/#36后续维护。完整Narrator/DPI、Timeout/畸形响应/异步竞争及未测
> 新投影/历史回程保留NOT RUN/NOT VERIFIED，在各自专项完成前不得宣称已资格化。
>
> #169员工Home Crew可选、技能Tag/Preset，#175批量员工导入，批量Apply、
> 正式Published/Publish、PDF/Excel、周期性每日编辑、生产整库恢复和便携ZIP
> 不属于此次验收。Disabled/Deferred必须继续准确说明，不能产生虚假成功。
>
> 此决定仅解除#169 Employee+Skill Foundation PR A等待#168阶段验收的序列
> 前置。它不批准下述未审迁移/兼容机制，也不授权真实客户数据库迁移。
> 先完成独立设计审批，再在隔离合成环境开发、测试并提交Draft PR人工审核。
> #175仍等待PR A人工合并及验收，不提前启动产品开发。
>
> 安装/升级/系统重启、数据保留、完整灾难恢复、客户UAT、真实数据及生产
> Daily/Apply/Restore/Publish、新Release或客户部署均保持独立门禁；本决定
> 不提供这些批准。不访问#130 D10，不自动合并PR或关闭Issue。

所有者明确回复后才可记录：决定人、日期、最终措辞/条件、确认消息或Issue链接。
当前这些字段均未填写，决策登记和#169执行状态仍保持原值。

## #169 PR A仍需独立设计批准

| 项目 | 待审核的具体内容 | 不能由本草案默认批准的事 |
| --- | --- | --- |
| Nullable Home Crew迁移 |Employees、AssignmentStaffingMembers、DayDraftMembers三表NOT NULL；现运行时拟采用事务化兼容重建，技能/资料表additive|移除NOT NULL不是纯ADD COLUMN；不能用假Crew/0占位或直接执行生产DDL |
| 历史及旧数据兼容 |稳定ID、FK、索引/触发器/序列、旧历史JSON不变；所有Python/Rust/React nullable读者；旧二进制拒绝新schema|不静默重写过去人员/版本，不把Home Crew作为出勤或Tag作为司机批准 |
| 备份/恢复版本 |schema21 v1备份继续可Verify；新schema/迁移身份/恢复资格严格版本化；#153精确schema digest兼容矩阵|不静默改旧Manifest、不只替换schema hash放行恢复，不自动清理pending |
| 迁移前安全点及失败协议 |一致性Online Backup，维护/写入协调，copy/index/trigger失败回滚、重试/重开，非空历史及回执合成夹具|不以行数相同代替完整逻辑 preservation，不触碰客户资料或#130 D10 |
| 编号和Tag匹配政策 |可选业务Employee Number与内部ID区别、唯一性/大小写/姓名人工复核、Tag正规化/分隔符及预设修订语义|不把Proposed规范变成生产默认，不覆盖现有员工历史技能 |

如兼容迁移/备份边界超出可审查PR A，应先拆一条前置兼容切片。#175 PR B只从
届时含已人工合并且验收PR A的最新main开始；Create Only、逐行预览、去重、
新Tag确认和原子事务仍按[已有批量设计](../design/2026-12-03-issue-169-bulk-employees.md)
另行实现和验收。本草案不批准完整WorkItem技能人数算法重写。
