**目的**：验证按日志级别延迟计算消息时的摘要调用次数和实际记录数。

**适用于**：编写或审查 Java 诊断日志的开发者。运行需要 JDK 11+。

# 按日志级别延迟计算消息

在本目录运行 `java LazyLogging.java`。示例使用匿名 `Logger` 和内存 `Handler`。计数器用于观察虚构摘要 `tiles=7` 的计算次数。下表列出按顺序执行各步骤时新增的次数。

| Logger 级别 | 调用 | 新增摘要计算 | 新增记录 |
| --- | --- | ---: | --- |
| `INFO` | `logger.log(Level.FINE, "{0}", summarize())` | 1 | 0 |
| `INFO` | `logger.fine(this::summarize)` | 0 | 0 |
| `FINE` | `logger.fine(this::summarize)` | 1 | 1 条 `tiles=7` |

案例验证 Logger 的级别判断和消息交付给内存接收器的结果。若项目另有 Filter 或 Handler 过滤条件，应按实际日志配置验证。

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
