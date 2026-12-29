**目的**：验证 Java `Optional` 的映射方式、缺席约定和错误返回。

**适用于**：在 Java 中实现或审查可缺席结果转换的开发者。直接运行源码需要 JDK 11 或更高版本。

# Optional 的映射与缺席约定

在本目录运行 `java OptionalMapping.java`。示例使用虚构的颜色代码，`AM` 对应 `Amber`，`XX` 查无结果。代码使用 Java 8 提供的 API。

| 检查项 | 预期结果 |
| --- | --- |
| 用 `map` 调用返回普通值的查找函数 | `AM` 得到 `Optional.of("Amber")`，`XX` 的 `null` 结果转换成 `Optional.empty()` |
| 用 `flatMap` 调用返回 `Optional` 的查找函数 | `AM` 得到单层 `Optional.of("Amber")`，`XX` 保留查找函数返回的 `Optional.empty()` |
| 对空的 `Optional` 调用两种映射 | 均返回 `Optional.empty()`，跳过查找函数 |
| `flatMap` 的转换函数返回 `null` | 抛出 `NullPointerException` |

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
