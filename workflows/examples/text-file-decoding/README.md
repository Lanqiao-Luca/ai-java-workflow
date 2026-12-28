**目的**：验证读取整个小文本文件时的字符集选择、换行保留与坏字节处理。

**适用于**：编写或审查 Java 小文本文件导入逻辑的开发者。运行需要 JDK 11+。

# 小文本文件的字符集与解码错误

在本目录运行 `java TextFileDecoding.java`。示例创建临时文件，写入虚构的 UTF-8 文本和一组无效的 UTF-8 字节，结束时清理自己创建的文件。

| 输入 | 读取方式 | 预期 |
| --- | --- | --- |
| 含非 ASCII 字符和 CRLF 的 UTF-8 文本 | 分别用 `Files.readString(path)` 和 `Files.readString(path, StandardCharsets.UTF_8)` | 内容与原文完全相同，保留 CRLF |
| 无效的 UTF-8 字节 | `Files.readString(path, StandardCharsets.UTF_8)` | 抛出 `IOException` |
| 同一组无效字节 | `new String(Files.readAllBytes(path), StandardCharsets.UTF_8)` | 得到包含替换字符 U+FFFD 的文本 |

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
