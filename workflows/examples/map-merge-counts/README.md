**目的**：验证 Java 按键累计计数时 `Map.merge` 的写入和删除行为。

**适用于**：使用允许显式空值的可修改映射汇总数据的 Java 开发者。案例用虚构的积木数量和 JDK 标准库。

# 用 Map.merge 累计同键的计数

这个案例按颜色汇总积木数量。第一次登记和补记使用 `Integer::sum`。撤销整批数量时，案例约定总数归零便移除该颜色的条目。在需要保留零值的项目中，合并函数应返回数值 `0`。

| 操作 | 预期可观察结果 |
| --- | --- |
| 琥珀色原先缺席，登记 2 个 | 存入 `2` |
| 琥珀色再登记 3 个 | 累计为 `5` |
| 紫色已映射到 `null`，登记 4 个 | 存入 `4`，不会调用求和函数 |
| 撤销琥珀色的 5 个，合并函数因总数归零而返回 `null` | 琥珀色条目被移除，紫色仍为 `4` |

在本目录用 JDK 11+ 运行 `java MapMergeCounts.java`。JDK 8 可先编译再运行。

```sh
classes=$(mktemp -d)
javac -d "$classes" MapMergeCounts.java && java -cp "$classes" MapMergeCounts
```

全部断言通过时输出 `PASS`，发现差异时抛出异常。

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
