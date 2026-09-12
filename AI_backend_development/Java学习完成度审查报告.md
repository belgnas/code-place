# Java 学习完成度审查报告（独立智能体，对抗性审查）

> **报告性质**：本报告由独立审查智能体生成，**不采信** `学习进度.md` 中已有的审查结论，全部关键论断均在 JDK 24 上重新验证。
> **审查时间**：2026-09-12 18:00（UTC+8）
> **审查方式**：通读 5 份文档全文（约 5,200 行/13.6 万字符）→ 字节级检查 → 实际编译运行练习代码 → 编写 10 组独立验证程序核对高危知识点 → 逐条核对上一轮 6 处修复。
> **环境**：Windows 11 / PowerShell 7 / JDK 24（`C:\Program Files\Java\jdk-24`）/ Maven 3.9.16

**被审查文件清单**

| 类别 | 文件 |
|---|---|
| 文档 | `Java语言基础详解.md`、`Java面向对象详解.md`、`Java常用核心类详解.md`、`Java反射与注解详解.md`、`Javadoc详解.md` |
| 代码 | `反射练习\Component.java`、`Inject.java`、`UserService.java`、`OrderService.java`、`MiniIoC.java`、`SingletonTest.java` |
| 上下文（结论均被重新验证） | `学习进度.md`（另附带检查了 `Maven详解.md`） |

---

## 1. 总体评分

**88 / 100**

一句话判断：这套资料的知识骨架扎实、示例可运行、绝大多数高危点（`Integer` 缓存、`ArrayList` 1.5 倍扩容、PECS 方向、`Arrays.asList` 定长、`@Retention` 三策略、注解数组防御性复制）经实测**完全正确**，可以开始 Maven；但存在 **2 处必须修正的知识性错误**（`@Repeatable` 容器保留策略的场景根本编译不过；`setAccessible` 的绝对化说法与 JDK 9+/24 模块系统冲突）、**1 处修复未同步到 `Maven详解.md`**、**1 处目录断链**，以及 2 项清单覆盖缺口（可变参数、IO/文件基础）。

---

## 2. 必修缺口

### 2.1 阻塞「开始学 Maven」的必修缺口：**无**

Maven 阶段只需要「能读懂 `.java`、知道类与注解是什么」，现有资料绰绰有余。

### 2.2 Step 4（设计图书表 / 写实体）之前必须补的（上一轮定性正确，予以确认）

| 缺口 | 定性是否正确 | 说明 |
|---|---|---|
| `BigDecimal` | ✅ 正确 | `double` 存价格是经典错误，实体 `price` 字段必用 |
| `java.time`（`LocalDateTime`） | ✅ 正确 | `createTime`/`updateTime` 自动填充必用；**建议连同 `DateTimeFormatter` 一起补**（JSON 序列化格式要调） |
| `try-with-resources` | ✅ 正确 | 补的时候必须同时讲 **`AutoCloseable` 接口** 与「关闭顺序与打开顺序相反」，否则只是背语法 |

### 2.3 同类性质、上一轮未记录的缺口（本次补充）

| 缺口 | 为什么算同类 | 建议时机 |
|---|---|---|
| **可变参数 `String... args`** | 文档自己在示例里用了 `List.of("UserService", "OrderService")`、`String.format`、`@RequestMapping` 等可变参数 API；从没学过 `T...` 会在读 Spring/JDK 签名时卡住。成本约 10 分钟 | 进入 Step 3 读框架 API 之前（可与 Step 4 三件套同批补） |
| **`List.of` / `Map.of` / `Set.of` 返回不可变集合、且不接受 `null`** | 文档多处**使用了** `List.of(...)`，却只警示了 `Arrays.asList` 的定长坑；学习者很容易认为 `List.of` 是「更现代的可变列表替代」，第一次 `add` 就抛 `UnsupportedOperationException` | 与 `Arrays.asList` 坑一起补（现在就能补，5 分钟） |
| **`Optional` 不能当实体字段 / 不能直接做 Controller 返回值** | 文档把 `Optional` 讲成「优雅处理 null」，但没提它是**返回值专用**的设计意图；Spring Boot 里把 `Optional` 放进实体或直接返回会被 Jackson 序列化坑到 | Step 5 写第一个接口之前 |

---

## 3. 知识性错误 / 不严谨表述（按严重程度排序）

### 3.1【严重 · 知识性错误】`@Repeatable` 容器注解的 `@Retention` 场景根本编译不过

- **文件/位置**：`Java反射与注解详解.md` 第 1900 行（§2.12 限制与注意事项 第 2 条）
- **原文**：「如果容器 `Tags` 采用 `CLASS` 策略，即使 `Tag` 本身是 `RUNTIME`，运行时反射也看不到容器……`getAnnotationsByType(Tag.class)` 会返回空数组。」
- **为什么错**：这个「如果」不成立——javac 直接拒绝该组合。实测（JDK 24）：
  ```
  error: retention of containing annotation interface (TagsClass) is shorter than
         the retention of repeatable annotation interface (TagR)
  ```
  文档把一个**编译期错误**描述成了**运行期空数组**，学习者照此实验会卡在编译不过，且学不到正确结论。
- **应该怎么改**：改成「容器注解的保留策略**不能短于**重复注解（否则编译报错）；两者都写成 `CLASS` 时编译通过，但运行时 `getAnnotationsByType` 返回长度 0 的数组（实测），必须**两者都标 `RUNTIME`** 才能在运行时读到」。

### 3.2【严重 · 与 JDK 24 实际行为不符】`setAccessible` 的绝对化表述 + 完全未提模块系统

- **文件/位置**：`Java反射与注解详解.md` 第 215、217 行（§1.3）
- **原文**：「只要有反射 + `setAccessible(true)`，**任何** private 成员都能被访问」「运行时反射能**绕过一切**访问控制」
- **为什么错**：JDK 9+ 引入模块系统后该说法不再成立，学习者用的正是 JDK 24。实测：
  ```
  String.class.getDeclaredField("value").setAccessible(true)
    -> java.lang.reflect.InaccessibleObjectException:
       module java.base does not "opens java.lang" to unnamed module
  java.util.ArrayList.elementData  -> 同样抛 InaccessibleObjectException
  classpath 上的自定义类 private 字段 -> 正常可写
  ```
  即：对**应用自己的类（未命名模块/classpath）**成立；对 **JDK 内部模块的私有成员**需要 `--add-opens java.base/java.lang=ALL-UNNAMED`，否则直接抛异常。写「任何」「一切」会让学习者在 JDK 24 上第一次尝试反射改 JDK 类时就撞墙且无法解释。
- **应该怎么改**：改为「对 classpath 上自己的类，`setAccessible(true)` 可以突破 private；JDK 9+ 起，JDK 内部模块的私有成员默认不可打开，会抛 `InaccessibleObjectException`，需要 `--add-opens`（这也是 JDK 24 已移除 `SecurityManager` 后更值得强调的边界）」。

### 3.3【中 · 修复未同步】`Maven详解.md` 仍写「编译 5 个文件」

- **文件/位置**：`Maven详解.md` 第 52、55 行（§1.2 痛点一）
- **原文**：「在《Java反射与注解详解.md》的迷你 IoC 练习中，编译 **5 个文件**用的是：`javac -encoding UTF-8 Component.java Inject.java UserService.java OrderService.java MiniIoC.java`」
- **为什么错**：实际目录有 **6** 个源文件，漏了 `SingletonTest.java`。上一轮把 `Java反射与注解详解.md` 的 5→6 改了，但同一事实在 `Maven详解.md`（学习者**当前正在读**的文档）里还是旧的，且命令不完整、照抄会在 `java SingletonTest` 时报 `ClassNotFoundException`。
- **应该怎么改**：同步为 6 个文件并补上 `SingletonTest.java`。

### 3.4【中 · 不严谨】`int → float` 被描述为「安全、不会溢出」

- **文件/位置**：`Java语言基础详解.md` 第 187、202 行（§3.1）
- **原文**：「### 3.1 自动类型转换（隐式）——**小转大，安全**」「类比「小水杯倒进大水杯，不会溢出」。`int → float` 也自动（float 表示范围更大）。」
- **为什么错**：`float` 尾数只有 24 位，`int → float`、`long → float/double` 是**可能丢精度**的自动转换（JLS 的 widening 不等于无损）。实测：`int 16777217 → (float) 16777216`；`long 9007199254740993 → (double) 9007199254740992`。对算法竞赛背景的学习者，这个例子比「不会溢出」更有价值。
- **应该怎么改**：改为「小转大自动完成，但**不代表无损**：`int/long → float/double` 在数值超过有效位数时会丢精度（实测 16777217 存进 float 变 16777216）」。

### 3.5【中 · 不完整】`finally` 的「最常考陷阱」只讲了执行顺序，没讲真正会咬人的两条

- **文件/位置**：`Java常用核心类详解.md` 第 449、454 行（§6.2）与第 1081 行总结
- **原文**：「无论是否异常、无论 try 里是否有 return，finally 都执行」「⚠️ `finally` 在 `return` 之前执行——Java 最常考的陷阱之一。」
- **为什么错**：顺序说法本身没错，但把它标为「最常考陷阱」却漏掉了考试与踩坑的真正内容。实测：
  - `try { return 1; } finally { return 2; }` → **2**（`finally` 里的 `return` 覆盖返回值）
  - `try { int x=1; return x; } finally { x=2; }` → **1**（返回值在 `finally` 前已算好）
  - `try { throw ...; } finally { return 42; }` → **42**（`finally` 的 `return` **吞掉异常**，且编译器不报错）
- **应该怎么改**：补一句「`finally` 里**不要写 `return`**：它会覆盖 `try` 的返回值并吞掉异常；同时注意 `try` 的返回值在 `finally` 执行前就已确定」。

### 3.6【低 · 不严谨】`super` 被称作「父类的引用」

- **文件/位置**：`Java面向对象详解.md` 第 339 行（§4.4）
- **原文**：「`super` = 父类的引用（与 `this` 相对）：」
- **为什么错**：`super` 是**关键字**，不是表达式/引用：不能赋值、不能传参、不能单独使用。实测 `Object o = super;` → `error: '.' expected`。（`this` 才是真正的引用。）
- **应该怎么改**：改为「`super` 是**限定关键字**：`super.成员` 表示『从父类视角访问该成员』，`super(...)` 表示『调用父类构造器』；它本身不是一个对象引用」。

### 3.7【低 · 不严谨】`Math.round` 说成「四舍五入」

- **文件/位置**：`Java常用核心类详解.md` 第 341 行（§5.1）
- **原文**：`Math.round(3.5)     // 4        四舍五入（返回 int/long）`
- **为什么错**：`Math.round` 的语义是 `floor(x + 0.5)`，即**向正无穷方向**取半值。实测 `Math.round(-3.5) = -3`、`Math.round(-2.5) = -2`，与「四舍五入」的直觉（-4、-3）不同。算法题里这是真实踩坑点。
- **应该怎么改**：注明「等价于 `floor(x + 0.5)`，负数结果是 `-3` 不是 `-4`」。

### 3.8【低 · 不严谨】自增自减一节的 C++ 对比失准

- **文件/位置**：`Java语言基础详解.md` 第 301 行（§4.2 ④）
- **原文**：「**④ 自增自减求值顺序（Java 有严格规范，C++ 是未定义行为）：**」后接 `int a = i++; int b = ++i;`
- **为什么错**：给出的例子在 C++ 中同样是**良定义**的（`i++` 单独作为一个完整表达式无歧义）；C++ 的未定义行为指的是**同一表达式内对同一变量多次无序修改**（如 `i = i++`）。对比对象举错了。
- **应该怎么改**：举例改成 `i = i++ + ++i;` 这类真正的 UB 场景，或直接说明「Java 里 `i = i++` 有定义（结果是旧值，实测 5），C++ 里同类写法是 UB」。

### 3.9【低 · 不严谨】`byte` 的 C++ 对照

- **文件/位置**：`Java语言基础详解.md` 第 135 行（§2.1 表）
- **原文**：`| byte | 1 | -128 ~ 127 | C++ 没有此类型 |`
- **为什么错**：C++ 有 `signed char`（同为 8 位有符号，行为一致），C++17 还引入了 `std::byte`。说「没有此类型」会让读者以为 C++ 里没有对应物。
- **应该怎么改**：改为「C++ 无叫 `byte` 的内置类型，对应物是 `signed char`（Java 的 `byte` 一律有符号）」。

### 3.10【低 · 措辞错误】练习代码的分类描述

- **文件/位置**：`Java反射与注解详解.md` 第 2331 行（§3.8）
- **原文**：「共 6 个源文件：**5 个容器本体** + 1 个单例验证」
- **为什么错**：6 个文件的**数量正确**（这是上一轮的修复点，✅），但分类错误：6 个文件是 2 个注解 + 2 个业务类 + 1 个容器 + 1 个测试，只有 `MiniIoC.java` 是「容器本体」。
- **应该怎么改**：改为「6 个源文件：2 个自定义注解 + 2 个业务类 + 容器本体 `MiniIoC` + 单例验证 `SingletonTest`」。

### 3.11【低 · 记录与事实不符】`学习进度.md` 对 `SingletonTest` 的描述错了，且高估了文档的编码说明

- **文件/位置**：`学习进度.md` 第 92、95 行
- **原文 1**：「`SingletonTest.java` | 验证单例语义（**二次 `init()` 会产生新对象，`a != b`**）」
  - **错因**：代码里是**同一个容器**连续两次 `getBean`，实测输出末行为 `true`（`a == b`）。「二次 `init()` 产生新对象」是 `Java反射与注解详解.md` 第 2325 行的另一条正确结论，被拼错了对象。
- **原文 2**：「Windows 控制台默认 GBK，中文输出乱码需设 `-Dstdout.encoding=UTF-8`，这个坑文档里已记录。」
  - **错因**：`Java反射与注解详解.md` 第 2350 行**并没有**记录 `-Dstdout.encoding=UTF-8`，它记录的是「用 `java MiniIoC > out.txt` 重定向后按 GBK 打开」。
- **应该怎么改**：修正第 92 行描述；第 95 行改为「文档记录了重定向 + GBK 的查看方式；PowerShell 下需改用 `cmd /c` 或加 `-Dstdout.encoding=UTF-8`（原因见本报告 5.4）」。

---

## 4. 上一轮 6 处修复的逐条核对结果

| # | 声称的修复 | 核实结果 | 证据 |
|---|---|---|---|
| 1 | `ArrayList`「扩容翻倍」→ 约 1.5 倍，并标注 `libstdc++` 的 vector 才是翻倍 | ✅ **已落实且正确** | `Java常用核心类详解.md` 第 742-743 行：「扩容约 **1.5 倍**（新容量 = 旧容量 + 旧容量 >> 1）……而 libstdc++ 的 `std::vector` 通常翻倍」。实测反射读 `elementData.length`：10 → 15 → 22，确认 1.5 倍 |
| 2 | 增强 for「改不了元素」表述不严谨 → 补对象数组情形 | ✅ **已落实且正确** | `Java语言基础详解.md` 第 437-447 行有完整补充：「`b.price = 0` ✅ 有效：改的是对象本身；`b = new Book()` ❌ 无效：换引用只改副本」 |
| 3 | `Java语言基础详解.md` 目录 3 个章节「（待补）」→ 带锚点正式链接 | ✅ **已落实** | 全文 grep `待补/TODO/占位` 无命中；目录 6 项均为锚点链接，脚本校验 6 个锚点全部命中现有标题（0 断链） |
| 4 | 反射文档文件数 5→6、补 `SingletonTest` 与编译/运行命令 | ⚠️ **半落实**：反射文档已改，`Maven详解.md` 未同步 | `Java反射与注解详解.md` 第 2331-2337 行：6 个源文件 + 完整 `javac`/`java` 命令 ✅（实测可用）；但 `Maven详解.md` 第 52、55 行**仍写「5 个文件」且命令缺 `SingletonTest.java`** ❌（见 3.3） |
| 5 | `Arrays.asList` 定长列表坑 → 补警示 | ✅ **已落实且正确** | `Java常用核心类详解.md` 第 913-916 行；实测 `add` 抛 `UnsupportedOperationException`、`set` 允许，与文档一致 |
| 6 | `Java面向对象详解.md` 第 101 行真实 NUL 字节 → 替换为转义文本 | ✅ **已落实**：全目录 9 个 `.md` 零残留 | 字节级扫描：所有 `.md` 文件 `NUL=0`，`0x00-0x1F`（除 `\t\r\n`）与 `0x7F` 控制字符计数为 0，全部为合法 UTF-8、无 BOM。第 101 行现为文本 `'\u0000'（码点 0 的空字符 NUL，**不是空格**）` |

---

## 5. 实践验证结果

### 5.1 编译与运行（原始命令，实机实测）

```
javac -encoding UTF-8 Component.java Inject.java UserService.java OrderService.java MiniIoC.java SingletonTest.java
→ 退出码 0，无警告
```

`MiniIoC` 实际输出（控制台）：

```text
[容器] 创建 bean：UserService
[容器] 创建 bean：OrderService
[容器] 注入：OrderService.userService
注册用户：张三
为 张三 创建订单
```

**与文档 §3.5（第 2160-2166 行）和 §3.8（第 2342-2348 行）宣称的输出逐行一致**，✅ 完全吻合。

`SingletonTest` 实际输出：`两次 getBean 拿到同一个对象吗？true` —— 与文档第 2252 行 `System.out.println(a == b); // true` 和第 2337 行「输出末尾为 true」一致 ✅。

### 5.2 代码逻辑与文档描述的一致性

| 文档描述 | 代码事实 | 结论 |
|---|---|---|
| 两阶段：先创建全部 bean，再统一注入 | `init()` = `createBeans(classNames)` → `injectDependencies()` | ✅ 一致 |
| 类名顺序无关（两阶段的好处） | 注入阶段只查已填充的 Map，顺序确实无关 | ✅ 一致 |
| 没贴 `@Component` 的类被跳过 | `isAnnotationPresent(Component.class)` → `continue` | ✅ 一致 |
| 找不到依赖静默注入 null | `beans.get(...)` 返回 null，`field.set` 不校验 | ✅ 一致（文档 §3.6① 已作为陷阱点出） |
| 6 个源文件 | 目录内 6 个 `.java` | ✅ 数量一致（但措辞「5 个容器本体」不准，见 3.10） |
| 再次 `init()` 会创建新对象（§3.7 末） | `createBeans` 重新 `newInstance` 并覆盖 Map | ✅ 一致 |

### 5.3 文档命令可用性

- 文档给出的 `javac` / `java MiniIoC` / `java SingletonTest` 全部可用 ✅
- `Javadoc详解.md` 的命令在 JDK 24 上实测全部可用：`javadoc -encoding UTF-8 -charset UTF-8 -d docs Book.java`（退出码 0，生成 `docs\index.html`）、`-Xdoclint:none`、`-private` 均正常 ✅

### 5.4 编码坑的实测结论（文档第 2350 行的说明需要修正）

| 方式 | `out.txt` 真实字节 | 能否按 GBK 正确查看 |
|---|---|---|
| `cmd /c "java MiniIoC > out.txt"` | 合法 GBK（如 `c8 dd c6 f7` = 「容器」） | ✅ 可以 |
| PowerShell `java MiniIoC > out.txt`（文档代码块标注的就是 `powershell`） | UTF-16LE BOM `ff fe` + 中文全部变成 `U+FFFD` 替换字符 | ❌ 不可以，中文**已不可逆损坏** |

原因：PowerShell 的 `>` 会先把原生命令输出按 `[Console]::OutputEncoding` 解码成字符串、再以 UTF-16LE 写出；GBK 字节被误判为 UTF-8 → 替换字符。因此文档「用 `java MiniIoC > out.txt` 重定向后按 GBK 打开即可看到正确内容」这句话在 **PowerShell 下不成立**。建议改为：「在 **cmd** 下重定向可按 GBK 打开；PowerShell 下请用 `java -Dstdout.encoding=UTF-8 MiniIoC`，或 `cmd /c` 执行重定向」。

### 5.5 其他高危知识点实测（用于判断文档正确性）

| 知识点 | 文档说法 | 实测（JDK 24） | 结论 |
|---|---|---|---|
| `Integer` 缓存范围 | `[-128, 127]` | 127→`true`，128→`false`，-128→`true`，-129→`false` | ✅ 正确 |
| `ArrayList` 扩容倍数 | 约 1.5 倍 | 0 →（首次 add）10 → 15 → 22 | ✅ 正确 |
| `HashMap` 扩容/树化阈值 | **文档完全未提** | 首次 put 建表 16，21 个元素后 32（阈值 12） | ⚠️ 覆盖缺口（非错误） |
| `Arrays.asList` | 定长、可 set、不可 add | `add`→`UnsupportedOperationException`，`set` 正常 | ✅ 正确 |
| `List.of` 不可变 | **文档未说**（却在使用） | `add`/`set` 均抛 `UnsupportedOperationException`，`null` 抛 NPE | ⚠️ 覆盖缺口（见 2.3） |
| `Arrays.asList(int[])` | **文档未说** | 返回 `size == 1` 的 `List<int[]>` | ⚠️ 可选补充 |
| 注解数组元素防御性复制 | 返回副本、改副本不影响注解 | `first == second` → `false`；改副本后重读仍是原值 | ✅ 正确 |
| `@Retention` 三策略表 | SOURCE/CLASS/RUNTIME，CLASS 为默认 | 与 JLS 一致 | ✅ 正确 |
| PECS 方向 | Producer→Extends（只读）、Consumer→Super（只写） | 与 JLS 一致 | ✅ **方向没写反** |
| `finally` 与 `return` | 「在 return 之前执行」 | 顺序对；但漏 `return` 覆盖/吞异常（实测 2 / 42） | ⚠️ 不完整（见 3.5） |
| `Math.round(-3.5)` | 「四舍五入」 | `-3` | ⚠️ 不严谨（见 3.7） |
| `int → float` | 「安全、不会溢出」 | 16777217 → 16777216 | ⚠️ 不严谨（见 3.4） |
| `equals`/`hashCode` 契约 | 必须基于相同字段 | 文档中 `Book` 两方法均用 `title`+`price`，一致 | ✅ 正确 |
| 反射 API 时效性 | 全部使用 `getDeclaredConstructor().newInstance()` | JDK 24 无废弃警告（未用 `Class.newInstance()`） | ✅ 良好 |

---

## 6. 完整性建议（可选补充知识点与时机）

| 知识点 | 建议时机 | 理由 |
|---|---|---|
| 可变参数 `T...` | Step 3 前 | 读 Spring/JDK 签名必用（见 2.3） |
| `List.of`/`Map.of` 不可变语义 | 现在（5 分钟） | 文档已在用 `List.of`，不补会踩坑 |
| `try-with-resources` + `AutoCloseable` | Step 4 前 | 上一轮已列，确认必补 |
| `BigDecimal` | Step 4 前 | 上一轮已列，确认必补 |
| `java.time` + `DateTimeFormatter` | Step 4 前 | 上一轮已列，建议扩容到格式化 |
| IO / 文件基础（`Reader`/`Writer`、`Files`） | Step 8（日志/配置文件）前后 | 图书 CRUD 用不到，属于「用到再补」；但可作 `IOException` 的落地背景 |
| `Comparator` / `Comparable`、`List.sort` | 写排序查询时 | MyBatis-Plus 的 `orderByAsc` 可替代，不阻塞 |
| `record`（JDK 16+） | Step 2/3 读配置类时 | Spring Boot 3 的 `@ConfigurationProperties` 常用 record；实体不用 |
| 枚举的字段/构造方法（如 `ON_SALE(1)`） | Step 4-5（若状态列存 0/1/2） | 也可直接存枚举名字符串，故非必修 |
| `HashMap` 扩容/树化阈值（8/6、0.75、16） | 面试前 | 与 Spring Boot 使用无关，纯粹八股 |
| 泛型擦除的实际限制（不能 `new T[]`、`instanceof List<String>` 非法、`getGenericType`） | Step 3 讲 DI 按类型注入时 | 文档第 542 行只有「类型擦除」四个字带过，配合反射/Spring 时才需要展开 |
| `Collectors.toMap/groupingBy`、`Map.merge/computeIfAbsent` | 写统计类接口时 | 当前 Stream 章节只覆盖到 `toList/count/reduce` 的常用面 |
| `static import`、静态嵌套类 | 用到再补 | 已在上一轮清单中，同意 |
| `String.isBlank/strip/formatted`（11+） | 用到再补 | 可选 |

---

## 7. 文档质量瑕疵清单

1. **断链 1 处**：`Java反射与注解详解.md` 第 20 行目录项 `[反射 vs 直接调用：什么时候用反射](#17-反射-vs-直接调用什么时候用反射)`，锚点写的是「什么时候**用**反射」，而第 392 行标题是「什么时候**使用**反射」→ 锚点失效。其余 4 份文档脚本校验 **0 断链**。
2. **同名标题导致锚点冲突**：`Java反射与注解详解.md` 有 5 个同名四级标题「生活类比」（第 91、176、247、292、346 行），`#生活类比` 只能跳到第一个；建议改为「1.1 生活类比」式的唯一标题。
3. **代码块重复**：同文档 §1.5「invoke 的两个参数」（第 302-313 行）与紧邻的上一段示例（第 274-290 行）几乎逐字重复，删一处即可。
4. **示例前后不一致**：同文档 §1.2（第 126-127 行）断言 `System.out.println(c2 == c3)` 为 `true`，但 `c3` 来自 `Class.forName("com.example.Book")`，而全文档其余示例的 `Book` 都在默认包（无 package 声明）→ 该断言在示例语境下不成立。建议统一带上包名或去掉这一行。
5. **「自包含示例」并不自包含**：`Javadoc详解.md` 第 309 行称「下面是一个自包含示例」，但 `BookService` 引用的 `Book` 类型（及 `BookNotFoundException`）没有在该片段中定义，直接复制不能编译（实测仅 `Book`/`BookNotFoundException` 未定义会报错）。
6. **`Maven详解.md` 目录 7 个锚点全部断链**（第 3-9 章指向尚未撰写的章节，如 `#3-pomxml-...`）——属于「目录已占位」的进行中状态，不阻塞，但建议在 Step 0 收尾时清理或补齐。
7. **`学习进度.md` 两处记录与事实不符**（见 3.11），以及第 92 行把 `MiniIoC` 的「二次 init」结论错挂到 `SingletonTest` 上。
8. **正向结论（无问题，供对照）**：5 份学习文档**零对话残留**（无「你刚才/上一节/答对了/本小步」等痕迹，`grep` 仅命中 `CLAUDE.md`/`AGENTS.md`/`学习进度.md` 等元文件）；**零 NUL/控制字符、零 BOM、零行尾空白与 Tab**；语言基础 / 面向对象 / 常用核心类 / Javadoc 四份文档的目录锚点**全部可用**；除上述第 3 条外无其他重复段落。

---

## 8. 一句话结论

**可以开始 Maven 学习**——阻塞性 Java 缺口为零；请优先花 30 分钟修掉 3.1、3.2 两处知识性错误并同步 3.3 与第 20 行断链，然后把「可变参数 + `List.of` 不可变」并入 Step 4 前的补缺清单。
