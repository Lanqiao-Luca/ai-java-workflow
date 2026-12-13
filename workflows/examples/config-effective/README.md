**目的**：用虚构图片预览应用演练如何区分已发布、已接收、已采用与实例实际有效的配置值。

**适用于**：验证者核对同一字段的发布与实例侧证据。示例由 Python 标准库执行，只输出虚构数据。

# 配置发布与实例有效值

按[风险驱动验证方法](../../../standards/verification.md)从项目根运行以下命令。

```sh
python3 -B workflows/examples/config-effective/run.py
```

发布源提供图片预览上限 `limit` 的新版本 `rev-2`，值为 15。上一个版本 `rev-1` 的值为 30。三个实例都收到 `rev-2`，但实例观察各不相同。

| 实例 | 接收版本 | 初次观察采用版本 | 初次观察有效值及来源 | alpha 重新加载后的观察 |
| --- | --- | --- | --- | --- |
| alpha | `rev-2` | `rev-1` | 30，已采用的旧发布配置 | 采用 `rev-2`，有效值变为 15 |
| beta | `rev-2` | `rev-2` | 45，模型中的启动值覆盖 | 仍采用 `rev-2`，有效值仍为 45 |
| gamma | `rev-2` | 未知 | 未知，缺少运行时证据 | 采用版本与有效值仍未知 |

标准输出 JSON 的 `published` 是本次发布值与版本。`before` 和 `after` 分别按实例记录 `received_revision`、`applied_revision` 以及 `effective` 对象中的 `source` 和 `value`。gamma 的 `applied_revision` 与 `effective` 用 `null` 表示未知。

验收时先确定字段、发布版本和目标实例，将该实例的接收、采用与运行时观察关联起来。若只拿到发布或接收证据，有效值仍待确认。实际运行按授权取证，公开记录使用虚构值。

本例执行的是固定的 Python 模型。beta 的取值源由模型设定，Spring 的配置来源顺序和真实运行参数需要在目标环境验证。

返回：[执行文件目录](../README.md)。
