**目的**：用虚构界面标签验证查询缺键、显式空值和已有值时的默认值策略。

**适用于**：需要在 Java 中区分缺键和显式空值的开发者。示例使用 JDK 8 提供的 API，直接运行源码需要 JDK 11 或更高版本。

# Map 查询区分缺键、空值和默认值

虚构的标签表用 `HashMap` 表示，`header` 已设为 `Trail guide`，`footer` 显式设为 `null` 以隐藏标签，`sidebar` 尚未配置。默认标签为 `Untitled`。程序核对保留隐藏状态和用默认标签填补所有空值的两种查询策略。

| 查询键 | `get` | `containsKey` | 只在缺键时回退 | 缺键或空值时回退 |
| --- | --- | --- | --- | --- |
| `sidebar` | `null` | `false` | `Untitled` | `Untitled` |
| `footer` | `null` | `true` | `null` | `Untitled` |
| `header` | `Trail guide` | `true` | `Trail guide` | `Trail guide` |

使用 JDK 11 或更高版本时，在本目录执行 `java MapLookupDefault.java`。使用 JDK 8 时，执行以下命令，把编译产物放在临时目录。

```sh
classes=$(mktemp -d)
javac -d "$classes" MapLookupDefault.java && java -cp "$classes" MapLookupDefault
```

全部检查通过时，程序打印 `PASS: missing key, explicit null, and assigned label`。

返回 [Java/Spring 实现检查](../../../standards/java-spring.md) · [Workflow 案例](../README.md)。
