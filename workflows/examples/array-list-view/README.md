**目的**：验证把 Java 数组交给列表调用方时，元素替换、增删和基本类型装箱是否符合接口约定。

**适用于**：实现或审查 Java 数组转列表的开发者。运行需要 JDK 11+，示例使用内存中的虚构色签和序号。

# 数组转换为列表

在本目录运行 `java ArrayListView.java`。程序核对以下三种场景。

| 场景 | 预期结果 |
| --- | --- |
| 对象数组创建固定大小视图 | 替换元素会双向可见，增加或移除现有项会抛出 `UnsupportedOperationException` |
| 将视图复制到 `ArrayList` | 可以增删和替换元素，副本与数组分别保留各自的元素位置 |
| 将 `int[]` 转为列表 | 直接调用 `Arrays.asList` 得到含原数组的一项。逐项装箱后得到按原顺序排列的整数，可在显式收集成 `ArrayList` 后追加 |

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
