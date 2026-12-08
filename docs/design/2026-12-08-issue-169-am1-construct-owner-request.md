# A-M1-Construct — 独立所有者审批申请

**状态：DRAFT / 审批申请，未授权执行。** 由工程代理提交的本文和Issue评论都
不是所有者批准。只有所有者在GitHub新发表的真实明确决定才可释放本次执行门槛。
Build评论7506863376、旧聊天批准、合并和CI绿灯均不能替代这条新决定。

详细[Phase0–5计划、资源预算和证据缺项](2026-12-08-issue-169-am1-construct-plan.md)
是本审批文本的组成部分。Owner可批准、附条件批准或拒绝；以下不是已签署记录。

## 可供所有者发表的新决定文本草案

> 我批准且仅批准 **AM1-CONSTRUCT-b1d2d94-ONCE**：一次全新隔离合成Schema21
> 描述符构造及无条件回滚验真，不是产品迁移或完整S3-A资格。
>
> 1. 精确执行源码必须为干净的
> `b1d2d94feaaa8a79058dbea3e9ee39f6fa56b05a`，不得替换为文档HEAD
> `1623a051e426c9d78b89ecf271e83e6103ac7071`或main/合并提交。保留既有
> Git HEAD=嵌入构建标记校验，不改源码、脚本、断言、超时、清单、Runtime或依赖。
> 本批准仅在这条真实GitHub所有者评论创建时起24小时内有效；若我指定更短截止时间
> 或撤销，以更严格者为准。开始前必须独立核验我真实的评论、权限、精确范围和时间。
>
> 2. 只使用#211原有现存Windows x64包：EXE
> `c3aa5e5109c2a38591f28f5269d8a523ea5799c2096f921e9f3c2794b160daef`；
> DLL `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea`；
> PYD `1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2`；
> 86文件Sidecar清单
> `4f25d32c1efc556d0e9683b2f2a7aef9019505d9e453122656de86d30f9d6f01`；
> 完整88文件目录
> `5d79f57a9569e53b8559dbdccf1dad58a8383ef1484478cfc034cc2143e7f1f5`。
> 不重建、不重标记、不覆盖旧包。允许批准后将已验证现存中间包与实验包逐字节复制到
> 固定b1d2d94执行worktree的原Launcher所需空artifact位置，再独立回读验证；不能复制
> 任何旧数据库/Profile。此前原执行目录无artifacts的静态状态不能伪称已完成部署。
>
> 3. 在任何Guard/Request/Popen之前，重新完成严格UTF-8只读预检：88文件大小/hash、
> 114嵌入模块、221历史证据、Python3.13.7映像/权限/环境、路径/祖先和无重复尝试。
> 新真实批准必须未过期、未撤销；未满足安全监督条件则BLOCKED、零运行。
>
> 4. 仅由固定launcher生成一次新的Lab UUID、原始Request UUID、constructor UUID和
> `single-rehearsal.json` Guard；其固定字段绑定源码和原始身份。Guard所在完整新证据
> 目录必须不存在。旧失败Lab、旧Guard、Request、数据库和221证据永久保留。
> Guard写入在Launcher内部验包之前，所以外层预核验必须先完成。任何Guard/Popen
> 尝试都消耗本授权；即使初始化失败、Worker未成功启动，也不得换Guard自动重试。
>
> 5. 最多一个Worker Popen请求和一次固定ConstructDescriptor。实际启动后必须在同一
> Worker核验真实EXE、加载DLL/PYD、SQLite SQL/绑定/C API的3.54.1及Source ID：
> `2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76`。
> 同时核验原生父子进程/PID/创建时间/持有Handle、Volume/File ID、路径/祖先、
> Reparse/Link、线程/Session/Request、Lease/排他和期限。失败即停止，不增加独立探针。
>
> 6. 只初始化一个全新构造器自有Schema21/Profile并执行既定合成seed，基线前初始化
> 与维护分开记账。FK OFF必须在BEGIN IMMEDIATE之前设置并回读，外部Lease/pins
> 持续，不能借用S2 FK-ON事务或释放重取锁。先建立完整数据/历史/RowID/序列摘要，
> 取得独立Online Backup、同步和Verify；备份通过不是单独的DDL许可。
>
> 7. 仅执行计划中固定23条三表重建语句，以及已审核的固定Employees序列恢复和
> 单项私有Migration History标记，均位于最终回滚事务内。仅改变Employees、
> AssignmentStaffingMembers、DayDraftMembers的HomeCrewId可空。保留原ID、正整数
> HomeCrew、隐藏RowID、PK/FK/UNIQUE/CHECK、索引、四项不可变触发器、两项
> Weekend Consent外部触发器、历史JSON和序列高水位。不创建虚假Crew或技能表。
>
> 8. 如产生候选，只记录UNFROZEN Symbolic N及精确SQL/plan/schema/object/runtime/
> 描述符hash。必须按合同ROLLBACK，禁止COMMIT、冻结或注册N。独立验证原21、
> 全逻辑/历史/RowID/序列摘要、integrity_check=ok、FK violations=0。
>
> 9. 遵守原5秒输入、30秒持锁、40秒launcher监督及仅原超时分支的8秒收集预算，
> 不延长。只允许控制通过原Popen句柄明确拥有的本次Worker；不得按名称/PID猜测杀进程。
> 保留stdout/stderr、真实退出、WAL/SHM和原始Request及全部失败/不确定证据。
> 不清理、不重放、不Restore、不因为物理回滚推断可以再次提交。
>
> 10. PASS必须有真实数据回滚和可靠的原生所有权/退出/资源清理证据。已观察到违反
> 合同为FAIL；无法证明Runtime、数据、因果或资源清理为INCONCLUSIVE。身份不符、
> 未知参与者、超时、备份/回滚不完整等均立即停止。既有launcher不会保存每项Join/
> CloseHandle/WAL终态；缺失项不得由Mock或exit=0补填。若现有执行环境无法安全监督
> Popen之后、communicate之前的异常，执行前BLOCKED，另行审查最小测试驱动补充，
> 不得临时修改冻结源码、编写未审查的运行绕过或浪费一次原生尝试。
>
> 11. 成功或失败后都停止，由我人工审核UNFROZEN候选及实际证据。此次不批准人工
> 冻结、完整S3-A/S3-B、任何现有用户迁移、Employee存储/Save、#175、自动排班、
> Full Pipe重试、客户数据、生产Apply/Publish/Restore、Release或自动合并。
> `migration_allowed=false`、`preparation_allowed=false`、`Verified Quiescent=false`
> 保持。A04 FAIL、B19/B22 BLOCKED及所有历史失败不改写。

## 本轮真实状态和审批条件

- main30bb8d01；211已合并；CI355 push/main，三个Job SUCCESS。
- 静态再核验88/88、114/114、221/221匹配；实际Runtime/Worker/SQLite/DDL/备份/
  ConstructDescriptor仍NOT RUN，本轮计数0。没有新Lab/Profile/Request/Guard。
- 旧GBK预检失败和后续严格UTF-8预检PASS分别保留；不把后者算作原生执行成功。
- 此申请发布在169不构成批准；新的Owner评论ID须由实际未来评论产生，当前不填入
  伪造编号、不创建本地有效授权文件。未批准、过期或条件未满足就保持BLOCKED。
- 既有包的原生行为及资源观测能力仍未验证；计划保留这些条件，不为显示PASS降低标准。

工程建议：**Ready with conditions**，可审阅一次性授权申请；执行前须取得新的真实
GitHub所有者决定并满足Phase0/安全监督条件。批准本文不等于已通过实验或迁移资格。
