**目的**：验证 Java 字符串筛选中的条件取反、空值处理和结果顺序。

**适用于**：在 Java 中实现或审查字符串筛选的开发者。运行该案例需要 JDK 11+。

# 筛选条件取反

在本目录运行 `java PredicateNegation.java`。示例使用虚构颜色标签，依次过滤空引用和空字符串。程序检查三项行为。

| 检查项 | 预期结果 |
| --- | --- |
| 直接调用取反后的条件 | 空字符串得到 `false`，标签 `"indigo"` 得到 `true` |
| 筛选依次为 `null`、`"indigo"`、`""`、`" "`、`null`、`"amber"` 的列表 | 依次保留 `"indigo"`、`" "`、`"amber"` |
| 对照 `Predicate.not(String::isEmpty)` 与 `isEmpty.negate()` | 合用相同的空引用过滤时，结果及顺序一致 |

`isEmpty` 在示例中定义为 `Predicate<String> isEmpty = String::isEmpty`。该写法及 `negate()` 可用于目标为 Java 8 的筛选代码。

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
