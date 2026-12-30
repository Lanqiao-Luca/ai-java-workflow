**目的**：验证同一个并发映射表中的同键初始化、空结果与异常处理。

**适用于**：使用 `ConcurrentHashMap` 初始化进程内共享值的 Java 开发者。直接运行源码需要 JDK 11 或更高版本。

# 用 ConcurrentHashMap 原子初始化同一个键

在本目录运行 `java ConcurrentMapInit.java`。示例用虚构的内存标签和整数值演示三个场景。代码使用 Java 8 提供的 API。

| 检查项 | 预期结果 |
| --- | --- |
| 两个调用准备完毕后同时放行，读取缺席的 `beacon` | 两个调用都得到 `7`，初始化计数为 `1`，映射表保留 `7` |
| `trail` 的第一次计算返回 `null` | 调用返回 `null`，该键仍缺席，后续调用可将值初始化为 `3` |
| `ridge` 的第一次计算抛出异常 | 调用方收到同一个异常对象，该键仍缺席，后续调用可将值初始化为 `5` |

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
