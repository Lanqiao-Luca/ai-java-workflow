**目的**：用可控的本地阶段验证组合结果的完成时点和异常传播。

**适用于**：需要串联有数据依赖的 Java 异步操作或检查 Future 嵌套行为的开发者。示例使用 Java 8 API，直接运行源码需要 JDK 11 或更高版本。

# 用 thenCompose 串联依赖的异步结果

虚构书目先取得书籍编号，再用该编号查书名。程序在同一进程手动完成两个 `CompletableFuture`，逐步核对结果。

| 状态 | 案例中的观察 |
| --- | --- |
| 编号仍未返回 | 三种派生结果都在等待 |
| 编号已返回，书名仍未返回 | 普通 `thenApply` 已得到显示编号。把查书名的函数交给 `thenApply` 时，外层已返回书名 Future。用 `thenCompose` 组合的结果仍在等待书名 |
| 书名已返回 | 组合结果直接给出 `Paper Skies` |
| 查编号失败 | 跳过查书名。组合结果保留异常原因 |
| 查书名失败 | 组合结果保留异常原因 |

使用 JDK 11 或更高版本时，在本目录执行 `java CompletionStageComposition.java`。使用 JDK 8 时，把编译产物放在临时目录。

```sh
classes=$(mktemp -d)
javac -d "$classes" CompletionStageComposition.java && java -cp "$classes" CompletionStageComposition
```

全部检查通过时，程序打印 `PASS: dependent result, completion order, and failures`。

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
