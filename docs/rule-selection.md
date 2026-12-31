**目的**：用虚构书架差异演示怎样选择审查条款、固定来源与版本，并核对候选行和资料证据。

**适用于**：在可信仓库副本中使用 POSIX 和 Python 3.9+ 的开发者与审查者。实验仅处理公开样本，离线运行，无需 Java、模型或服务。

# 哪些条款适用于这次书架改动

[候选差异](../projects/shelf-service/candidate.diff)将返回图书标识改为查询书名。审查者需要找到改动、组件、返回类型和参数传递位置，还要核对约定的目录样本。下面的命令可以分别从仓库根复制运行。

## 一次选择，两种核对结果

```sh
python3 tools/rule-selection/select.py --project shelf-service --task code-review --stack java-17,spring-boot,mybatis
```

`SELECTED` 退出 0。查看 `binding` 是否对应任务，再看 `selected`。三条通用项检查改动、组件与查询参数，公司和领域各增加一条，项目增加两条。此时 `verification` 为 `NOT_RUN`，七条都在 `missing` 中。

```sh
python3 tools/rule-selection/select.py --project shelf-service --task code-review --verify
```

`MISSING_EVIDENCE` 退出 3。[行引用](../projects/shelf-service/code-review.json)中六条与候选相符，其中两条从不同角度检查同一行。未请求目录观察，缺 `catalog-marker`。例如第 8 行出现 `mapper.title(bookKey)`，仍需审查者确认返回书名的需求、查无结果时的行为及测试覆盖。

```sh
python3 tools/rule-selection/select.py --project shelf-service --task code-review --verify --with-catalog
```

`EVIDENCE_MATCHED` 退出 0，`missing` 为空。第七项通过[原采集器](../tools/local_evidence.py)核对两份公开样本，在 `source.txt:2` 观察到 ALPHA。这个标记只说明样本中出现了该文本。差异片段不参与构建，未验证 Java 编译、Spring 装配、SQL 结果或需求正确性。

```sh
python3 tools/rule-selection/select.py --project shelf-service --task code-review --environment preview
```

`REJECTED` 退出 2，原因为 `environment conflict`。不能把同名 preview 资料用于 lab。仅传 `--stack java-17` 也会被拒绝，不能借此跳过 MyBatis 条款。

## 四层知识怎样组合

```mermaid
flowchart TD
    G["仅通用任务"] --> A["L1 通用研发"]
    P["已确认的项目"] --> R["注册表核对归属、环境与技术栈"]
    R --> A
    R -->|声明公司| B["L2 公司"]
    R -->|声明领域| C["L3 领域"]
    R --> D["L4 项目"]
    A --> M["按任务和技术栈选择，拒绝重复与冲突"]
    B --> M
    C --> M
    D --> M
    M --> S["交审查者核绑定、来源和必验项"]
```

| [登记项目](../projects/registry.json) | 公司 | 领域 | 环境与技术栈 | 项目条款 |
| --- | --- | --- | --- | --- |
| shelf-service | [acme](../companies/acme/rules.json) | [library](../domains/library/rules.json) | lab，Java 17、Spring Boot、MyBatis | [服务调用与目录](../projects/shelf-service/rules.json) |
| shelf-index | acme | 明确不适用 | preview，Java 17 | [索引入口](../projects/shelf-index/rules.json) |
| shelf-reader | [folio](../companies/folio/rules.json) | library | preview，Java 17、Spring Boot | [书名展示](../projects/shelf-reader/rules.json) |

公司与领域各自声明。前两项共享公司条款，第一项与第三项共享领域条款，每项只取自身 L4。后两个项目没有冻结差异，`candidate` 为 `unknown`，核验保留缺证。只需[L1](../standards/rules.json)时，显式用 `--generic`，无需读取注册表、公司、领域或项目文件。

```sh
python3 tools/rule-selection/select.py --generic --task code-review --stack java-17
python3 tools/rule-selection/select.py --project shelf-index --task code-review
python3 tools/rule-selection/select.py --project shelf-reader --task code-review
python3 tools/rule-selection/select.py --project shelf-service --task implementation
```

依次命中 1、3、5、1 条。通用任务省略技术栈时，条件项记入 `unknown`，返回 `UNKNOWN` 和退出码 3。已知技术栈不满足条件或任务不同的项列入 `not_applicable`。通用任务无法核验项目。项目模式省略技术栈时使用完整登记，传入时仅作集合相等断言。公司、领域和环境参数也只能作断言。

## 信任与维护

1. **先确认可信副本**。使用者独立确认仓库版本、项目、任务、环境与允许读集。程序从脚本位置确定根目录，信任受审代码、[版本与摘要清单](../tools/rule-selection/lock.json)和独立批准的公开读取范围。摘要用于检测漂移，无法认证同时修改代码和清单的人。调用方必须将报告与实际待审项目、任务和候选比对。工具不识别调用者，也不扫描当前工程推测技术栈。
2. **登记项目**。以唯一小写项目名为键，填写 `company`、`domain`、`environment`、`stack`、`candidate`。公司或领域确实不适用才填 `not-applicable`，不得用缺字段或未知值替代。技术栈为非空且不重复的已支持标记列表。冻结候选时填本项目 `candidate.diff` 的 SHA-256。仅允许固定目录下的文件，拒绝路径片段、软链接和不匹配的身份。
3. **维护规则包**。每包有 `level`、`owner`、`version` 和非空 `rules`。规则用唯一 `id`、单一 `task`、必须全部满足的 `stack`（空数组表示任意栈）及 `require` 描述必验项。`proof` 默认 `line`，仅示例服务可用 `catalog`。`conflicts` 可列互斥条款 ID。按 L1 到 L4、层内按 ID 排序，全部命中项必验。重复 ID、重复 JSON 键、同选冲突和额外覆盖字段均拒绝。显式互斥以外的语义矛盾仍需人工检查。
4. **核版本和来源**。修改规则时更新包版本，审阅后在清单中固定同一版本和实际文件字节 SHA-256，注册表变更需单独更新其摘要。每条命中记录返回路径、版本、摘要、条件、原因与必验项。选中来源缺失或漂移时拒绝，不搜索相邻目录补齐。
5. **重新取得证据**。按选择输出的 `selection` 绑定任务、项目、候选与规则结果，在项目下的 `<任务名>.json` 记录同名字段，并以 `lines` 将规则 ID 映射到从 1 开始的行号和完整行文本。与候选逐行比对，引用缺失保留缺证，身份、内容或项目冲突拒绝。换候选或规则后重审受影响项，不能直接把旧引用换个摘要继续用。

`--with-catalog` 仅请求使用[另行限定的公开范围](../workflows/examples/local-evidence/scope.json)，本身不授予权限。示例明确把 shelf-service 的 lab 环境对应到 [Datas](../datas/shelf.json) 的 shelf/lab/catalog，固定演示时点 150，并按[资料绑定方法](project-evidence.md)核唯一有效登记与完整许可后读取。其他项目不能借用这个映射。真实项目须另建独立许可与取证适配，不能把演示许可移作他用。

## 在代码审查时交接

沿[研发流程](../workflows/java-spring-development.md)的冻结和代码审查阶段，由[代码审查者](../agents/code-reviewer.md)通过[审查 Skill](../skills/code-review/SKILL.md)固定清单。先交绑定、差异身份、命中依据与缺口，按需展开行引用和原始记录。保留[通用审查方法](../standards/code-review.md)要求的反例、影响与关闭标准。默认检查仍可独立运行，原有流程无需启用本实验。

[专项测试](../tests/test_rule_selection.py)已接入便携回归，可单独运行 `python3 -B -m unittest discover -s tests -p 'test_rule_selection.py' -v`。查看[命令入口](../tools/rule-selection/select.py)与[选择和核验实现](../tools/rule_selection.py)。

[返回首页](../README.md) · [Brain 总图](../brain/README.md) · [验证指南](validation-guide.md)
