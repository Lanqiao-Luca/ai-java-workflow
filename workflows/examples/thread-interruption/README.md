**目的**：验证 Java 等待接口如何传播中断，以及异常转换后调用方能否读到中断标志和原始异常。

**适用于**：实现或审查 Java 可中断等待接口的开发者。运行需要 JDK 11+。

# 阻塞等待的中断传播

在本目录运行 `java ThreadInterruption.java`。案例在当前线程上设置中断标志，直接核对 `CountDownLatch.await()` 的行为和调用边界的结果，范围限定于以下三个场景。

| 场景 | 预期结果 |
| --- | --- |
| 计数为零且线程未中断 | 等待正常完成 |
| 调用等待之前设置中断标志，接口允许直接传播受检异常 | 调用方收到 `InterruptedException`，`await()` 已清除当前线程的中断标志 |
| 调用等待之前设置中断标志，接口将中断转换为失败 | 调用方收到 `IllegalStateException`，其中保留 `InterruptedException` 作为原因，当前线程的中断标志已恢复 |

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
