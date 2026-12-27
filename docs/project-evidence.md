**目的**：说明项目资料、读取许可与读取结果怎样在一次任务中保持对应，并给出跨机器可复现的示例。

**适用于**：在本地公开文件上练习证据采集的 Java 项目维护者和助手。需要 POSIX 与 Python 3.9 以上环境。

# 同一份任务，换台电脑怎样读到正确的资料

假设书架应用有 lab 和 preview 两个环境，都有名为 catalog 的清单。只问 lab 里是否出现 ALPHA，不能因为 preview 有同名资源就拿它作答。先用项目、环境、资源三项定位一条有效记录。再核对本次独立批准的文件范围。最后才从批准的根目录读取文件。

```mermaid
flowchart TD
    Q["目标与来源范围"] --> A["证据采集者选择取证技能"]
    A --> B{"项目、环境、资源在核对时点只匹配一条记录？"}
    B -->|否| X["停止本次读取并说明缺项"]
    B -->|是| C{"与本次批准的范围一致？"}
    C -->|否| X
    C -->|是| D["按逐文件摘要与预算读取"]
    D --> E{"覆盖满足问题要求？"}
    E -->|否| P["交还已覆盖部分与原断点"]
    E -->|是| F["据本次文件快照回答"]
```

## 三分钟复现

在仓库根运行以下命令。示例使用仓内虚构文件，不需要服务地址、登录、模型或 Java 构建。

```sh
python3 -B workflows/examples/local-evidence/run.py --bound
python3 -B -m unittest discover -s tests -p 'test_local_evidence.py' -v
```

第一条只打印绑定、状态、文件数和命中行标识。预期选中 shelf 项目的 lab 环境，状态为 `COMPLETE_MATCH`，读取两份文件，命中 `source.txt:2`。第二条还检查缺失、重叠、时间边界、错误环境、未经批准的清单和读取中止。

## 迁移到自己的公开样例

| 输入 | 放在哪里 | 换机要做的事 |
| --- | --- | --- |
| 选择条件 | 一次请求的 project、environment、resource | 对照任务目标，三个值都要精确匹配 |
| 资料登记 | records 中的有效期和原有八字段 spec | 保留可公开的相对路径与预期字节摘要，拒绝模糊匹配 |
| 读取许可 | 调用方单独传入 approved，含三个条件、允许的 spec 和规范化目录 root | 在新机器重新确认可读范围和路径，不能从登记表推导许可 |
| 读取结果 | coverage、binding、原件身份和行观察 | 引用实际文件与时点，保留未覆盖范围，勿把其他机器的结论当现况 |

`collect_bound(records, request, approved=approved, at=at)` 接收一次调用内固定的输入快照。每次最多传入 100 条登记，三个选择字段区分大小写。它按调用方给出的非负整数 UTC 纪元秒 `at` 判断 `start <= at < end`，再复用现有 `collect`。同一条件下多个有效版本即使内容相同也拒绝。选择、身份或范围校验失败抛出 `LocalEvidenceError`，不会打开证据文件。文件内容漂移等读后状态仍由原采集器返回。

[登记表](../datas/shelf.json)与[示例许可清单](../workflows/examples/local-evidence/scope.json)分开维护。程序核对整个 `spec`，包括文件顺序、摘要、查询与预算。根目录只从 `approved` 取得，传入本机规范绝对路径的 `pathlib.Path` 对象。实际使用时由责任人独立核准读取范围，程序无法认证批准人、机器时钟或真实运行环境。若调用方已确定唯一的公开清单，可继续用原入口。

## 命中后能回答什么

问“lab 的清单里有没有 ALPHA”，可以引用本次快照的 [source.txt](../workflows/examples/local-evidence/fixtures/source.txt) 第 2 行。若追问“ALPHA 是否生成了 BETA，哪个先出现”，[诊断者](../agents/diagnostician.md)还要考虑两条记录各自独立的可能。即使再看 [tail.txt](../workflows/examples/local-evidence/fixtures/tail.txt) 中的 BETA，两份文件也没有连接两端的标识或可比较的事件时间。关联与先后都未知。按[诊断方法](../standards/diagnosis.md)，下一步需要同一范围内的关联记录和事件顺序依据，不能用核对时点 150 代替事件时间。

## 控制上下文

先看绑定、覆盖和命中位置。仅在新证据会改变结论时读取对应原行。有版本变化时复核相应来源。无需把整份注册表、所有实例记录或所有源码都放进对话。示例未实现跨会话缓存，也没有对任何模型承诺固定节省比例。

[职责路由](../brain/routing.md) · [采集方法](../standards/evidence-collection.md) · [本地文件边界](../standards/local-evidence.md) · [完整样例](../workflows/examples/local-evidence/README.md) · [返回首页](../README.md)
