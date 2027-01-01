**目的**：用虚构图书标签验证两种 Stream 收集方式的结果顺序和追加行为。

**适用于**：需要选择列表收集方式的 Java 开发者。完整示例使用 `Stream.toList()`，可在 JDK 16 或更高版本上运行。

# Stream 列表的可修改契约

两条流都使用同一组有序标签并过滤空串，收集结果应为 `[poetry, history]`。向 `Stream.toList()` 的结果追加标签时，程序预期收到 `UnsupportedOperationException`。使用 `Collectors.toCollection(ArrayList::new)` 收集的结果可追加 `atlas`，追加后应为 `[poetry, history, atlas]`。

在本目录执行 `java StreamListMutability.java`。全部检查通过时，程序打印 `PASS stream list order and append behavior`。

下面的可修改列表写法摘自案例，使用 Java 8 起可用的 API。

```java
List<String> editable = tags.stream()
        .filter(tag -> !tag.isEmpty())
        .collect(Collectors.toCollection(ArrayList::new));
editable.add("atlas");
```

返回[实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
