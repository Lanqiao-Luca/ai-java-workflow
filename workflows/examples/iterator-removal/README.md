**目的**：验证 Java 在遍历可修改列表时正确移除当前元素，并核对迭代器的删除约束。

**适用于**：实现或审查 Java 列表原地过滤的开发者。运行需要 JDK 11+，示例只使用内存中的虚构标签。

# 遍历列表时删除当前元素

在本目录运行 `java IteratorRemoval.java`。程序先遍历可修改列表并删除以 `draft-` 开头的标签，再验证两种边界。

| 场景 | 预期结果 |
| --- | --- |
| 两个待删除的标签相邻 | 两个标签都被移除，其余标签保持原顺序 |
| 在 `next()` 之前删除，或对同一次 `next()` 删除两次 | `ArrayList` 的迭代器抛出 `IllegalStateException` |
| 对 `List.of` 返回的列表调用迭代器的删除操作 | 抛出 `UnsupportedOperationException` |

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
