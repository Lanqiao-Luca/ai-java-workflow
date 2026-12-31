**目的**：说明怎样登记可公开的项目资料，让采集者按环境找到来源并核对有效期。

**适用于**：维护虚构本地文件案例的开发者和助手。这里只存放可移植的资料描述，实际读取范围由调用方另行确认。

# 项目资料登记（Datas）

[书架登记表](shelf.json)保存两个环境下同名的 `catalog`。每行的 `project`、`environment`、`resource` 标识目标，`start`、`end` 给出有效期，`spec` 描述预期来源、查询、预算和文件。文件名相对于调用方批准的根目录。登记表没有根目录，也不能指定要执行的命令。

| 环境 | 有效区间（UTC 纪元秒） | 登记的来源 | 文件范围 |
| --- | --- | --- | --- |
| preview | [100, 300) | public-preview-fixture | source.txt |
| lab | [100, 200) | public-local-fixture | source.txt 和 tail.txt |

[示例程序](../workflows/examples/local-evidence/run.py)用 `--bound` 读取这张表，将它与独立的[示例许可清单](../workflows/examples/local-evidence/scope.json)交给[本地采集器](../tools/local_evidence.py)。只改 lab 记录中的文件摘要，本次许可就无法匹配。若只改文件内容且仍在字节预算内，登记与许可仍能匹配，采集器核对摘要时会返回 `STALE`，示例程序会因未取得预期命中而报错。

[条款选择实验](../docs/rule-selection.md)把 `shelf-service` 的目录核对限定到以上 `shelf/lab/catalog`，复用同一采集器与许可清单。其他书架项目即使属于同一公司或同一领域也不能借用该资料。

维护新样例时，先确认哪些资料允许公开。登记相对路径和预期摘要，保留来源变化的有效期。实际机器的目录、授权记录和采集结果留在获准的运行环境。

[采集前检](../standards/evidence-collection.md) · [换机演练](../docs/project-evidence.md) · [项目入口](../README.md)
