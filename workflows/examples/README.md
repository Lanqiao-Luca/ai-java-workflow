**目的**：导航本层已填执行文件、案例及各自真实验证边界。

**适用于**：Brain 选择 Workflow 入口后定位执行资料的助手与使用者；案例与历史回执不代当前任务验收。

# Workflow 执行文件与案例

- [SQL访问模式](sql-query-patterns/README.md)通过四条内存实验核批量聚合、父项分页、日期边界和唯一约束状态。
- [SQLite 查询计划对照](sql-execution-plan/README.md)实际比较日期函数与半开区间。核对有无索引时的返回 ID 和执行计划。

本目录收录已填执行文件；[模板](../templates/README.md)保持空白。每个实例说明是实际执行、历史证据还是文档推演，不把填表当完成。

- [统一命令请求](cli/README.md)：五个固定案例的显式请求，安全检查点与跨进程接续。
- [结构对照基准](capability-benchmark/README.md)：真实8任务、逐项判定和可复算指标，不作模型/工程收益声明。
- [本地文件取证](local-evidence/README.md)：实际四路径、明确集合覆盖，不查外部来源。
- [配置发布与实例有效值](config-effective/README.md)用本地模型演练已接收、已采用和实际有效值的区别。
- [版本化状态流转](versioned-state-transition/README.md)用 SQLite 验证同名状态重入时的版本校验与终态保护。
- [幂等重试与事务回滚](idempotent-retry/README.md)用本地 SQLite 对照提交后响应丢失与事务回滚，核对同一请求键用于不同内容时的拒绝结果。
- [数组转换为列表](array-list-view/README.md)用 Java 验证固定大小视图、可增删副本和基本类型数组的逐项装箱。
- [列表区间视图与副本](sublist-range/README.md)用 Java 验证区间的双向替换、原列表上的区间删除和副本的独立修改。
- [集合快照与防御性复制](collection-snapshot/README.md)用 Java 验证视图、浅层复制和元素快照的差异。
- [字节数组快照](byte-array-snapshot/README.md)用 Java 验证原输入和读取结果的改动均与对象内的字节隔离。
- [Stream 列表的可修改契约](stream-list-mutability/README.md)用同一组虚构标签核对收集顺序和追加行为。
- [Java 空白字符串的判断](blank-string/README.md)验证必填字段对空引用、空串、全角空格和不换行空格的处理。
- [筛选条件取反](predicate-negation/README.md)用 Java 核对两种取反写法、空值过滤和结果顺序。
- [小文本文件的字符集与解码错误](text-file-decoding/README.md)用 Java 验证 UTF-8 文本的原始换行，以及无效字节的拒绝和替换。
- [Optional 的映射与缺席约定](optional-mapping/README.md)用 Java 核对 `map` 与 `flatMap` 的正常值、缺席及错误返回。
- [异常传播与日志责任](exception-boundary/README.md)用 Java 验证缺席与失败的区别、原始异常链和单次诊断事件。
- [按日志级别延迟计算消息](lazy-logging/README.md)用 Java 验证传参、禁用级别下的 `Supplier` 和开启级别后的记录。
- [Map 查询区分缺键、空值和默认值](map-lookup-default/README.md)用 Java 核对缺键、显式空值和已有值在两种默认值策略下的结果。
- [用 Map.merge 累计计数](map-merge-counts/README.md)用 Java 核对首次登记、累加、空值初始化和删除。
- [用 Map.entrySet 遍历并更新已有值](map-entry-view/README.md)用 Java 核对键值读取、写回原映射和只读条目的更新行为。
- [用 ConcurrentHashMap 原子初始化同一个键](concurrent-map-init/README.md)用 Java 核对同键并发复用、空结果和失败后的重新初始化。
- [用 thenCompose 串联依赖的异步结果](completion-stage-composition/README.md)用虚构书目核对组合阶段的完成时点和异常传播。
- [批量并发的总超时与逐项结果](batch-deadline/README.md)用 Java 同时观察按条目返回的成功、失败和取消。
- [阻塞等待的中断传播](thread-interruption/README.md)用 Java 验证直接传播中断，以及转换异常时保留中断标志和原始原因。
- [固定时钟的到期边界](clock-boundary/README.md)用 Java 验证到期前、恰好到期、到期后和不同时区的日期。
- [哈希集合的相等性与稳定键](hash-collection-keys/README.md)用 Java 验证等价键查找、去重和哈希碰撞。
- [资源关闭顺序与异常保留](resource-closing/README.md)用 Java 验证逆序关闭、部分初始化失败和被抑制的关闭异常。
- [遍历列表时删除当前元素](iterator-removal/README.md)用 Java 验证相邻项删除、迭代器调用顺序和不可修改列表的行为。
- [重要结论反证案例](conclusion-challenge/README.md)：真实运行本地虚构缓存反例，矩阵与敏感性为作者分析，没有独立专业审验。
- [页观察覆盖控制案例](evidence-coverage/README.md)：八类真实离线判定，明确零命中、局部与未知，不做来源请求。
- [设计到模块贯通案例](design-to-modules/README.md)：设计发现/修订为文档推演，模块正例与四类拒绝为实际离线程序执行。
- [书签任务执行文件](bookmark-tags.md)：完整填写的虚构单轮计划，状态 NOT_RUN，供[任务协调者](../../agents/task-coordinator.md)按 [研发 Workflow](../java-spring-development.md)采用。
- [已有真实 Spring 执行案例](../../examples/workflow-bookmark-tags/README.md)：代码、测试、阶段 trace 与回执仍在原处，避免复制一份证据。

可由责任 Agent 按原案例前提运行 `python3 -B examples/workflow-bookmark-tags/run.py`；新填计划不会被该运行器自动消费。

返回：[Workflows](../README.md)。

本导航由旧版保全记录转为当前维护入口；[更新前原字节](../../docs/public-baseline/48a01a70932639a0500b64d9d23bd6d8f5d0f5bb62af3560de90ee4bc0e35bb3.txt)另存，原案例正文与运行回执未改。
