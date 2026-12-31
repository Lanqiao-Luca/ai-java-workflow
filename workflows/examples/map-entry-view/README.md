**目的**：用虚构活动时长验证 Java Map 条目遍历、单项改值和只读条目的更新行为。

**适用于**：需要同时读取映射的键和值，或通过受支持的条目更新已有值的 Java 开发者。示例使用 JDK 8 API，直接运行源码需要 JDK 11 或更高版本。

# 用 Map.entrySet 遍历并更新已有值

虚构活动表用 `LinkedHashMap` 按插入顺序保存两项。程序遍历条目，读取活动名称和时长，并将 `Sketching` 的时长改为 15 分钟。随后从原映射核对写回结果，并在用 `Collections.unmodifiableMap` 包装的条目上验证更新被拒绝。

| 活动 | 遍历时读到的分钟数 | 遍历后原映射中的分钟数 |
| --- | --- | --- |
| `Sketching` | 10 | 15 |
| `Folding` | 20 | 20 |

使用 JDK 11 或更高版本时，在本目录执行 `java MapEntryView.java`。使用 JDK 8 时，执行以下命令，把编译产物放在临时目录。

```sh
classes=$(mktemp -d)
javac -d "$classes" MapEntryView.java && java -cp "$classes" MapEntryView
```

全部检查通过时，程序打印 `PASS: entry traversal, write-through update, and read-only rejection`。

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
