---
atom_nature: acceptance
atom_secondary_natures: []
atom_applicability: domain
atom_scope_detail: 仅适用于本文声明的任务、消费者和必要前提
maintenance_role: canonical
atom_domain: Java/Spring 实现检查
---
**目的**：核 Java/Spring 改动的装配、依赖和实际工程行为，定位需要验证的影响。

**适用于**：供当前方法的责任 Agent、作者与审查者使用；目标工程使用 Java 或 Spring 时。

# Java/Spring 实现检查

## 适用条件

目标工程使用 Java 或 Spring 时。

## 输入

实际构建文件、CI、源码、依赖与运行配置。

## 操作步骤

从当前工程确认语言与框架约束，沿用其有效约定。核注入、事务边界、异常语义、资源关闭、空值和集合行为；修改共享状态时检查线程安全。配置、Bean、profile 或打包发生变化时，用真实容器装配测试验证，不能用 Mock 注入替代。数据库和事件调用核当前事务与重复处理策略。文档中的注解偏好不作为所有项目统一禁令。

### 集合快照与防御性复制

先明确边界交付动态视图还是固定快照。固定快照应在接收可变集合时复制容器，返回时只暴露不可修改的结果。Java 10+ 可用 `List.copyOf` 复制列表，且应确认契约允许拒绝空元素。Java 8 可组合 `new ArrayList<>(source)` 与 `Collections.unmodifiableList`，并按契约处理空元素。只包装原列表会形成随原列表变化的视图。

两种复制都保留对元素的引用。元素可变且快照要冻结其内容时，逐个转换成不可变值或按契约深拷贝。验证时分别修改原列表、尝试修改返回值，以及在适用时修改原有元素。核已有调用者依赖的顺序、空值和可变性约定。见[集合快照案例](../workflows/examples/collection-snapshot/README.md)。

### 在输入和输出边界复制字节数组

对象需要保留创建时收到的字节时，把输入复制到 `private final byte[]` 字段。Java 的 `final` 固定字段的引用，数组元素仍可修改。构造器和读取方法都用 `Arrays.copyOf(bytes, bytes.length)`，按原长度复制字节并保留顺序。输入副本隔离调用方传入的数组，读取副本允许调用方修改拿到的结果。

按接口契约处理 `null` 和空数组。验证时先核对返回的长度和顺序，再分别修改原输入和一次读取结果。每次改动后重新读取，确认仍能得到相同的初始字节。见[字节数组快照案例](../workflows/examples/byte-array-snapshot/README.md)。

### 用区间视图修改列表或复制区间

先确认调用方需要修改原列表还是独立保留一段数据。对 `ArrayList`，`subList(from, to)` 取包含 `from`、排除 `to` 的区间，返回与原列表共享数据的视图。通过视图调用 `set` 会修改原列表对应位置，原列表对这些位置的 `set` 也会反映到视图。调用 `source.subList(from, to).clear()` 会从原列表删除该区间。

持有视图时，若绕过视图直接对原列表做增删等结构修改，继续使用该视图的行为没有定义。需要独立修改或长期保留区间时，在视图仍有效时用 `new ArrayList<>(source.subList(from, to))` 复制容器。副本保留元素引用，需要冻结可变元素时沿用本页集合快照的约定。验收分别核双向替换、区间删除和复制后的独立修改。见[列表区间案例](../workflows/examples/sublist-range/README.md)。

### 数组转换为列表时保留预期的修改行为

把对象数组传给 `Arrays.asList` 得到固定大小的列表视图。`set` 会改写原数组，直接替换数组元素也会反映到视图。调用方需要增删元素，或者需要独立替换元素时，可用 `new ArrayList<>(Arrays.asList(array))` 复制元素引用到可调整大小的列表。元素本身可变时，按上节核对是否需要复制元素。

`int[]` 等基本类型数组传给 `Arrays.asList` 时，数组整体成为列表的一个元素。若需要逐项装箱，可用 `Arrays.stream(intArray).boxed().collect(Collectors.toList())`。若调用者还需要增删，使用 `Collectors.toCollection(ArrayList::new)` 明确列表类型。见[数组转列表案例](../workflows/examples/array-list-view/README.md)。

### 按 Java 版本与可修改契约选择 Stream 列表写法

先核工程的目标 Java 版本和调用方是否需要修改结果。Java 16 起，`Stream.toList()` 返回不可修改的列表。流有明确的遍历顺序时，收集结果保留该顺序，向返回列表追加或替换元素会抛出 `UnsupportedOperationException`。

Java 8 起可用 `collect(Collectors.toList())` 收集结果，接口对返回列表的可修改性没有保证。调用方需要追加、删除或替换元素时，用 `collect(Collectors.toCollection(ArrayList::new))` 明确创建可修改的列表。面向 Java 8 或 11 的不可修改快照沿用本页集合快照的方法。

更换收集写法时，用同一组有序输入核对结果顺序，再验证调用方实际用到的修改操作。见[流收集列表案例](../workflows/examples/stream-list-mutability/README.md)。

### 字符串空白判断

先按接口契约约定怎样处理 `null`、空串和仅含空白的字符串。必填字段若拒绝这三类输入，在调用实例方法前先判空引用。Java 11 起，`String.isBlank()` 按 `Character.isWhitespace` 判断空串和仅含 Java 空白的字符串，返回布尔值并保留原值。

替换已有判断时核对边界行为。`trim().isEmpty()` 对全角空格 U+3000 返回 `false`，而 `isBlank()` 返回 `true`。仅含不换行空格 U+00A0 的字符串调用 `isBlank()` 返回 `false`。业务若也要拒绝这类输入，应明确字符范围并验证。见[空白字符串判断案例](../workflows/examples/blank-string/README.md)。

### 按目标 JDK 对筛选条件取反

先确认接口要排除哪些值，再核构建配置中的目标 Java 版本。需要保留非空字符串时，Java 11 起可用 `filter(Predicate.not(String::isEmpty))`。面向 Java 8 时，可先定义 `Predicate<String> isEmpty = String::isEmpty`，再用 `filter(isEmpty.negate())`，也可写 `filter(value -> !value.isEmpty())`。

取反只翻转原条件的布尔结果。调用 `String::isEmpty` 前，若接口允许丢弃 `null` 元素，可先执行 `filter(Objects::nonNull)`。若接口要求拒绝含 `null` 的输入，应按约定报告失败。仅包含空格的字符串通过非空筛选，若还要排除空白字符串，按上节选择判断条件。用普通字符串、空串、仅含空格和 `null` 核对筛选结果及顺序。见[筛选条件取反案例](../workflows/examples/predicate-negation/README.md)。

### 小文本文件的字符集与解码错误

按文件格式约定选择字符集和坏字节处理策略。Java 11 起，`Files.readString(path)` 固定使用 UTF-8，`Files.readString(path, charset)` 使用指定字符集。两者读入整个文件，保留原始行结束符，遇到所选字符集下格式错误或无法映射的字节序列会抛出 `IOException`。选用前确认文件大小可控。

Java 8 若要保持严格解码，可用 `Files.newBufferedReader(path, charset)` 并处理读取时的 `IOException`，也可用配置为 `CodingErrorAction.REPORT` 的 `CharsetDecoder`。如果契约允许替换坏字节，可以用 `new String(bytes, charset)`，它会将格式错误或无法映射的序列替换为该字符集的默认替换字符串。验收时覆盖非 ASCII 字符、原始换行及一组无效字节，分别验证正常文本与所选错误策略。见[小文本文件解码案例](../workflows/examples/text-file-decoding/README.md)。

### Optional 的映射与缺席约定

处理 `Optional<T>` 时，先确认转换函数的返回契约。函数直接返回值时用 `map`，返回 `null` 会得到 `Optional.empty()`。如果输入已有值且转换结果按业务约定必有值，在转换函数内验证结果，按接口约定报告异常，保留异常与正常缺席的区别。

函数已返回 `Optional<U>` 时用 `flatMap`，结果保持单层 `Optional<U>`。允许缺席时，函数返回 `Optional.empty()`。函数错误地返回 `null` 时，`flatMap` 抛出 `NullPointerException`。输入是空的 `Optional` 时，两种方法都会跳过转换函数。核对正常值、允许缺席的结果、空输入和违反返回约定的结果。见 [Optional 映射案例](../workflows/examples/optional-mapping/README.md)。

### 异常传播与日志责任

用契约区分预期缺席、可恢复错误和操作失败。只有契约允许的缺席才返回空结果。跨层转换异常时，在能赋予错误稳定含义的边界转换并保留原因为 `cause`。若调用者仍需重试或回滚，应验证转换后的异常类型保留这些行为。

指定一次故障记录的责任边界，由该边界生成一次必要的诊断事件。普通中间层继续传播异常。面向调用者的错误使用稳定错误码和安全提示。诊断信息按日志策略选择字段，避免输出原请求、响应或含敏感数据的异常消息。核验缺席与失败的返回差异、原异常链和记录次数。见[异常边界案例](../workflows/examples/exception-boundary/README.md)。

### 按日志级别延迟计算消息

Java 在进入日志方法前就会求出普通实参。占位符可以延迟消息格式化，作为实参传入的 `summarize()` 仍会先执行。需要避开禁用级别下的摘要计算时，使用当前日志 API 支持的 `Supplier` 重载，或在确认级别已开启的分支内计算。例如，`java.util.logging.Logger` 支持 `logger.fine(this::summarize)`。

日志摘要只读取允许记录的必要数据，避免在计算中访问外部服务或修改业务状态。用计数器和内存日志接收器分别验证计算次数与记录数，覆盖级别开启及关闭。见[延迟计算日志消息案例](../workflows/examples/lazy-logging/README.md)。

### Map 查询区分缺键、空值和默认值

先确认当前 `Map` 实现是否允许存入 `null`，再约定缺键和显式空值各自的含义。以允许空值的 `HashMap` 为例，缺键与显式映射到 `null` 时，`get(key)` 都返回 `null`。需要判断是否存在映射时，使用 `containsKey(key)`。

如果默认值只用于缺键，使用 `getOrDefault(key, fallback)`。若该键显式映射到 `null`，调用仍返回 `null`。如果接口约定两种情形都采用默认值，可以读取一次 `get(key)`，并在结果为 `null` 时返回默认值。对不允许空值的实现（例如 `ConcurrentHashMap`），先确认迁移后的契约能否表达原先的显式空值。共享可变映射中，分开调用 `containsKey` 和 `get` 时，中间可能发生更新。

用缺键、显式空值和已有值分别核两种默认值策略。见 [Map 查询与默认值案例](../workflows/examples/map-lookup-default/README.md)。接口定义见 Java SE 8 的 `java.util.Map` API。

### 用 Map.merge 累计同键的计数

按键汇总同类型数据时，可用 `counts.merge(key, increment, Integer::sum)`。缺键或该键映射到 `null` 时，直接存入传入的非空值。已有非空值时，合并函数依次接收旧值和传入值。若显式空值在当前业务中有单独含义，先处理该状态，再决定是否合并。

合并函数返回 `null` 会删除该键。业务需要保留零计数时，返回数值 `0`。测试先登记、再累计、空值初始化和删除四种行为。并发写入时按实际映射实现核对原子性。见 [Map 计数案例](../workflows/examples/map-merge-counts/README.md)。接口定义见 Java SE 8 的 `java.util.Map.merge`。

### 用 Map.entrySet 遍历并更新已有值

一次遍历要同时使用键和值时，通过 `map.entrySet()` 取得条目，再调用 `getKey()` 和 `getValue()`。条目集合是原映射的视图。遍历顺序取决于具体映射的契约，例如按插入顺序构造的 `LinkedHashMap`。

如果当前映射支持条目修改，可在遍历中用当前条目的 `setValue()` 替换已有值。该操作写回原映射并返回旧值。不可修改映射的条目可能抛出 `UnsupportedOperationException`，应先核对实际实现的契约。需要增删映射时，可以在一轮遍历完成后再处理。验证时核对读到的键值、写回后的原映射和不可修改条目的行为。见 [Map 条目视图案例](../workflows/examples/map-entry-view/README.md)。

### 用 ConcurrentHashMap 原子初始化同一个键

同一个 `ConcurrentHashMap` 中，可用 `computeIfAbsent` 原子地计算并建立缺失键的映射。计算返回非空值时，随后读取同一个键的调用可以复用该值，直到映射被移除或替换。保持计算短小，避免阻塞式外部 I/O、递归调用或在计算中更新该映射表。

计算返回 `null` 时方法返回 `null`，该键仍缺席。计算抛出运行时异常或错误时，原异常或错误传给调用方，该键仍缺席。两种情况下，后续调用都可以重新计算。原子性只覆盖这张映射表中的操作，外部副作用的去重须有自己的保障。验收时覆盖同键并发、空结果和失败后再次初始化。见 [同键初始化案例](../workflows/examples/concurrent-map-init/README.md)。

### 用 thenCompose 串联依赖的异步结果

后续函数直接返回一个值时，用 `thenApply` 映射前一阶段的结果。后续函数会返回 `CompletionStage<U>` 时，用 `thenCompose` 取得单层 `CompletionStage<U>`。组合结果等后续阶段完成。把同样的函数交给 `thenApply` 会得到 `CompletionStage<CompletionStage<U>>`，外层可在内层仍运行时先完成。

前一阶段异常完成时，`thenCompose` 跳过后续函数。后续阶段异常完成时，组合结果也异常完成。用两个可手动完成的阶段验证前一阶段成功后仍须等待后续结果，并分别覆盖两处失败。见 [依赖异步阶段案例](../workflows/examples/completion-stage-composition/README.md)。

### 批量并发的总超时与逐项结果

先确认任务独立、并发上限、单批大小和部分失败策略。使用明确所有权的执行器，为整批分配同一个等待预算。要用多次 `Future.get` 时，每次使用按单调时钟算出的剩余时间。小批独立任务可用带超时的 `invokeAll`，按输入顺序读取返回的 futures。

逐项保留成功、执行失败和取消结果。使用可稳定关联的条目标识，避免因完成顺序改变而对应错位。超时取消只发出停止请求。对可能继续执行或已发生的外部副作用，应沿原契约查证结果再决定是否重试。在线程切换前核实事务、身份和其他线程绑定上下文的实际传播。验证时混合快任务、失败任务和阻塞任务，检查逐项输出。见[总超时与部分结果案例](../workflows/examples/batch-deadline/README.md)。

### 阻塞等待的中断传播

先核阻塞 API 抛出 `InterruptedException` 时是否清除当前线程的中断标志。例如，`CountDownLatch.await()` 抛出该异常时会清除标志。接口允许抛出 `InterruptedException` 时，让异常直接传给调用方，由调用方决定如何响应中断。

如果接口无法声明这个受检异常，又必须将中断作为失败传出，在捕获处调用 `Thread.currentThread().interrupt()` 恢复标志，并在抛出接口约定的异常时保留原因为 `cause`。调用方应能区分正常完成、等待超时和中断。分别核正常路径、异常直接传播和转换后的标志及原因。见[阻塞等待的中断传播案例](../workflows/examples/thread-interruption/README.md)。

### 可重复的时间边界测试

先明确业务规则使用绝对时刻还是指定时区的日历日期，以及到期时刻是否仍有效。由程序入口提供 `Clock`，业务操作通过它读取时间。一次操作需要多处比较时，可先读取一次并复用该时刻，使同一操作的判定一致。按日历日期判断时，使用业务约定的时区。

测试用 `Clock.fixed` 分别核到期前、恰好到期和到期后。若业务按当地日期判断，再覆盖时差导致日期变化的场景。按契约使用实际存储或接口支持的精度，例如毫秒。见[固定时钟的到期边界案例](../workflows/examples/clock-boundary/README.md)。

### 哈希集合的相等性与稳定键

先按调用契约确定哪些字段共同标识一个条目。用同一组身份字段实现 `equals` 和 `hashCode`，保证相等对象产生相同的哈希值。不同身份可能产生相同的哈希值，集合仍用 `equals` 区分。

对象放入哈希集合或作为映射键期间，保持参与相等比较的字段稳定。可将这些字段封装在不可变键中，把会变化的名称、状态等放在映射值里。核验时，用两个独立创建的等价键分别插入和查询，再用不同身份和哈希碰撞的键测试隔离。见[哈希集合键案例](../workflows/examples/hash-collection-keys/README.md)。

### 资源关闭顺序与异常保留

先按接口契约确定资源的关闭责任。由当前操作负责释放的 `AutoCloseable` 资源可在 `try-with-resources` 中声明。先声明被依赖的资源，再声明使用它的资源，退出时会逆序关闭。后续资源初始化失败时，已成功初始化的资源仍会关闭。

操作和关闭同时失败时，从抛出的主异常上读取 `getSuppressed()`，保留关闭失败的诊断信息。若操作完成而关闭失败，关闭异常会向调用方传播。验证时分别覆盖操作与关闭同时失败、仅关闭失败和部分初始化失败，并核关闭顺序。见[资源关闭案例](../workflows/examples/resource-closing/README.md)。

### 遍历列表时删除当前元素

先确认调用契约允许原地删除，并核实际迭代器支持 `remove()`。用同一个迭代器的 `next()` 取得当前元素，满足删除条件时调用该迭代器的 `remove()`。一次 `next()` 最多对应一次删除。遍历期间通过列表本身增删元素会影响现有迭代器的行为，应沿实际集合契约处理。对于不支持删除的输入，可根据契约返回过滤后的新集合。

验收时放入相邻的两个待删项，核它们都被删除且其余项的顺序保留。若接口允许传入不可修改列表，还要验证约定的返回或拒绝方式。见[遍历删除案例](../workflows/examples/iterator-removal/README.md)。

## 输出

本工程适用规则、改动风险与验证证据。

## 角色职责

实现者判断适用性，验证者核实际行为和装配。

## 验收方法

编译与测试使用工程实际工具链；核心依赖缺失的行为符合当前契约；没有为消除启动错误随意改为可选依赖。

## 异常与停止

缺环境或依赖时记录未验证，不强制升级版本、下载工具或接入服务；不能把通用清单当真实工程已通过。

方法文档本身不提供执行权限，也不证明实际运行。返回：[Standards](README.md)。
