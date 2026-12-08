# Spring Boot 详解

> 本文档系统讲解 Spring Boot——Java 生态最主流的应用开发框架。
> 面向有 C/C++ 与算法竞赛背景、Java 语法已系统复习、Maven 已实操过的学习者。
> 前置：见《Java反射与注解详解.md》（注解 + 反射 + 迷你 IoC）、《Maven详解.md》（pom / 坐标 / 生命周期 / 父 pom）。
> 实践环境：Windows 11、JDK 24（编译目标 21）、Maven 3.9.16、Spring Boot **4.0.8**。
>
> **学习主线**：用 Spring Boot 做一个图书管理 API（纯 CRUD），边做边理解每个机制。

## 目录

1. [Spring Boot 是什么](#1-spring-boot-是什么)
2. [项目创建与骨架](#2-项目创建与骨架)
3. [启动类与自动配置](#3-启动类与自动配置)
4. [IoC 容器与 Bean](#4-ioc-容器与-bean)
5. [Web 层：Controller 与请求分发](#5-web-层controller-与请求分发)
6. [数据返回：JSON 与 record](#6-数据返回json-与-record)
7. [配置文件 application.properties](#7-配置文件-applicationproperties)
8. [运行与打包方式](#8-运行与打包方式)
9. [常见坑与排错](#9-常见坑与排错)
10. [速查表](#10-速查表)
11. [延伸学习](#11-延伸学习)

---

## 1. Spring Boot 是什么

### 1.1 三个层次的身份

| 层次 | 它是什么 | 类比 |
|------|---------|------|
| **Spring Framework** | IoC 容器 + 各类基础设施（Web MVC、事务、AOP）的**内核** | C++ 的标准库 |
| **Spring Boot** | 在内核之上做"开箱即用"的**脚手架**：自动配置、内嵌服务器、starter 依赖 | CMake + 预配好的工程模板 |
| **Spring 生态** | Spring Cloud、Spring Security、Spring Data 等外围 | 各种第三方库 |

一句话：**Spring 解决"组件怎么组装"（IoC），Spring Boot 解决"组装怎么不配错、少配置"（自动配置 + 起步依赖）。**

### 1.2 没有 Spring Boot 之前的老 Spring

- 只用 Spring Framework 写 Web 应用，需要手写/手配：`DispatcherServlet` 的 web.xml、视图解析器、JSON 转换器、外部 Tomcat 部署……
- 版本兼容全靠人肉核对：Spring 5 配 Jackson 几、配 Hibernate 几，错一个就是 `ClassNotFoundException`。
- Spring Boot 的答案：**约定优于配置 + 自动配置 + starter（按场景打包的依赖组合）+ 内嵌服务器**。

### 1.3 Spring Boot 4 一览（2025-11 发布）

| 项 | 要求/变化 |
|----|-----------|
| 最低 JDK | **17**（推荐 25） |
| 对应内核 | Spring Framework 7 |
| Jakarta EE | 11（Servlet 6.1、JPA 3.2） |
| JSON | **Jackson 3**（坐标从 `com.fasterxml` 变为 `tools.jackson`） |
| 移除 | `javax.*`（全走 `jakarta.*`）、JUnit 4、XML 配置 MVC |
| 新增 | API 版本控制、JSpecify 空安全、`@Retryable`/`@ConcurrencyLimit` 韧性注解、`BeanRegistrar` |

> 版本选择原则（本机实践）：学习期选**上一个稳定大版本**（4.0.x），不追 4.1/4.2，不碰 SNAPSHOT/M1。

---

## 2. 项目创建与骨架

### 2.1 Spring Initializr

网址 **https://start.spring.io**，官方项目生成器。本项目的选择（2026-09-14）：

| 选项 | 值 | 理由 |
|------|-----|------|
| Project | Maven | 本课程主线 |
| Spring Boot | 4.0.8 | 最新稳定版，非 SNAPSHOT/M1 |
| Group | `io.github.belgnas` | 反向域名（真实拥有的命名空间） |
| Artifact | `book-api` | 项目名 = 目录名 = jar 名前缀 |
| Package name | `io.github.belgnas.bookapi` | **横线必须去掉**（Java 标识符不允许 `-`） |
| Packaging | Jar | API 服务，不打 war |
| Java | 17（后改为 21） | Initializr 只列 LTS |
| Dependencies | Spring Web | 第一步只要 Web 场景 |

**生成的骨架**：

```text
book-api\
├── pom.xml                        ← 项目图纸（见 §2.2）
├── mvnw / mvnw.cmd / .mvn\        ← Maven Wrapper：项目自带指定版本 Maven
├── .gitignore / .gitattributes    ← 官方已含 target/ 等忽略规则
├── HELP.md
└── src\
    ├── main\
    │   ├── java\io\github\belgnas\bookapi\BookApiApplication.java   ← 启动类
    │   └── resources\application.properties                          ← 配置文件
    └── test\
        └── java\...\BookApiApplicationTests.java                    ← 测试类
```

### 2.2 生成版 pom 逐块拆解

```xml
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>4.0.8</version>
    <relativePath/>
</parent>
```

- **父 pom**：一个真实存在的 Maven 构件（`~/.m2/repository/org/springframework/boot/spring-boot-starter-parent/4.0.8/`）。
- 它预置了**几百个依赖的版本号**和全部插件配置 → 所以你下面的依赖**都不写版本号**（父 pom 统一裁决，即"依赖仲裁"）。
- `<java.version>21</java.version>` 之所以生效，是因为父 pom 里有一行 `<maven.compiler.release>${java.version}</maven.compiler.release>` 做**转发**——`java.version` 本身只是个普通变量，**Spring Boot 项目之外写它无效**。

```xml
<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter</artifactId>     <!-- 不写版本 -->
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-test</artifactId>
        <scope>test</scope>                              <!-- 只在测试时用 -->
    </dependency>
    <!-- 学习者亲手补的：Web 场景 -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
</dependencies>
```

**starter 的本质**：按"场景"打包的依赖组合（本身常是个空壳聚合 pom，靠传递依赖拽来一串）：

| starter | 带来什么 |
|---------|---------|
| `spring-boot-starter` | Spring 核心 + 日志（logback）+ 自动配置 + snakeyaml |
| `spring-boot-starter-web` | 上面全部 + **内嵌 Tomcat** + Spring MVC + Jackson |
| `spring-boot-starter-test` | JUnit 5、Mockito、AssertJ、spring-test（`scope=test`） |

```xml
<build><plugins>
    <plugin>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-maven-plugin</artifactId>
    </plugin>
</plugins></build>
```

**repackage 插件**：把普通 jar 加工成**可执行 fat jar**（内嵌全部依赖 + Tomcat），才能 `java -jar` 直接跑（见 §8）。

### 2.3 验证依赖树

```powershell
mvn dependency:tree
```

读法：`+-`/`\-` 是兄弟节点、`|` 是父支线；**顶层 3 条是你声明的**，缩进的全部是传递依赖。`spring-boot-starter-web` 那支里的 `tomcat-embed-core`、`spring-webmvc`、`jackson-databind` 就是"Web 场景"的全部家当。

---

## 3. 启动类与自动配置

### 3.1 启动类逐行

```java
package io.github.belgnas.bookapi;                 // 包 = 目录，容器扫描的起点

@SpringBootApplication                             // 组合标签（见 3.2）
public class BookApiApplication {
    public static void main(String[] args) {       // JVM 入口
        SpringApplication.run(BookApiApplication.class, args);
    }                                              // 传自己 .class = 告诉 Spring 从哪个包扫起
}
```

`SpringApplication.run` 与迷你 IoC 的对照：

| 迷你 IoC（你手写的） | Spring Boot |
|--------------------|-------------|
| `new MiniIoC()` | `SpringApplication.run(...)` |
| `init(类名列表)` —— 手动传类名 | **组件扫描**：自动扫包找标签类 |
| `getBean("名字")` 手动取 | **依赖注入**：容器自动把依赖塞进字段 |
| `field.set()` 反射注入 | 同样的反射注入，全自动 |
| — | **自动配置** + 内嵌 Tomcat |

### 3.2 `@SpringBootApplication` 是什么

组合注解，最重要的两个成分：

| 成分 | 作用 |
|------|------|
| `@ComponentScan`（派生） | 从启动类所在包**向下**扫描 `@Component`/`@RestController`/`@Service` 等标签类，注册为 bean |
| `@EnableAutoConfiguration` | 按 **classpath 上有什么 jar** 决定自动装配什么：有 starter-web → 自动配 Tomcat + MVC；有数据源 → 自动配数据库 |

> **推论（易踩坑）**：启动类放错包，扫描范围就不对——放得太浅会把无关类扫进来，放得太深则自己的类扫不到。惯例：放在**根包**（`io.github.belgnas.bookapi`）。

### 3.3 启动日志逐行（实测）

```text
Starting BookApiApplication using Java 24 with PID 41912
```
启动类 + 运行时 JDK（`JAVA_HOME`）+ 进程号（常驻进程，终端不回提示符）。

```text
No active profile set, falling back to 1 default profile: "default"
```
环境档案（dev/test/prod），见 §7.3。

```text
Tomcat initialized with port 8080 (http)
```
**自动配置生效的实证**：你没配过任何服务器，因为 classpath 有 starter-web，它自动起了个 Tomcat 监听 8080。

```text
Root WebApplicationContext: initialization completed in 1009 ms
Started BookApiApplication in 2.103 seconds
```
`WebApplicationContext` = IoC 容器建好（≈ 迷你 IoC 的 `init()` 完成）；`Started` = 一切就绪可接请求。

---

## 4. IoC 容器与 Bean

### 4.1 从迷你 IoC 到真容器

你手写的 MiniIoC 已覆盖核心机制：**标签声明 → 反射创建 → Map 存放 → 按需注入**。Spring 的差别在规模与自动化：

| 机制 | MiniIoC | Spring |
|------|---------|--------|
| 注册方式 | 手传类名列表 | 包扫描 + 自动配置 + `@Bean` 方法 |
| 生命周期 | 无 | 单例默认 + 初始化/销毁回调 + 作用域 |
| 注入方式 | 字段反射注入 | 构造器（推荐）/ setter / 字段 |
| 失败行为 | 静默注入 null（你踩过） | **启动即报 `UnsatisfiedDependencyException`** |
| 作用域 | 天然单例 | singleton（默认）/ prototype / request / session |

> **重要对照**：你的 MiniIoC 找不到依赖时**静默塞 null**；Spring 直接**拒绝启动**并打印缺什么。这就是"fail fast"工程价值——配置错误在启动瞬间暴露，而不是等到深夜线上 NPE。

### 4.2 哪些类该进容器（bean 边界）

**该进**（贴标签）：有行为、要被注入或被容器管理的——Controller、Service、Mapper、配置类。
**不该进**（普通类）：纯数据载体——record、DTO、实体类。

> 实测踩坑（2026-09-14）：把 `@RestController` 贴到 record `Book` 上 → Spring 尝试调用 `Book(String,String,double)` 构造器创建 bean → 容器里没有 String/double bean → 启动失败 `required a bean of type 'java.lang.String'`。
> **教训：注解贴错类 = 数据类被当组件装配。** 遇到 `UnsatisfiedDependencyException` 三步排查：①谁被当 bean（看 `Error creating bean with name '...' defined in file [...]`）②缺什么类型 ③为什么会被当 bean（八成注解贴错地方）。

### 4.3 三种典型注解（演进预告）

| 注解 | 层 | 本质 |
|------|-----|------|
| `@RestController` | Web 层 | `@Component` + "返回值直接写响应体" |
| `@Service` | 业务层 | 就是 `@Component`，语义标记（分层可读性） |
| `@Autowired` | 注入点 | "这个字段/参数请容器填"（见 §4.5，**推荐构造器注入，单构造器可省略**） |

### 4.4 补缺：可变参数 `T...`（读框架签名必备）

启动类里那行其实已经用到它：

```java
public static void main(String[] args) { ... }           // 形参是数组
SpringApplication.run(BookApiApplication.class, args);   // 但 run 的签名是 String... args
```

`SpringApplication.run(Class<?>, String... args)` 里的 `String...` 就是**可变参数（varargs）**。

| 事实 | 说明 |
|------|------|
| 本质 | 就是**数组**。方法体内 `args` 的类型是 `String[]`，用 `args[0]`、`args.length` 都行 |
| 调用方特权 | 可以**散着传**：`run(X.class, "a", "b")`；也可以传 0 个：`run(X.class)`；也可以直接传数组：`run(X.class, args)` |
| 编译器的活 | 把散开的实参**自动打包成数组**（语法糖，运行时没有任何 `...`） |
| 硬性限制 | 必须是**最后一个参数**；一个方法最多一个 |
| 与 `String[]` 的区别 | **只在调用方**——`String...` 允许散着写，`String[]` 必须传数组 |

> **C++ 对比**：Java 的 `T...` 是**类型安全的**（编译器检查每个实参类型），更像 `std::initializer_list`，而不是 C 的 `printf(...)` 那种不检查类型的老式可变参数。
>
> **为什么要懂**：Spring / JDK 到处是这种签名（`String.format`、`List.of`、各种框架 API），读签名时不认识 `...` 会卡住。你前面 `List.of("UserService","OrderService")` 用的就是它。

#### 实操记录（2026-09-15）：亲手验证「`...` 就是数组」

学习者写了 `可变参数练习\VarargsDemo.java`（`printAll(String label, String... items)`），三种调用方式 + `javap -c` 反汇编。运行输出：

```text
零个参数：
items.length = 0
items.getClass().getName() = [Ljava.lang.String;
-----------------
三个参数：
items.length = 3
items.getClass().getName() = [Ljava.lang.String;
A
B
C
-----------------
传数组：
items.length = 4
...
```

**字节码里的五条铁证**（比运行输出更有说服力）：

| 观察点 | 字节码 | 说明 |
|--------|--------|------|
| 方法签名 | 声明 `String...`，但调用描述符是 `(Ljava/lang/String;[Ljava/lang/String;)V` | `...` 只存在于源码；运行时就是 `String[]` |
| 一个都不传 | `iconst_0` + `anewarray String` | 编译器现场造**长度 0 的数组**——所以永远不是 `null` |
| 散着传 3 个 | `iconst_3`→`anewarray`→`dup`/`iconst_i`/`ldc`/`aastore` ×3 | "打包成数组"是**编译期生成的代码**，不是运行时魔法 |
| 直接传数组 | 只有 `aload_1`（取已有引用），**没有 `anewarray`** | 传引用、**不复制**：方法内改 `items[i]` 会改到调用方的数组 |
| 方法体内 | `aload_1; arraylength` | `items` 就是数组，`.length` 直接用 |

**JVM 里数组的命名规则**：`[` + 元素类型描述符。所以 `String[]` 打印出来是 `[Ljava.lang.String;`——与 javap 里的 `[Ljava/lang/String;` 是同一个东西。

#### 顺带踩到的坑：`package` 与目录必须对应

练习文件里带了 `package 可变参数练习;`，于是在该目录下 `java VarargsDemo` 报：

```text
错误: 找不到或无法加载主类 VarargsDemo
原因: java.lang.NoClassDefFoundError: VarargsDemo (wrong name: 可变参数练习/VarargsDemo)
```

**`wrong name` 的含义**：JVM 找到了 class 文件，但文件里声明的全限定名与它按命令行参数推导出的名字对不上，于是拒绝加载。

规则：

```text
全限定类名   可变参数练习.VarargsDemo
      ↕ 必须一一对应（相对 classpath 根）
文件位置     <classpath根>\可变参数练习\VarargsDemo.class
```

两种修法：① 删掉 `package` 行（一次性练习推荐）；② 回到上级目录用全限定名跑 `java 可变参数练习.VarargsDemo`。

**这正是 Maven 目录约定的由来**：

```text
package io.github.belgnas.bookapi;          ← 源码声明
src/main/java/io/github/belgnas/bookapi/    ← 源码树按包名分层
target/classes/io/github/belgnas/bookapi/   ← 类文件树按包名分层，运行时以 target/classes 为 classpath 根
```

补充：`javac` **不加 `-d`** 时会把 class 放在**源文件旁边**，不管包名——所以才会出现"文件位置"与"声明的包"不一致的中间状态。

### 4.5 依赖注入（DI）：从 MiniIoC 到 Spring

#### 问题：数据不该由 Controller 自己造

`/book` 现在返回的数据是 Controller 里直接 `new Book(...)`。真实项目里数据来自**业务层（Service）**。如果 Controller 自己 `new BookService()`：

| 问题 | 后果 |
|------|------|
| 硬编码耦合 | 换实现（如换成从数据库读）必须改 Controller 源码 |
| 无法共享 | 每个 Controller 各 `new` 一份，状态/资源不共享 |
| 容器管不到 | 事务、AOP、监控这些"容器加持"全都用不上 |

#### 方案：两个都是 bean，容器负责牵线

```text
@BookService（贴 @Service）  →  容器创建它、管理它
@HelloController            →  声明"我需要一个 BookService"
        ↓
容器在创建 Controller 时，把 Service 实例塞进去   ← 这就是「依赖注入」
```

**这正是你亲手写过的 MiniIoC**：

```java
// 你写的 MiniIoC.injectDependencies() 核心几行
if (field.isAnnotationPresent(Inject.class)) {
    field.setAccessible(true);
    Object dependency = beans.get(field.getType().getName());  // 从容器按类型找
    field.set(bean, dependency);                                // 反射塞进字段
}
```

Spring 做的是同一件事，只是更完备：**支持构造器注入、类型更安全、找不到依赖时直接拒绝启动**（fail fast，而不是像 MiniIoC 那样静默塞 null）。

#### 两种注入方式

| 方式 | 写法 | 评价 |
|------|------|------|
| **字段注入** | `@Autowired private BookService bookService;` | 简单，但**不推荐**：字段不能 `final`、无法在单测里直接传假实现、依赖藏起来了 |
| **构造器注入**（推荐） | `private final BookService bookService;` + 构造器赋值 | ✅ 依赖**显式**（看构造器就知道它需要什么）、可 `final` 保证不被替换、**单测友好**（直接 new 传参） |

> 约定：**只有一个构造器时，`@Autowired` 可以省略**（Spring 4.3+ 自动识别）。多构造器才需要标。

#### 一个相关的语法点：泛型擦除（了解即可）

你可能会问：Spring 注入时怎么知道要哪个类型？——因为**你显式告诉它了**：字段声明里的 `BookService`、构造器参数的类型，都带着 `Class` 对象信息。

而泛型本身的类型参数**在运行时会被擦除**：`List<Book>` 和 `List<String>` 在 JVM 眼里都是 `List`。所以按类型注入"`List<Book>`"这种带泛型的依赖时，Spring 需要额外的手段（`ResolvableType`、`@Qualifier`）才能区分。**这一点在 Step 5 注入 `List<Book>` 时会真正遇到，现在知道"擦除存在"即可。**

#### 实操记录（2026-09-14）：构造器注入落地

学习者亲手完成：

- `BookService`（贴 `@Service`）：把"造数据"从 Controller 挪到 Service
- `HelloController`：`private final BookService bookService;` + 构造器赋值，`/book` 改为 `return bookService.getBook();`——**Controller 里的 `new` 彻底消失**

实测两种状态：

| 源码状态 | 启动结果 | 关键日志 |
|---------|---------|---------|
| 有 `@Service` | ✅ 启动成功，`/book` 返回同一份 JSON | `Started BookApiApplication in 1.893 seconds` |
| 注释掉 `@Service` | ❌ 启动失败（**这是预期结果**） | `Parameter 0 of constructor in HelloController required a bean of type 'BookService' that could not be found.` |

**为什么"启动就失败"恰恰是好事**：容器在**启动阶段**就发现依赖缺失并拒绝启动（fail fast），而不是等你发请求那一刻才 NPE。这是构造器注入相比字段注入最实在的优势之一。

**现场细节（读日志时很反直觉）**：失败那次，Tomcat 已经先起来了——

```text
Tomcat initialized with port 8080
... UnsatisfiedDependencyException ...
Stopping service [Tomcat]
```

原因在启动顺序：Spring Boot **先建 Web 服务器（`onRefresh`），再实例化单例 bean（`finishBeanFactoryInitialization`）**。所以"Tomcat 起来了"不等于"业务 bean 装配成功"，别被前几行日志迷惑。

---

## 5. Web 层：Controller 与请求分发

### 5.1 一个请求的完整旅程

```text
浏览器 GET http://localhost:8080/book
   ↓
Tomcat（门卫，监听 8080）
   ↓
DispatcherServlet（Spring MVC 前台总调度）
   ↓ 查启动时建好的映射表："GET /book" → 哪个方法？
   ↓
HelloController.getBook()            ← 反射调用（method.invoke 的自动化版）
   ↓ 返回 Book 对象
Jackson 序列化成 JSON                 ← @RestController 声明的行为
   ↓
HTTP 200 + JSON 响应体 → 浏览器显示
```

三个角色的分工（全部对应你已学的）：
- **注解 = 在登记表上签名**（`@GetMapping("/book")`）
- **DispatcherServlet = 查表的接待员**（启动时扫描所有 `@*Mapping` 建表）
- **反射调用 = 接待员干活**（和你 MiniIoC 的 `method.invoke` 同源）

### 5.2 `@RestController` vs `@Controller`

| 注解 | 返回值处理 | 用途 |
|------|-----------|------|
| `@RestController` | 直接写进响应体（配合 Jackson 转 JSON） | **REST API（本项目）** |
| `@Controller` | 当作视图名，去找模板页面 | 传统服务端渲染 |

### 5.3 常用映射注解

| 注解 | 对应 HTTP 方法 |
|------|---------------|
| `@GetMapping` | GET（查） |
| `@PostMapping` | POST（增） |
| `@PutMapping` | PUT（改） |
| `@DeleteMapping` | DELETE（删） |

> 同一路径+方法重复登记 → 启动报 `Ambiguous mapping`（登记表一键不允许二值）。
> 查无登记 → 运行期 Whitelabel 404（`No explicit mapping for /error` 是兜底页，本身也是个映射）。

---

## 6. 数据返回：JSON 与 record

### 6.1 record：Java 21 的数据类

```java
public record Book(String title, String author, double price) {}
```

一行 = 私有 final 字段 + 全参构造 + 访问器（`title()` 不是 `getTitle()`）+ `equals`/`hashCode`/`toString`。**不可变**（无 setter）——对"一条传输中的数据"正合适。

### 6.2 对象 → JSON 的规则

`@RestController` 方法返回对象时，Jackson 自动序列化：

| Java | JSON |
|------|------|
| `Book("三体","刘慈欣",45.0)` | `{"title":"三体","author":"刘慈欣","price":45.0}` |
| 字段名 | 直接成为 JSON 键名（改字段名 → JSON 键跟着变） |
| `double` | 数字 |
| 嵌套对象 / List | `{}` / `[]` |

> 注意 Spring Boot 4 用的是 **Jackson 3**（`tools.jackson.core` 坐标），注解兼容 Jackson 2 的常用集（`@JsonProperty` 等改名需求后面遇到再讲）。

---

## 7. 配置文件 application.properties

### 7.1 它是什么

`src\main\resources\application.properties`，Spring Boot 的**集中配置点**。目前只有一行：

```properties
spring.application.name=book-api
```

键名是点分层级（`spring.application.name`），由框架按前缀归类。**改配置和改代码一样，要重启生效**。

### 7.2 常用键（后续步骤会逐个用到）

| 键 | 作用 | 默认 |
|----|------|------|
| `server.port` | HTTP 端口 | 8080 |
| `spring.datasource.url/username/password` | 数据库连接 | 无（Step 4 配） |
| `spring.application.name` | 应用名（日志/监控用） | — |

### 7.3 profile：一套代码多套配置

`application-dev.properties` / `application-prod.properties` 分环境覆盖；启动时 `spring.profiles.active=dev` 指定。日志里那句 `No active profile set, falling back to "default"` 说的就是它。

---

## 8. 运行与打包方式

| 方式 | 命令 | 场景 |
|------|------|------|
| 开发期热跑 | `mvn spring-boot:run` | 日常开发（Ctrl+C 停） |
| 可执行 jar | `mvn clean package` → `java -jar target\book-api-0.0.1-SNAPSHOT.jar` | 部署/交付 |
| IDE 运行 | IDEA 点启动类绿三角 | 日常开发（跳过 Maven 启动开销） |

**fat jar 的结构**（spring-boot-maven-plugin 加工后）：你的 class + 全部依赖 jar + 内嵌 Tomcat + 启动加载器（`spring-boot-loader`）。

> 注意：`spring-boot:run` 与 `java -jar` 都改完代码要**重启**；`target/` 里的产物用 `mvn clean` 清。

---

## 9. 常见坑与排错

| 症状 | 原因 | 解法 |
|------|------|------|
| `UnsatisfiedDependencyException ... required a bean of type 'X'` | 某类被注解误标为组件，容器试图装配它 | §4.2 三步排查法；数据类别贴组件注解 |
| `Ambiguous mapping` | 两个方法同路径同 HTTP 方法 | 改路径之一 |
| Whitelabel 404 | 路径没登记 / 类不在扫描范围内 | 检查 `@GetMapping` 路径拼写；类必须在启动类所在包之下 |
| 端口占用 `Port 8080 was already in use` | 上个进程没停 | Ctrl+C 停旧进程；或 `server.port` 换端口 |
| `UnsupportedClassVersionError` | 运行 JDK 低于字节码版本 | 检查 `JAVA_HOME` 与 `<java.version>` |
| 404 但代码看着对 | **改完没重启** | 重启（映射表是启动时建的） |
| `Nothing to compile - all classes are up to date`，但行为却和源码不符 | **IDE 与 Maven 共用 `target\classes`**：IDE 的自动构建先写了 class，Maven 一比时间戳就认为"无需重编"，于是跑的是 IDE 写的那份 | 看 `target\classes` 下对应 class 的修改时间；要绝对可靠就 `mvn clean compile`（先清再编） |
| 响应中文乱码 | 响应编码问题 | `server.servlet.encoding` 相关配置（用到再展开） |
| `java Xxx` 报 `NoClassDefFoundError ... (wrong name: pkg/Xxx)` | 源码有 `package` 声明，但运行时用的类名/目录与包名不匹配 | 删掉 `package`（一次性脚本）；或从 classpath 根用**全限定名**运行（§4.4） |

---

## 10. 速查表

### 10.1 注解速查

| 注解 | 贴在哪 | 作用 | 章节 |
|------|-------|------|------|
| `@SpringBootApplication` | 启动类 | 组合：组件扫描 + 自动配置 | §3.2 |
| `@RestController` | 控制器类 | `@Component` + 返回值直接写响应体（JSON） | §5.2 |
| `@Controller` | 控制器类 | 返回值当视图名（传统页面渲染） | §5.2 |
| `@GetMapping` | 方法 | 映射 GET 请求 | §5.3 |
| `@PostMapping` | 方法 | 映射 POST 请求（增） | §5.3 |
| `@PutMapping` | 方法 | 映射 PUT 请求（改） | §5.3 |
| `@DeleteMapping` | 方法 | 映射 DELETE 请求（删） | §5.3 |
| `@Component` | 任意类 | 交给容器管理（最基础的组件标签） | §4.3 |
| `@Service` | 业务层类 | 语义化的 `@Component` | §4.3 |
| `@Autowired` | 字段/构造器 | 请容器注入依赖（单构造器可省） | §4.5 |

**判断口诀**：**有行为的进容器（贴组件注解），纯数据的别贴**（record / DTO / 实体）——今天的 `Book` 报错就是贴错了。

### 10.2 命令速查

| 命令 | 用途 |
|------|------|
| `mvn spring-boot:run` | 开发期启动（`Ctrl+C` 停） |
| `mvn clean package` | 打成可执行 fat jar |
| `java -jar target\book-api-0.0.1-SNAPSHOT.jar` | 运行 fat jar |
| `mvn dependency:tree` | 看依赖瀑布（排查冲突 / 看 starter 带了什么） |
| `mvn clean` | 清 `target/` |

> ⚠️ PowerShell 专属坑：`-D属性=值` 这类参数**必须整体加引号**，否则带点的参数会被拆开（详见 `Maven详解.md`）。

### 10.3 启动日志速读

| 日志片段 | 含义 |
|---------|------|
| `Starting XxxApplication using Java 24` | 启动类 + 运行 JDK（来自 `JAVA_HOME`） |
| `No active profile set, falling back to "default"` | 没指定 profile，用默认档 |
| `Tomcat initialized with port 8080` | **自动配置生效**：starter-web 带来了内嵌 Tomcat |
| `Root WebApplicationContext: initialization completed` | IoC 容器建好了 |
| `Started XxxApplication in N seconds` | ✅ 启动成功，可以接请求 |
| `APPLICATION FAILED TO START` | ❌ 启动失败，往下看 `Description` / `Action` |

### 10.4 常用配置键

| 键 | 作用 | 默认 |
|----|------|------|
| `server.port` | HTTP 端口 | 8080 |
| `spring.application.name` | 应用名（日志/监控显示） | — |
| `spring.profiles.active` | 激活哪个环境档 | 无 |
| `spring.datasource.url/username/password` | 数据库连接（Step 4） | 无 |

### 10.5 本项目当前接口

| 方法 | 路径 | 返回 |
|------|------|------|
| GET | `/` | `book-api is running`（纯文本） |
| GET | `/hello` | `Hello World`（纯文本） |
| GET | `/book` | `{"title":"三体","author":"刘慈欣","price":45.0}`（JSON） |

---

## 11. 延伸学习

### 11.1 官方文档（第一手资料，优先级最高）

| 资源 | 地址 | 用途 |
|------|------|------|
| Spring Boot 官方参考文档 | https://docs.spring.io/spring-boot/ | 查配置项、 starter 列表、版本升级说明 |
| Spring Boot API 文档（Javadoc） | https://docs.spring.io/spring-boot/api/ | 查某个注解/类到底能写哪些属性 |
| Spring Framework 参考文档 | https://docs.spring.io/spring-framework/reference/ | IoC 容器、AOP、Web MVC 的**原理**权威来源 |
| Spring Initializr | https://start.spring.io | 重新生成/对比项目骨架 |
| Spring Guides（动手教程） | https://spring.io/guides | 官方分步小教程（如 "Building a RESTful Web Service"） |
| Maven 官方文档 | https://maven.apache.org/guides/ | pom 元素、生命周期、settings 的权威定义 |

> **查文档的正确姿势**：报错/记不清时，先查 **API 文档**确认方法签名和注解属性，再看**参考文档**理解机制。搜索引擎结果（尤其博客）版本常常过时——**认版本号**（本文档基于 Spring Boot 4.0.8）。

### 11.2 本项目相关的配套文档

| 文档 | 关系 |
|------|------|
| `Maven详解.md` | 前置：pom / 坐标 / 生命周期 / 父 pom / 镜像 |
| `Java反射与注解详解.md` | 前置：注解 + 反射 + 迷你 IoC（理解 Spring 容器的钥匙） |
| `Java常用核心类详解.md` | 前置：集合 / 泛型 / Stream / Optional |
| `学习进度.md` | 跨会话进度与踩坑记录 |

### 11.3 后续章节预告（随教学推进补全）

| 主题 | 对应 Roadmap |
|------|-------------|
| 依赖注入的三种方式（构造器/Setter/字段）实操 | Step 3 后半 |
| 分层架构（Controller / Service / Mapper） | Step 5 |
| MyBatis-Plus 与 MySQL | Step 4–5 |
| 统一返回结果 + 统一异常处理（`@ControllerAdvice`、AOP） | Step 7 |
| 日志配置（logback） | Step 8 |
| 参数校验（`@Valid`）、拦截器 / 过滤器 | 用到再补 |

---

*（本文档随教学推进持续补全。）*
