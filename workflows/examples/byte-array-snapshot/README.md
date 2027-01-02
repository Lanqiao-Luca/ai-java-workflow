**目的**：验证 Java 字节数组在构造和读取两个边界上的防御性复制。

**适用于**：实现或审查持有 `byte[]` 快照的 Java 开发者。案例使用虚构的灰度像素和 JDK 标准库。

# 字节数组快照

构造器保存灰度像素字节的副本。读取方法每次返回一个新数组。两个边界都使用 `Arrays.copyOf(bytes, bytes.length)`。示例接受空数组，拒绝 `null`。

在案例目录用 JDK 11+ 运行 `java ByteArraySnapshot.java`。使用 JDK 8 时，先编译再运行。

```sh
classes=$(mktemp -d)
javac -d "$classes" ByteArraySnapshot.java && java -cp "$classes" ByteArraySnapshot
```

| 操作 | 预期可观察结果 |
| --- | --- |
| 传入三个像素并读取 | 得到三个字节，顺序为 `18`、`54`、`91` |
| 改动原数组的第一个字节 | 再次读取仍得到原来的三个字节 |
| 改动一次读取结果的第二个字节 | 再次读取仍得到原来的三个字节 |
| 传入空数组或 `null` | 空数组得到长度为零的结果，`null` 抛出 `NullPointerException` |

程序通过全部检查时输出 `PASS`，发现差异时抛出异常。

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
