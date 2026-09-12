# Java 反射与注解详解

> 本文档面向**有 C/C++ 基础、Java 语法已掌握**的学习者，系统讲解反射与注解机制。
> 这是理解 Spring Boot（IoC、依赖注入、注解驱动）的**必备前置知识**。
> 前置：见《Java语言基础详解.md》《Java面向对象详解.md》《Java常用核心类详解.md》。
>
> **为什么要学反射和注解**：Spring、MyBatis 等框架广泛使用注解与反射机制。
> 开发者使用 `@RestController`、`@Autowired`、`@Service` 等注解描述程序结构，框架在运行时读取相关元数据，进而发现类、创建对象和完成依赖注入。
> 掌握这两个机制，有助于理解注解驱动框架的工作原理，而不只是记忆注解的用法。

## 目录

1. [反射（Reflection）：运行时操作类](#1-反射reflection运行时操作类)
   - 1.1 [为什么需要反射](#11-为什么需要反射)
   - 1.2 [Class 对象：类的"说明书"](#12-class-对象类的说明书)
   - 1.3 [用反射创建对象（Constructor）](#13-用反射创建对象constructor)
   - 1.4 [用反射读写字段（Field）](#14-用反射读写字段field)
   - 1.5 [用反射调用方法（Method）](#15-用反射调用方法method)
   - 1.6 [引号 vs 无引号：反射代码的关键规则](#16-引号-vs-无引号反射代码的关键规则)
   - 1.7 [反射 vs 直接调用：什么时候使用反射](#17-反射-vs-直接调用什么时候使用反射)
2. [注解（Annotation）：给代码贴标签](#2-注解annotation给代码贴标签)
   - 2.1 [注解不是普通注释，而是结构化信息](#21-注解不是普通注释而是结构化信息)
   - 2.2 [Spring 如何读标签并做事](#22-spring-如何读标签并做事)
   - 2.3 [注解为什么可以有参数](#23-注解为什么可以有参数)
   - 2.4 [`@Deprecated`：标记程序元素已经过时](#24-deprecated标记程序元素已经过时)
   - 2.5 [`@SuppressWarnings`：压制指定的编译警告](#25-suppresswarnings压制指定的编译警告)
   - 2.6 [注解是谁写的？能自己写吗？](#26-注解是谁写的能自己写吗)
   - 2.7 [元注解 `@Target`：规定注解能贴在哪里](#27-元注解-target规定注解能贴在哪里)
   - 2.8 [元注解 `@Retention`：规定注解保存到什么时候](#28-元注解-retention规定注解保存到什么时候)
   - 2.9 [注解元素：必填值、默认值与合法类型](#29-注解元素必填值默认值与合法类型)
   - 2.10 [元注解 `@Documented`：让注解进入 API 文档](#210-元注解-documented让注解进入-api-文档)
   - 2.11 [元注解 `@Inherited`：让类注解沿父类链生效](#211-元注解-inherited让类注解沿父类链生效)
   - 2.12 [元注解 `@Repeatable`：允许重复使用同类注解](#212-元注解-repeatable允许重复使用同类注解)
3. [反射 + 注解：手写迷你 IoC 容器](#3-反射--注解手写迷你-ioc-容器)
   - 3.1 [先弄懂两个词：IoC 与 DI](#31-先弄懂两个词ioc-与-di)
   - 3.2 [迷你容器的蓝图](#32-迷你容器的蓝图)
   - 3.3 [第一步：定义两个注解](#33-第一步定义两个注解)
   - 3.4 [第二步：编写两个业务类](#34-第二步编写两个业务类)
   - 3.5 [第三步：容器本体](#35-第三步容器本体)
   - 3.6 [三个容易想错的点](#36-三个容易想错的点)
   - 3.7 [bean 是实例引用，不是类模板副本](#37-bean-是实例引用不是类模板副本)
   - 3.8 [实际运行](#38-实际运行)

---

## 1. 反射（Reflection）：运行时操作类

### 1.1 为什么需要反射

#### 问题场景：框架怎么处理"它不认识的类"？

Spring 框架发布时，不可能预先知道后来由项目开发者编写的 `BookController` 类：

```java
public class BookController {
    public void list() { System.out.println("查询图书列表"); }
}
```

Spring 需要创建这个对象并调用它的方法。但编译 Spring 框架时，项目中的 `BookController` 尚不存在，因此框架源码不能直接引用这个类。

Spring 的源码里能写出这行吗？

```java
BookController c = new BookController();   // ❌ Spring 写不出来！
c.list();                                  // ❌ 编译都过不了
```

**写不出来。** 因为编译 Spring 的时候，`BookController` 根本不存在，编译器都不认识这个类名。

#### 解决方案：反射——用"文本名字"操作类

Spring 只能在应用运行时，根据扫描得到的字符串 `"com.example.BookController"`（来源可能是包扫描、配置或注解元数据）进行后续操作：

```java
// 1. 用字符串找到这个类
Class<?> clazz = Class.forName("com.example.BookController");

// 2. 用反射创建对象
Object controller = clazz.getDeclaredConstructor().newInstance();

// 3. 用反射找到 list 方法
Method listMethod = clazz.getDeclaredMethod("list");

// 4. 用反射调用这个方法
listMethod.invoke(controller);   // 输出：查询图书列表
```

**反射的核心价值之一，是让程序能够在运行时检查并操作编译期未直接引用的类型。**

#### 生活类比

- **直接调用**（正常业务代码）：调用方在编译期已经知道类名和方法名，可以直接创建对象和调用方法。
- **反射调用**（处理运行时才确定的类型）：调用方先在运行时获得类名等元数据，再查找类、构造器和方法。步骤更多，但能够处理编译期未知的类型。

---

### 1.2 Class 对象：类的"说明书"

Java 里，**每个类在运行时都有一个对应的 `Class` 对象**，记录这个类的所有信息：

- 类名、包名
- 有哪些构造方法、字段、方法
- 父类、接口

把 `Class` 对象想象成**一本说明书**：

> `Book.class` = Book 这个类的说明书，记录了 Book 有哪些字段（title / price）、有哪些方法（getTitle / setTitle）、构造方法是什么样。

有了说明书，反射才知道怎么"造对象"、"调方法"。

#### 获取 Class 对象的三种方式

```java
// 方式 1：类名.class（编译期就确定）
Class<Book> c1 = Book.class;

// 方式 2：对象.getClass()（运行时从对象反推）
Book book = new Book();
Class<? extends Book> c2 = book.getClass();

// 方式 3：Class.forName("完整类名")（用字符串查找，框架常用）
Class<?> c3 = Class.forName("com.example.Book");

// 三者拿到的是同一个 Class 对象
System.out.println(c1 == c2);   // true
System.out.println(c2 == c3);   // true
```

| 方式 | 使用场景 | 是否需要类已加载 |
|------|---------|:---:|
| `Book.class` | **编译期**已知类名（普通直接引用场景） | 是 |
| `obj.getClass()` | 已有对象，要反推它的类型 | 是（对象都在了） |
| `Class.forName("...")` | **运行时**才知道类名（字符串）<br>**框架的核心手段** | 否（动态加载） |

> **第三种是框架的关键**：Spring 从配置文件/注解拿到类全名（字符串），用 `Class.forName` 动态加载，然后用反射操作它。

---

### 1.3 用反射创建对象（Constructor）

#### 为什么需要反射创建对象

正常情况下创建对象：

```java
Book book = new Book("Java核心", 99.0);   // 直接 new
```

但框架写代码时**不知道 Book 是什么**，只能拿着类名字符串：

```java
Class<?> clazz = Class.forName("com.example.Book");
// 现在要创建一个 Book 对象——怎么办？用反射
```

#### 核心类：`Constructor`（构造器类）

`java.lang.reflect.Constructor` 代表一个构造方法，用它来"造对象"。

```java
import java.lang.reflect.Constructor;

// 1. 获取构造方法
Constructor<?> constructor = clazz.getDeclaredConstructor(String.class, double.class);
// 意思：找到参数是 (String, double) 的那个构造方法

// 2. 如果构造方法是 private，需要"开锁"
constructor.setAccessible(true);

// 3. 用这个构造方法创建对象
Object book = constructor.newInstance("Java核心", 99.0);
System.out.println(book);   // Book{title='Java核心', price=99.0}
```

#### 生活类比

> Class 对象 = 汽车使用手册，记录了这辆车怎么启动（构造方法）。
>
> `Constructor` = 手册里"启动步骤"那一页。
>
> `constructor.newInstance(...)` = 照着这一页的步骤，真的启动车（造对象）。

#### 获取构造方法的两种 API

| 方法 | 作用 | 能拿到什么 |
|------|------|-----------|
| `getConstructor(参数类型...)` | 获取 **public** 构造方法 | 只能拿 public 的 |
| `getDeclaredConstructor(参数类型...)` | 获取**任意**构造方法（包括 private） | 全都能拿，但 private 要先 `setAccessible(true)` |

> 类比：`getConstructor` = 只能进"前门"（public）；`getDeclaredConstructor` = 能进所有门，但锁着的门（private）要先开锁。

#### 为什么构造方法也能是 private？框架怎么调？

```java
public class Book {
    private String title;

    private Book(String title) {   // 私有构造方法（单例模式常见）
        this.title = title;
    }
}
```

外部类写 `new Book("x")` **编译报错**（private 不可见）。

但框架用反射：

```java
Constructor<?> c = Book.class.getDeclaredConstructor(String.class);
c.setAccessible(true);   // 强行开锁
Object book = c.newInstance("偷偷创建");   // ✅ 成功创建
```

> **封装在框架面前是名义上的**——对**应用自己的类**（classpath 上的类）而言，只要有反射 + `setAccessible(true)`，private 成员都能被访问。
>
> ⚠️ **但这个结论有边界，而 JDK 9 之后正好踩在边界上**：模块系统引入后，JDK 内部模块（`java.base` 等）的私有成员默认**不对外打开**，反射会直接抛异常：

```java
Field f = String.class.getDeclaredField("value");
f.setAccessible(true);
// JDK 24 实测：java.lang.reflect.InaccessibleObjectException:
//   module java.base does not "opens java.lang" to unnamed module
```

| 反射目标 | JDK 24 实测结果 |
|---|---|
| 自己写的类（classpath，未命名模块）的 private 字段 | ✅ 可读写（本文所有示例都属于这一类） |
| JDK 内部私有成员（`String.value`、`ArrayList.elementData` 等） | ❌ `InaccessibleObjectException` |

> 真要访问，需要启动参数 `--add-opens java.base/java.lang=ALL-UNNAMED` 显式"开门"——但正确做法是不要依赖 JDK 的内部实现，因为内部结构不是 API。
>
> 另外注意：JDK 24 已经**移除** `SecurityManager`（JEP 486），那套"安全管理器"机制没了，但**模块强封装依然生效**——这两件事容易被混为一谈。
>
> 所以更准确的说法是：**private 挡不住反射，但模块边界能。**

---

### 1.4 用反射读写字段（Field）

#### 核心类：`Field`（字段类）

`java.lang.reflect.Field` 代表一个字段（成员变量）。

```java
import java.lang.reflect.Field;

Book book = new Book();

// 1. 获取 title 字段
Field titleField = Book.class.getDeclaredField("title");

// 2. 如果字段是 private，需要开锁
titleField.setAccessible(true);

// 3. 读取字段值
Object value = titleField.get(book);
System.out.println(value);   // null（默认值）

// 4. 写入字段值
titleField.set(book, "反射写入的书名");
System.out.println(book.getTitle());   // "反射写入的书名"
```

#### 生活类比

> `Field` = 储物柜的"柜门"。
>
> `titleField.get(book)` = 打开 book 这个柜子的 title 格子，看里面放了什么。
>
> `titleField.set(book, "新值")` = 往格子里塞一个新东西。
>
> `setAccessible(true)` = 撬锁（即使柜门原本锁着，也能绕过访问检查将其打开）。

#### getDeclaredField vs getField

| 方法 | 作用 |
|------|------|
| `getField("字段名")` | 只能拿 **public** 字段 |
| `getDeclaredField("字段名")` | 能拿**所有字段**（包括 private），但 private 要先 `setAccessible(true)` |

> 规律：带 `Declared` 的能拿所有成员，不带的只能拿 public 的。Constructor / Method 同理。

---

### 1.5 用反射调用方法（Method）

#### 核心类：`Method`（方法类）

`java.lang.reflect.Method` 代表一个方法。

```java
import java.lang.reflect.Method;

Book book = new Book();

// 1. 获取 setTitle 方法（参数类型是 String）
Method setTitle = Book.class.getDeclaredMethod("setTitle", String.class);

// 2. 如果方法是 private，需要开锁
setTitle.setAccessible(true);

// 3. 调用这个方法：invoke(在哪个对象上调, 传入的参数...)
setTitle.invoke(book, "Java核心");
// 等同于：book.setTitle("Java核心");

System.out.println(book.getTitle());   // "Java核心"
```

#### 生活类比

> `Method` = 储物柜上的"按钮"（比如"打开柜门"按钮）。
>
> `getDeclaredMethod("setTitle", String.class)` = 找到标着"setTitle"的那个按钮，并且确认它接受 String 类型的输入。
>
> `setTitle.invoke(book, "Java核心")` = 按下 book 这个柜子上的 setTitle 按钮，传入"Java核心"这个参数。

#### invoke 的两个参数

```java
method.invoke(对象, 参数1, 参数2, ...);
```

- **第一个参数**：在**哪个对象**上调这个方法（相当于 C++ 的 `this` 指针）。
- **后续参数**：传给方法的**实参**。

```java
Method setTitle = Book.class.getDeclaredMethod("setTitle", String.class);
setTitle.invoke(book, "Java核心");
// 相当于：book.setTitle("Java核心");
```

#### 为什么 getDeclaredMethod 要传参数类型？

因为 Java 支持**方法重载**——同一个名字可以有多个方法：

```java
public void setTitle(String title) { }
public void setTitle(String title, String subtitle) { }
```

因此，反射查找方法时需要同时提供方法名和参数类型，才能唯一确定目标方法：

```java
Method m1 = clazz.getDeclaredMethod("setTitle", String.class);          // 一个参数的
Method m2 = clazz.getDeclaredMethod("setTitle", String.class, String.class);  // 两个参数的
```

> 类比：餐厅里只说“炒饭”可能不足以确定具体菜品，还需要说明“蛋炒饭”或“肉炒饭”。同理，方法名相同时，需要用参数类型区分不同重载。

---

### 1.6 引号 vs 无引号：反射代码的关键规则

反射代码里会看到**带双引号**和**不带引号**两种写法混在一起，初学者容易混淆。核心规则：

### 核心规则：引号 = 文本，无引号 = 标识符

| 写法 | 含义 | 编译器怎么处理 |
|------|------|---------------|
| `"getPrice"` | 一段**字符串文本** | 当成"数据"，不去理解它的含义 |
| `getPrice` | **标识符**（变量名/类名/方法名） | 当成"符号"，去查它指向谁；查不到就报错 |

#### 生活类比

> - 带引号的 `"张三"` = 我在纸上**写下"张三"这三个字**（一段文字，谁看了都只是字）。
> - 不带引号的 `张三` = 我喊的那个**真人张三**（编译器得真的找到这个人，找不到就报错）。

#### 反射代码实例

```java
Class<?> c = Class.forName("com.example.Book");   // ← "..." 字符串
Method m = c.getDeclaredMethod("setTitle", String.class);  // ← "setTitle" 字符串 + String.class 类型
m.invoke(book, "Java核心");                       // ← book 变量 + "Java核心" 字符串
```

| 写法 | 带不带引号 | 它是什么 |
|------|:---:|------|
| `"com.example.Book"` | 带 | 类的全名，一段**文本**（反射照着它找类） |
| `"setTitle"` | 带 | 方法名，一段**文本**（反射照着它找方法） |
| `"Java核心"` | 带 | 传给方法的实参，恰好是个**字符串** |
| `String.class` | 不带 | **类型对象**（String 这个类的"说明书"） |
| `book` | 不带 | **变量**（指向那个对象） |

#### 为什么反射要用"文本名字"？

**因为反射就是用来操作"编译期不认识的类"的。**

- 框架编译时，不知道以后由应用项目定义的 `BookController`，因此不能在框架源码中直接引用该标识符。
- 框架可以在应用运行时获得类的全限定名字符串，例如 `"com.example.BookController"`，再通过反射查找并操作对应类型。

如果省略双引号，写成：

```java
Method m = c.getDeclaredMethod(setTitle, String.class);   // 不带引号
```

编译器会去找"有没有一个叫 `setTitle` 的**变量**"：

- **找不到** → 报错：`cannot find symbol - variable setTitle`
- **找到了但类型不对**（比如 `int setTitle = 100;`）→ 报错：`incompatible types: int cannot be converted to String`
- **找到了且是 String**（比如 `String setTitle = "setTitle";`）→ ✅ 编译通过，等同于传 `"setTitle"`

#### 一句话总结

> **反射的特点，就是把原本的"代码符号"（方法名、类名）降级成"文本字符串"来处理**——这正是它能操作"编译期不认识的类"的原因。

---

### 1.7 反射 vs 直接调用：什么时候使用反射

#### 编译期已知目标：优先直接调用

如果类名和方法名在编译期已经确定，应优先使用普通 Java 语法：

```java
Book book = new Book("Java核心", 99.0);
book.setTitle("改名");
```

直接调用具有明显优势：

- 代码简洁，可读性强；
- 编译器能够检查类型和方法签名；
- IDE 可以安全地补全和重构；
- 通常比反射调用开销更低。

用反射完成同一操作需要更多步骤：

```java
Class<?> clazz = Class.forName("com.example.Book");
Constructor<?> constructor =
        clazz.getDeclaredConstructor(String.class, double.class);
Object book = constructor.newInstance("Java核心", 99.0);

Method setTitle = clazz.getDeclaredMethod("setTitle", String.class);
setTitle.invoke(book, "改名");
```

因此，反射不应作为普通方法调用的替代品。

#### 运行时才能确定目标：使用反射

当程序在编译期无法确定具体类型或成员，而相关信息要到运行时才能从配置、注解、插件或扫描结果中获得时，反射就有了必要性。

常见场景包括：

- Spring 等框架扫描并创建项目中的组件；
- Jackson 根据对象结构完成 JSON 序列化和反序列化；
- JUnit 发现并执行测试方法；
- 插件系统根据配置动态加载实现类；
- 通用开发工具检查类的结构。

以 Spring 为例，框架编译时无法直接引用以后由项目定义的 `BookController`，只能在应用启动时获得类的元数据，再创建对象：

```java
Class<?> clazz = Class.forName("com.example.BookController");
Object controller = clazz.getDeclaredConstructor().newInstance();
```

使用原则可以概括为：

> **编译期已知具体类型和成员时，优先直接调用；运行时才获得类型或成员信息时，考虑使用反射。**

#### 反射与代理的区别

反射和代理都引入了间接调用，但解决的问题不同：

- **反射（Reflection）**：在运行时检查类型信息，并动态创建对象、读写字段或调用方法；
- **代理（Proxy）**：在调用目标对象前后加入转发、日志、事务、权限检查等附加逻辑。

二者可以配合使用。例如，Java 动态代理最终可以通过反射调用目标对象的方法；Spring AOP 也会根据场景使用代理机制实现方法拦截。

---

## 2. 注解（Annotation）：给代码贴标签

### 2.1 注解不是普通注释，而是结构化信息

先区分两个容易混淆的概念：

```java
// 这是普通注释，只写给人看，编译器不会拿它指导程序行为

@Override   // 这是注解，能被编译器识别和检查
public void speak() { }
```

- **普通注释（comment）**：写给人看；编译器基本忽略。
- **注解（annotation）**：写给编译器、开发工具或运行中的框架读取的**结构化信息**。

所以，不能笼统地说“注解就是给编译器看的注释”。更准确的说法是：

> **注解是贴在代码上的机器可读标签；由谁读取，取决于这个注解的设计目的。**

#### 同一个标签系统，可以有不同的“读标签者”

| 注解 | 谁读取 | 读取后做什么 |
|------|--------|--------------|
| `@Override` | Java 编译器 | 检查方法是否真的重写了父类方法 |
| `@Deprecated` | 编译器、IDE 等开发工具 | 在使用过时程序元素时给出警告 |
| `@SuppressWarnings` | Java 编译器 | 不显示指定类别的编译警告 |
| `@Service` | Spring 框架 | 识别业务类，创建对象并交给 IoC 容器管理 |
| `@Autowired` | Spring 框架 | 找到需要的对象并注入到标记位置 |

#### 为什么说“注解本身不做事”？

书上的“仅限馆内阅读”标签不会自己阻止读者把书带出去。真正执行规则的是看到标签的管理员。

同理，注解只保存标签信息：

```java
@Override
public void speak() { }
```

`@Override` 自己不会执行检查。真正检查的是 Java 编译器：

1. 编译器看到 `@Override`；
2. 查找父类或接口中有没有相同方法；
3. 找到则编译通过；
4. 找不到则编译报错。

即使不写 `@Override`，只要方法签名正确，Java 的重写仍然成立。它的作用是让编译器帮助发现拼错方法名、写错参数等问题。

### 2.2 Spring 如何“读标签并做事”

以 `@Service` 为例：

```java
@Service
public class BookService { }
```

可以把 Spring 启动时的核心过程暂时理解为：

1. Spring 扫描指定包中的类；
2. 得到每个类对应的 `Class` 对象；
3. 通过反射询问：“这个类有没有 `@Service` 标签？”；
4. 如果有，就通过反射调用构造方法创建对象；
5. 把对象保存到 IoC 容器中，供其他类使用。

概念化的简化代码如下：

```java
Class<?> clazz = BookService.class;

if (clazz.isAnnotationPresent(Service.class)) {
    Object bean = clazz.getDeclaredConstructor().newInstance();
    // 把 bean 保存进 IoC 容器
}
```

这里有一个重要分工：

- Spring **不预先认识应用项目以后定义的 `BookService`**；
- Spring **认识自身定义的 `@Service` 标签**；
- 因此框架无须预先引用每一个业务类，只需在应用启动时查找自己认识的标签。

两者的分工是：开发者负责声明注解，Spring 负责读取注解并执行相应规则。

### 2.3 注解为什么可以有参数

标签不仅可以表示“有或没有”，还可以携带额外信息。

例如快递包裹上的标签不只是写“易碎品”，还可能记录：

- 易碎等级：高；
- 处理方式：轻拿轻放；
- 负责人：张三。

注解参数就是标签中携带的这些**配置数据**：

```java
@SuppressWarnings("unchecked")
```

这里：

- `@SuppressWarnings` 表示“压制编译警告”；
- `"unchecked"` 进一步告诉编译器：只压制 **unchecked（未经检查）** 这一类警告。

不同注解需要的信息不同：

```java
@Override                         // 不需要参数：检查重写即可
@SuppressWarnings("unchecked")   // 需要参数：说明压制哪类警告
@RequestMapping("/books")        // 需要参数：说明对应哪个请求路径
```

因此，**参数不是为了让注解自己执行代码，而是给读取注解的人提供更具体的处理依据。**

### 2.4 `@Deprecated`：标记程序元素已经过时

```java
public class SearchUtil {
    @Deprecated
    public static void oldSearch() {
        System.out.println("旧版搜索方式");
    }
}
```

调用它仍然可以编译和运行：

```java
SearchUtil.oldSearch();   // 可以运行，但编译器或 IDE 会给出“已过时”警告
```

`@Deprecated` 的意思不是“禁止使用”，而是：

> 这个类、方法或字段仍被保留以兼容旧代码，但不推荐新代码继续使用，将来可能删除，请改用新版 API。

它由 JDK 提供，主要由编译器和 IDE 读取。

### 2.5 `@SuppressWarnings`：压制指定的编译警告

泛型代码中可能出现“未经检查的类型转换”警告：

```java
List rawList = new ArrayList();
List<String> names = rawList;   // unchecked conversion 警告
```

如果开发者已经确认风险可控，可以写：

```java
@SuppressWarnings("unchecked")
public void loadNames() {
    List rawList = new ArrayList();
    List<String> names = rawList;
}
```

它表示：编译这个方法时，不显示 `unchecked` 类别的警告。

必须注意：

- 它只**隐藏警告提示**，不会修复代码中的问题；
- 它不能隐藏编译错误；
- 它不能阻止 `NullPointerException` 等运行时异常；
- 应尽量缩小使用范围，不要为了“界面干净”而随意压制警告。

### 2.6 注解是谁写的？能自己写吗？

注解来源通常分为三类：

1. **JDK 编写**：`@Override`、`@Deprecated`、`@SuppressWarnings`；
2. **框架编写**：Spring 的 `@Service`、`@Autowired`、`@RestController`；
3. **开发者自定义**：应用或框架开发者也可以定义新的注解。

一个最简单的自定义注解：

```java
public @interface Important {
    String reason();
}
```

逐部分理解：

- `public`：其他类可以使用它；
- `@interface`：Java 专门用于“定义注解类型”的语法，不是普通接口；
- `Important`：注解名字，使用时写成 `@Important`；
- `String reason()`：定义一个名为 `reason`、类型为 `String` 的注解参数。

使用它：

```java
@Important(reason = "涉及用户数据")
public void deleteUser() { }
```

但是，仅仅贴上这个自定义标签，程序**不会自动发生任何变化**。还必须编写一个“读标签的人”：通过反射找到 `@Important`，读取 `reason`，再执行权限检查、日志记录等规则。

自定义注解还涉及两个关键问题：

- 允许贴在类、方法还是字段上？
- 只保留到编译阶段，还是运行时也能被反射读取？

这两个问题由“元注解”控制。

### 2.7 元注解 `@Target`：规定注解能贴在哪里

#### 什么是元注解

普通注解贴在类、方法或字段等程序元素上；**元注解是专门贴在“注解定义”上的注解**，用于说明另一个注解应该怎样使用。

生活中可以把它理解成“标签的使用说明书”：

> 仓库制作了一个“易碎品”标签，同时规定它只能贴在包裹上，不能贴在员工身上。
>
> `@Target` 就负责规定一个 Java 注解允许贴在什么位置。

#### 只允许贴在方法上

```java
import java.lang.annotation.ElementType;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
public @interface Important {
    String reason();
}
```

逐项理解：

- `@Target(...)`：为 `@Important` 规定可使用的位置；
- `ElementType`：JDK 提供的枚举类型，列出了各种代码位置；
- `ElementType.METHOD`：枚举值，表示“方法”；
- 因此整句的意思是：`@Important` 只能贴在方法上。

正确使用：

```java
public class UserService {
    @Important(reason = "涉及用户数据")
    public void deleteUser() { }
}
```

错误使用：

```java
@Important(reason = "重要业务类")   // 编译报错：@Important 不允许贴在类上
public class UserService { }
```

这里不需要等到程序运行。编译器看到 `@Target(ElementType.METHOD)` 后，就能在编译阶段检查注解位置是否合法。

#### 允许贴在多个位置

如果既允许贴在类上，又允许贴在方法上，可以传入多个枚举值：

```java
@Target({ElementType.TYPE, ElementType.METHOD})
public @interface Important {
    String reason();
}
```

这里的 `{...}` 表示一个数组，即向 `@Target` 传入两个允许位置：

- `ElementType.TYPE`：类、接口、枚举等类型声明；
- `ElementType.METHOD`：方法声明。

所以以下两种写法都合法：

```java
@Important(reason = "核心业务类")
public class UserService {

    @Important(reason = "涉及用户数据")
    public void deleteUser() { }
}
```

#### `@Target(...)` 中省略了什么

下面这一行看似只有一个参数，实际上同时应用了**两条彼此独立的注解语法简化规则**：

```java
@Target(ElementType.METHOD)
```

`@Target` 在 JDK 中的定义可以简化理解为：

```java
public @interface Target {
    ElementType[] value();
}
```

这里的 `ElementType[] value()` 不是普通业务方法，而是在定义一个名为 `value`、类型为 `ElementType[]` 的**注解元素（注解参数）**。

它的完整写法是：

```java
@Target(value = {ElementType.METHOD})
```

Java 又依次提供了两条省略规则：

**规则一：注解参数名是 `value` 时，可以省略 `value =`。**

```java
@Target(value = {ElementType.METHOD})
// 等价于
@Target({ElementType.METHOD})
```

这个规则只对名为 `value` 的注解元素成立。如果参数叫 `reason`，就不能写成 `@Important("...")`，而应写成：

```java
@Important(reason = "涉及用户数据")
```

**规则二：数组只有一个元素时，可以省略数组花括号。**

```java
@Target({ElementType.METHOD})
// 等价于
@Target(ElementType.METHOD)
```

多个元素不能省略 `{}`：

```java
@Target({ElementType.TYPE, ElementType.METHOD})
```

所以，最完整形式到最常见形式的变化是：

```java
@Target(value = {ElementType.METHOD})   // 完整写法
@Target({ElementType.METHOD})           // 省略 value =
@Target(ElementType.METHOD)             // 单元素数组再省略 {}
```

> “单元素数组可以省略 `{}`”与“名为 `value` 的注解元素可以省略 `value =`”是两条独立规则，不要将二者混为一谈。

#### 常见 `ElementType` 速查

| 枚举值 | 允许标记的位置 |
|--------|----------------|
| `TYPE` | 类、接口、枚举等类型声明 |
| `METHOD` | 方法 |
| `FIELD` | 成员字段 |
| `CONSTRUCTOR` | 构造方法 |
| `PARAMETER` | 方法或构造方法的参数 |
| `LOCAL_VARIABLE` | 局部变量 |
| `ANNOTATION_TYPE` | 另一个注解定义 |

当前重点是 `TYPE`、`METHOD` 和 `FIELD`，它们也是框架注解中最常见的目标位置。

> `@Target` 只回答“允许贴在哪里”，不决定注解能保存到什么时候，也不负责执行注解对应的业务逻辑。

### 2.8 元注解 `@Retention`：规定注解保存到什么时候

#### 先理解“保存期限”

贴在代码上的注解不一定永远存在。可以把 Java 程序从源码到运行分为三个阶段：

```text
.java 源代码  →  javac 编译  →  .class 字节码  →  JVM 加载并运行
   源码阶段          编译阶段          运行阶段
```

生活中，不同标签有不同的保存期限：

- 草稿纸上的校对标记：检查完原稿就丢掉；
- 印在产品包装上的生产标记：进入仓库后仍保留；
- 设备运行时还要扫描的二维码：使用期间必须一直存在。

`@Retention` 中的 `retention` 就是“保留”的意思。它规定一个注解在 Java 的哪个阶段还存在。

#### 三种保留策略

`@Retention` 接收一个 `RetentionPolicy` 枚举值：

```java
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
```

| 策略 | `.java` 源码中 | `.class` 字节码中 | 运行时可用反射读取 | 典型用途 |
|------|:---:|:---:|:---:|------|
| `RetentionPolicy.SOURCE` | ✅ | ❌ | ❌ | 只供编译器检查 |
| `RetentionPolicy.CLASS` | ✅ | ✅ | ❌ | 写入字节码，但普通运行时反射不读取；也是默认值 |
| `RetentionPolicy.RUNTIME` | ✅ | ✅ | ✅ | 运行中的框架通过反射读取 |

可以把它们记成三个越来越长的保质期：

```text
SOURCE：只存在于源代码，编译后丢弃
CLASS：写入 .class 文件，但普通运行时反射不可见
RUNTIME：写入 .class 文件，并在运行时对反射可见
```

> **常见混淆**：`SOURCE` 与 `CLASS` 的区别不在于 JVM 是否加载业务类。无论采用哪种注解保留策略，JVM 都可以正常加载对应的业务类。区别在于**注解元数据是否写入 `.class`，以及运行时反射是否能看到它**：
>
> - `SOURCE`：注解元数据不进入 `.class`；
> - `CLASS`：注解元数据进入 `.class`，但普通反射 API 看不到；
> - `RUNTIME`：注解元数据进入 `.class`，普通反射 API 也能读取。

#### `SOURCE`：编译后就丢弃

`@Override` 的核心用途是让编译器检查方法重写。检查完成以后，JVM 运行时不再需要它，因此它采用 `SOURCE`：

```java
@Retention(RetentionPolicy.SOURCE)
public @interface Override { }
```

这里只展示与当前知识相关的简化结构。它表达的是：`@Override` 存在于源代码中，但编译后不必保留到 `.class` 文件。

#### `CLASS`：写进字节码，但运行时反射不可见

```java
@Retention(RetentionPolicy.CLASS)
public @interface BuildInfo { }
```

这种注解会写入 `.class` 文件，可供字节码工具使用，但通常不能通过下面的运行时反射 API 读到：

```java
clazz.isAnnotationPresent(BuildInfo.class);   // 通常为 false
```

如果自定义注解**完全不写 `@Retention`**，默认就是 `RetentionPolicy.CLASS`。

#### `RUNTIME`：运行时仍然保留

Spring 要在程序启动后读取 `@Service`、`@Autowired` 等标签，因此这类注解必须保留到运行时：

```java
@Retention(RetentionPolicy.RUNTIME)
public @interface Important {
    String reason();
}
```

现在，运行时程序才能通过反射查询并读取它：

```java
Method method = UserService.class.getDeclaredMethod("deleteUser");

boolean present = method.isAnnotationPresent(Important.class);
System.out.println(present);   // 贴了 @Important 时输出 true
```

如果要进一步取得标签对象和其中的参数：

```java
Important important = method.getAnnotation(Important.class);
System.out.println(important.reason());
```

这两行的含义是：

1. `getAnnotation(Important.class)`：从方法上取得 `@Important` 标签对象；
2. `important.reason()`：读取标签中保存的 `reason` 参数。

这几行构成了一个最小的运行时注解读取过程：

- `@Important(...)` 负责保存元数据；
- `Method` 反射对象代表目标方法；
- `getAnnotation(...)` 负责取得标签；
- 后续处理代码负责根据标签内容执行具体规则。

#### `@Target` 与 `@Retention` 的分工

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface Important {
    String reason();
}
```

| 元注解 | 回答的问题 |
|--------|------------|
| `@Target` | `@Important` **能贴在哪里**？——方法上 |
| `@Retention` | `@Important` **保存到什么时候**？——程序运行时 |

> 需要通过运行时反射读取的自定义注解，必须使用 `@Retention(RetentionPolicy.RUNTIME)`；否则注解虽然出现在源码中，运行时反射却无法获得它。

### 2.9 注解元素：必填值、默认值与合法类型

#### 注解元素是什么

自定义注解中的下面一行：

```java
String reason();
```

称为一个**注解元素（annotation element）**，也常被称为“注解属性”。它规定 `@Important` 可以携带一个名为 `reason`、类型为 `String` 的数据项。

它的外观像无参数方法，但这里不是在编写普通业务方法：

- 没有方法体；
- 不能在其中编写执行逻辑；
- 使用注解时为它提供值；
- 通过注解对象读取时使用类似方法调用的语法。

```java
@Important(reason = "涉及用户数据")   // 写入 reason
public void deleteUser() { }

String text = important.reason();      // 读取 reason
```

可以把注解类型理解为“标签模板”，把注解元素理解为模板上需要填写的栏目。

#### 没有默认值：使用时必须填写

```java
public @interface Important {
    String reason();
}
```

`reason` 没有默认值，因此每次使用 `@Important` 都必须填写：

```java
@Important(reason = "涉及用户数据")   // 正确
public void deleteUser() { }
```

如果省略：

```java
@Important   // 编译错误：缺少 reason 的值
public void deleteUser() { }
```

这类元素可以理解为标签上的“必填栏”。缺少必填值属于语法不完整，因此在编译阶段报错。

#### 使用 `default` 提供默认值

注解元素可以使用 `default` 声明默认值：

```java
public @interface Important {
    String reason() default "未说明原因";
}
```

此时既可以显式填写：

```java
@Important(reason = "涉及用户数据")
public void deleteUser() { }
```

也可以省略：

```java
@Important
public void rebuildIndex() { }
```

读取第二个注解时：

```java
Important important = method.getAnnotation(Important.class);
System.out.println(important.reason());   // 未说明原因
```

`default` 不是“读取不到时返回的兜底值”，而是注解定义中正式声明的默认配置；省略该元素时，注解对象记录并返回这个默认值。

> 注解元素使用 `default`，不是普通方法参数的 `=` 赋值语法。应写 `String reason() default "...";`，不能写 `String reason() = "...";`。

#### 多个注解元素

一个注解可以携带多个数据项：

```java
public @interface Important {
    String reason();
    int level() default 1;
}
```

使用时：

```java
@Important(reason = "删除用户", level = 3)
public void deleteUser() { }
```

多个元素之间使用逗号分隔。如果省略 `level`，它就采用默认值 `1`；`reason` 没有默认值，因此仍然必须填写。

#### 名为 `value` 的特殊省略规则

如果注解只有一个元素，并且它的名字是 `value`：

```java
public @interface Route {
    String value();
}
```

完整写法是：

```java
@Route(value = "/books")
```

由于元素名是 `value`，可以省略 `value =`：

```java
@Route("/books")
```

这也是 Spring 中常见写法的来源：

```java
@RequestMapping("/books")
```

它可以理解为省略了：

```java
@RequestMapping(value = "/books")
```

如果注解中还定义了其他带默认值的元素：

```java
public @interface Route {
    String value();
    String method() default "GET";
}
```

只填写 `value` 时，仍可使用简写：

```java
@Route("/books")   // method 使用默认值 "GET"
```

如果要同时填写多个元素，则必须为每个元素写出名称：

```java
@Route(value = "/books", method = "POST")
```

Java 不允许把上面这行写成 `@Route("/books", method = "POST")`。`@Route("/books")` 属于单元素注解语法，`@Route(value = ..., method = ...)` 属于普通注解语法，二者不能混合使用。

#### 注解元素允许哪些类型

注解数据必须能在编译阶段写入 `.class` 文件，因此可使用的类型受到限制。常见合法类型包括：

| 类型类别 | 示例 |
|----------|------|
| 基本类型 | `int level()`、`boolean enabled()` |
| `String` | `String reason()` |
| `Class` | `Class<?> targetType()` |
| 枚举 | `RetentionPolicy policy()` |
| 注解类型 | `Meta meta()` |
| 上述类型的一维数组 | `String[] tags()`、`Class<?>[] types()` |

示例：

```java
public @interface TaskInfo {
    String name();
    int priority() default 1;
    boolean enabled() default true;
    Class<?> handler();
    String[] tags() default {};
}
```

以下类型不能作为注解元素类型：


```java
List<String> tags();   // 错误：不能使用集合
Object value();        // 错误：不能使用任意 Object
User user();           // 错误：不能使用普通自定义对象
String[][] groups();   // 错误：不能使用多维数组
```

#### 为什么数组合法，`List` 却不合法

先从“固定格式表单”理解。假设档案系统只规定了以下栏目格式：

```text
整数、文字、类型名称、枚举值、嵌套表单、同类数据列表
```

只要填写的数据属于这些固定格式，档案就能被稳定保存和读取。`String[]` 对应“同类数据列表”，格式明确：先记录元素数量，再依次记录每个字符串。

`List<String>` 则不是一种固定的底层数据格式，而是 Java 集合框架中的一个**接口类型**。程序运行时可能使用不同实现：

```java
new ArrayList<String>();
new LinkedList<String>();
```

如果注解允许 `List<String>`，编译器还需要面对一系列额外问题：

- 应该创建 `ArrayList` 还是 `LinkedList`？
- 集合对象应在什么时候通过构造方法创建？
- 是否允许可变集合，以及修改后如何反映到注解元数据？
- 泛型经过类型擦除后，运行时如何稳定表达元素类型？

这些都超出了“静态元数据”的职责。

从底层看，Java 的 `.class` 文件规范专门为注解值规定了一套有限的编码格式，其中包括：

- 常量值，如整数和字符串；
- 枚举常量；
- 类类型；
- 嵌套注解；
- 由合法注解值组成的数组。

数组是这套**注解元数据格式本身支持的结构**，并不是因为任意 Java 容器都可以写进注解。`List`、`Set`、`Map` 以及普通对象都不在这套格式中，所以不能作为注解元素类型。

还要区分“源码里的数组语法”和“运行时普通数组对象”：

```java
@TaskInfo(tags = {"database", "backup"})
```

编译器会把这两个字符串按注解数组格式写入 `.class`。更具体地说，字符串内容会进入类文件的常量池，注解属性使用类文件规范规定的数组结构记录各个元素，而不是在编译时执行 `new String[]` 并把普通堆对象保存进文件。

运行时通过反射读取注解时，JDK通常会向调用方提供一个实现该注解接口的代理对象：

```java
TaskInfo taskInfo = method.getAnnotation(TaskInfo.class);
String[] first = taskInfo.tags();
String[] second = taskInfo.tags();
```

对于数组类型的注解元素，`tags()` 返回的是数组值的副本，而不是允许外部直接修改注解内部状态的共享数组。因而通常有：

```java
System.out.println(first == second);   // false
```

即使修改第一次得到的数组，也不会改变之后再次读取到的注解值：

```java
first[0] = "changed";
System.out.println(taskInfo.tags()[0]);   // 仍是原来的值
```

这种做法称为**防御性复制（defensive copy）**：把可变数组交给外部时返回副本，避免外部修改内部保存的数据。

需要准确区分两件事：

- `getAnnotation(TaskInfo.class)` 负责取得注解对象；
- `taskInfo.tags()` 负责读取数组元素，并返回数组副本。

不能笼统地说“每次读取注解都会重新构造整个注解和数组”。这里明确发生防御性复制的是数组类型注解元素的读取结果。

因此可以简记为：

> 注解是编译期写入的静态元数据；数组属于注解格式支持的固定结构，而 `List` 是需要具体实现和运行时对象语义的集合抽象。

#### 为什么只允许一维数组

注解规范允许“合法元素类型的一维数组”，但数组的元素类型本身不能再是数组。因此：

```java
String[] tags();       // 合法
Class<?>[] handlers(); // 合法
String[][] groups();   // 不合法
int[][] matrix();      // 不合法
```

如果确实需要表达分组或二维结构，可以定义一个嵌套注解，再使用该注解的一维数组：

```java
public @interface Group {
    String name();
    String[] members();
}

public @interface Groups {
    Group[] value();
}
```

使用时：

```java
@Groups({
    @Group(name = "admin", members = {"Alice", "Bob"}),
    @Group(name = "guest", members = {"Carol"})
})
```

#### 注解元素不能使用 `null`

注解元素不能使用 `null` 作为默认值：

```java
String name() default null;   // 编译错误
```

如果需要表达“未指定”，通常为不同类型约定不同的**哨兵值**：

```java
String name() default "";              // String：空字符串表示未指定
int level() default -1;                 // int：-1 表示未指定
String[] tags() default {};             // 数组：空数组表示未指定
Class<?> handler() default Void.class;  // Class：Void.class 表示未指定
```

哨兵值必须与注解元素的声明类型一致，因此 `String name()` 不能使用 `-1`，`int level()` 也不能使用 `""`。读取注解的程序需要按照约定判断这些特殊值。

#### 小结

| 写法 | 含义 |
|------|------|
| `String reason();` | 必填的字符串元素 |
| `int level() default 1;` | 默认值为 `1` 的整数元素 |
| `String value();` | 使用时可省略 `value =` |
| `String[] tags() default {};` | 默认是空数组的字符串数组元素 |
| `List<String> tags();` | 非法，集合不属于注解值格式 |
| `String[][] groups();` | 非法，注解元素不支持多维数组 |

### 2.10 元注解 `@Documented`：让注解进入 API 文档

#### 它解决什么问题

Java 项目常使用 Javadoc 从源码生成 API 文档。默认情况下，一个自定义注解即使贴在公开类或方法上，也不一定显示在生成的 API 文档中。

可以把源代码比作产品内部档案，把 Javadoc 比作交付给使用者的产品说明书：

- 有些标签只供程序内部处理，不必印进说明书；
- 有些标签会影响 API 使用方式，应当展示在说明书中。

`@Documented` 的作用就是声明：

> 使用 Javadoc 生成 API 文档时，应把这个注解一并展示在被标记的程序元素上。

#### 定义一个会进入文档的注解

```java
import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Documented
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface ImportantApi {
    String reason();
}
```

使用该注解：

```java
public class UserService {

    @ImportantApi(reason = "调用后将永久删除用户")
    public void deleteUser() {
    }
}
```

使用 Javadoc 工具为 `UserService` 生成文档时，`@ImportantApi(...)` 会作为该方法声明信息的一部分出现在 API 文档中，提醒 API 使用者注意其含义。

如果 `ImportantApi` 的定义中没有 `@Documented`，注解仍可正常使用，但 Javadoc 默认不会把它作为被标记元素的文档信息展示出来。

#### `@Documented` 不会做什么

`@Documented` 只影响 **Javadoc 文档生成**，不会决定程序逻辑：

- 不会自动执行注解对应的业务处理；
- 不会决定注解可以贴在哪里；
- 不会决定注解能保留到哪个阶段；
- 不会让原本不能被反射读取的注解突然变得可读；
- 不会改变被标记方法的调用结果。

因此下面三个元注解各司其职：

```java
@Documented
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface ImportantApi {
    String reason();
}
```

| 元注解 | 回答的问题 |
|--------|------------|
| `@Documented` | 生成 Javadoc 时，是否展示该注解？ |
| `@Target` | 该注解允许贴在哪里？ |
| `@Retention` | 该注解保留到哪个阶段？ |

#### 什么时候适合使用

如果一个注解会影响公开 API 的使用方式，通常适合加上 `@Documented`，例如：

- 标记接口已经过时；
- 标记调用者必须满足的约束；
- 标记线程安全特征；
- 标记权限、事务或稳定性语义。

仅供框架内部扫描、且不需要 API 使用者关心的注解，则可以根据文档设计决定是否添加。

> `@Documented` 关注“给阅读 API 文档的人看什么”，`@Retention` 关注“程序运行时还能否取得注解”。两者解决的是不同问题。

### 2.11 元注解 `@Inherited`：让类注解沿父类链生效

#### 先理解“继承注解”

假设一个家族的族谱首页写着“本家族采用某项传统”。后代页面即使没有重复抄写，也可以沿着父系关系查到这项传统。

`@Inherited` 提供了类似规则：当某个**类注解**被 `@Inherited` 标记后，反射查询子类时可以沿着 `extends` 父类链查找该注解。

它不是让注解文本真的复制到子类源码或 `.class` 中，而是改变 `Class` 的部分注解查询 API 的查找行为。

#### 定义可沿父类链查找的注解

```java
import java.lang.annotation.ElementType;
import java.lang.annotation.Inherited;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Inherited
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
public @interface Role {
    String value();
}
```

三个元注解的分工：

- `@Target(ElementType.TYPE)`：`@Role` 可以贴在类等类型声明上；
- `@Retention(RetentionPolicy.RUNTIME)`：运行时反射可以读取 `@Role`；
- `@Inherited`：查询子类注解时，可以沿父类链寻找 `@Role`。

使用该注解：

```java
@Role("administrator")
class BaseController {
}

class UserController extends BaseController {
}
```

`UserController` 自己没有直接写 `@Role`，但可以通过支持继承查找的 API 得到父类上的注解：

```java
Role role = UserController.class.getAnnotation(Role.class);
System.out.println(role.value());   // administrator

boolean present = UserController.class.isAnnotationPresent(Role.class);
System.out.println(present);        // true
```

#### `getAnnotation` 与 `getDeclaredAnnotation` 的区别

`Class` 提供了两组容易混淆的方法：

```java
UserController.class.getAnnotation(Role.class);
UserController.class.getDeclaredAnnotation(Role.class);
```

它们的区别与此前学过的 `getMethod` / `getDeclaredMethod` 有相似之处：

| 方法 | 查找范围 |
|------|----------|
| `getAnnotation(Role.class)` | 先看当前类；若该注解带 `@Inherited`，还会沿父类链查找 |
| `isAnnotationPresent(Role.class)` | 按与 `getAnnotation` 相同的可见规则判断是否存在 |
| `getDeclaredAnnotation(Role.class)` | 只看当前类是否直接声明，不查父类 |

因此：

```java
System.out.println(
    UserController.class.getAnnotation(Role.class)
);   // 父类上的 @Role 对子类可见，非 null

System.out.println(
    UserController.class.getDeclaredAnnotation(Role.class)
);   // 子类没有直接声明，null
```

这里的“继承”是**查询可见性**，不是源码复制：

- `UserController` 源码中仍然没有 `@Role`；
- `getDeclaredAnnotation` 仍然返回 `null`；
- `getAnnotation` 根据 `@Inherited` 规则向父类查询。

#### 子类直接声明时会覆盖查询结果

如果子类也显式声明：

```java
@Role("administrator")
class BaseController {
}

@Role("operator")
class UserController extends BaseController {
}
```

查询子类时优先得到子类自己的值：

```java
Role role = UserController.class.getAnnotation(Role.class);
System.out.println(role.value());   // operator
```

只有当前类没有直接声明时，查询才会继续沿父类链寻找。

#### 限制一：只沿类的 `extends` 父类链传播

`@Inherited` 不会让接口上的注解自动传播到实现类：

```java
@Role("auditable")
interface Auditable {
}

class AuditService implements Auditable {
}
```

即使 `@Role` 本身带有 `@Inherited`：

```java
System.out.println(
    AuditService.class.getAnnotation(Role.class)
);   // null
```

原因是 `@Inherited` 的规范只定义了**超类（superclass）链**上的查找，不包含 `implements` 接口关系。

如果框架希望支持接口注解，必须自己编写额外的接口遍历逻辑。某些框架确实会这样做，但那是框架扩展的查找规则，不是 Java `@Inherited` 自动提供的行为。

#### 限制二：不让方法注解或字段注解自动继承

`@Inherited` 只影响**类声明上的注解**。它不会使父类方法上的注解自动出现在子类重写方法上：

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface Audited {
}

class ParentService {
    @Audited
    public void save() {
    }
}

class ChildService extends ParentService {
    @Override
    public void save() {
    }
}
```

对子类自己声明的 `save()` 查询：

```java
Method method = ChildService.class.getDeclaredMethod("save");
System.out.println(method.isAnnotationPresent(Audited.class));   // false
```

即使尝试在 `@Audited` 定义上添加 `@Inherited`，也不会改变这个结果，因为 `@Inherited` 只对类上的注解查找有效。

字段注解同理，不会因为类继承而自动复制到子类字段上。

#### 限制三：运行时反射示例还需要 `RUNTIME`

`@Inherited` 与 `@Retention` 解决不同问题：

- `@Inherited`：查询子类时是否沿父类链寻找；
- `@Retention(RUNTIME)`：运行时反射是否有机会看到该注解。

如果定义成：

```java
@Inherited
@Retention(RetentionPolicy.CLASS)
public @interface Role {
}
```

虽然声明了 `@Inherited`，但普通运行时反射连父类上的 `@Role` 都看不到，自然无法展示继承查询效果。因此，运行时使用的可继承注解通常同时声明 `RUNTIME`。

#### 行为速查

假设 `@Role` 同时使用 `@Inherited`、`@Target(TYPE)` 和 `@Retention(RUNTIME)`：

| 场景 | 子类通过 `getAnnotation` 能否看到 |
|------|:---:|
| 父类有 `@Role`，子类没有 | ✅ |
| 祖父类有 `@Role`，中间父类和子类没有 | ✅，沿超类链查找 |
| 子类自己也有 `@Role` | ✅，优先返回子类自己的 |
| 接口有 `@Role`，实现类没有 | ❌ |
| 父类方法有方法注解，子类重写方法没有 | ❌ |
| 使用 `getDeclaredAnnotation` 查询子类 | ❌，只看直接声明 |


### 2.12 元注解 `@Repeatable`：允许重复使用同类注解

#### 先理解默认规则：同一位置同类注解只能贴一次

Java 默认规定：同一种注解在同一个程序元素上只能出现一次。

```java
public @interface Tag {
    String value();
}
```

下面的写法默认会编译报错：

```java
@Tag("database")
@Tag("important")     // 编译错误
public class BookRepository {
}
```

这条规定并不是故意刁难。用行李箱类比：

- 行李箱（类）上挂标签（注解），“易碎品”一张、“优先处理”一张，每种只挂一张；
- 查询的人问“这个箱子上的 Tag 是什么”，答案很干脆：`@Tag("database")`，拿去；
- 若允许挂三张，问题就变成：**你要哪一张？**

老的查询接口 `getAnnotation(Tag.class)` 的返回类型是“一个 Tag 或 null”，天生只设计成查找单个实例；类文件中的注解存储同样按“一种注解一个实例”组织。因此语法层面直接禁止重复。

#### 老办法：手动定义容器注解（Java 8 以前）

要表达多个同类标签，只能定义一个“列表型注解”，手动把多个装进去：

```java
public @interface Tags {
    Tag[] value();
}
```

```java
@Tags({
    @Tag("database"),
    @Tag("important")
})
public class BookRepository {
}
```

这种注解称为**容器注解**——装 `Tag` 的箱子。容器必须有 `Tag[] value()` 这样的数组栏位，才装得下多个 `Tag`；就像行程单上必须有多行，才记录得下多段行程。

这种写法能用，但每次都要手动套一层 `@Tags({...})`，比较啰嗦。

#### Java 8 的改进：编译器自动打包

`@Repeatable` 用来声明：某种注解允许在同一个位置重复出现，编译器会自动把多次出现的注解组织进指定的容器注解。

```java
@Repeatable(Tags.class)
public @interface Tag {
    String value();
}
```

读法：“`@Tag` 允许重复；重复时，用 `Tags` 这种容器来装。”

使用时直接重复书写：

```java
@Tag("database")
@Tag("important")
public class BookRepository {
}
```

编译器打包后的效果，概念上等于：

```java
@Tags({
    @Tag("database"),
    @Tag("important")
})
```

（实际 `.class` 文件中保存的是符合注解属性规范的容器数据，不是源码文本。）

#### 第一步：定义重复注解

```java
import java.lang.annotation.ElementType;
import java.lang.annotation.Repeatable;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Repeatable(Tags.class)
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
public @interface Tag {
    String value();
}
```

逐项理解：

- `@Repeatable(Tags.class)`：声明 `Tag` 可以重复使用，并指定容器注解为 `Tags`；
- `Tags.class`：`Tags` 这个注解类型对应的 `Class` 对象；
- `@Target(ElementType.TYPE)`：`Tag` 可以贴在类等类型声明上；
- `@Retention(RUNTIME)`：运行时可以通过反射读取重复的标签。

#### 第二步：定义容器注解

```java
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;

@Retention(RetentionPolicy.RUNTIME)
public @interface Tags {
    Tag[] value();
}
```

容器注解是一个专门装多个 `Tag` 的“文件夹”。它必须满足关键要求：

```java
Tag[] value();
```

也就是说：

- 返回类型必须是重复注解类型的数组，即 `Tag[]`；
- 元素名称必须是 `value`，这样 Java 才能按照重复注解规则放入容器；
- 容器本身也应保留到 `RUNTIME`，否则运行时反射无法读取它保存的内容；
- 容器注解通常不需要手动贴在业务类上，它由编译器在处理重复注解时使用。

为了让容器的可使用位置与重复注解一致，可以显式声明：

```java
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
public @interface Tags {
    Tag[] value();
}
```

完整定义如下：

```java
@Repeatable(Tags.class)
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
public @interface Tag {
    String value();
}

@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
public @interface Tags {
    Tag[] value();
}
```

#### 第三步：重复使用注解

```java
@Tag("database")
@Tag("important")
public class BookRepository {
}
```

这表示 `BookRepository` 同时具有两个标签：

```text
Tag("database")
Tag("important")
```

使用者不需要手动写：

```java
@Tags({
    @Tag("database"),
    @Tag("important")
})
```

但从编译器和类文件的角度看，重复注解需要有一个容器结构来保存多个 `Tag`。

#### 编译器如何保存重复注解

源码中的简洁写法：

```java
@Tag("database")
@Tag("important")
public class BookRepository {
}
```

可以概念化地理解为编译器组织成：

```java
@Tags({
    @Tag("database"),
    @Tag("important")
})
```

实际 `.class` 文件保存的是符合注解属性规范的容器注解数据，不是把两段源码原样保存进去。容器的 `value` 数组记录每个 `Tag` 的元素值。

#### 用 `getAnnotationsByType` 读取重复注解

读取重复注解时，推荐使用：

```java
Tag[] tags =
        BookRepository.class.getAnnotationsByType(Tag.class);

for (Tag tag : tags) {
    System.out.println(tag.value());
}
```

输出：

```text
database
important
```

`getAnnotationsByType(Tag.class)` 会处理两种情况：

1. 类上直接出现一个 `@Tag`；
2. 类上出现由编译器组织的 `@Tags` 容器。

调用方不需要自己判断是否存在容器，也不需要手动拆 `Tags.value()`。

#### `getAnnotation` 与 `getAnnotationsByType` 的区别

这两个 API 名称相似，但用途不同：

```java
BookRepository.class.getAnnotation(Tag.class);
BookRepository.class.getAnnotationsByType(Tag.class);
```

| 方法 | 返回值 | 适合场景 |
|------|--------|----------|
| `getAnnotation(Tag.class)` | 一个 `Tag` 或 `null` | 查询单个注解；不能用来获取全部重复注解 |
| `getAnnotationsByType(Tag.class)` | `Tag[]` | 获取一个或全部重复注解 |

对于重复注解，使用 `getAnnotation(Tag.class)` 不能代替 `getAnnotationsByType(Tag.class)`。

也可以直接读取容器：

```java
Tags container =
        BookRepository.class.getAnnotation(Tags.class);

Tag[] tags = container.value();
```

但这种方式暴露了容器细节，而且当源码中只写一个 `@Tag` 时，读取行为还需要额外考虑。因此业务代码通常优先使用：

```java
getAnnotationsByType(Tag.class)
```

#### 一个完整可运行示例

```java
import java.lang.annotation.ElementType;
import java.lang.annotation.Repeatable;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

public class RepeatableDemo {

    @Repeatable(Permissions.class)
    @Target(ElementType.TYPE)
    @Retention(RetentionPolicy.RUNTIME)
    @interface Permission {
        String value();
    }

    @Target(ElementType.TYPE)
    @Retention(RetentionPolicy.RUNTIME)
    @interface Permissions {
        Permission[] value();
    }

    @Permission("read")
    @Permission("write")
    static class DocumentService {
    }

    public static void main(String[] args) {
        Permission[] permissions =
                DocumentService.class
                        .getAnnotationsByType(Permission.class);

        for (Permission permission : permissions) {
            System.out.println(permission.value());
        }
    }
}
```

输出：

```text
read
write
```

#### `@Repeatable` 的限制与注意事项

1. **重复注解和容器注解必须匹配**：`@Repeatable(Permissions.class)` 指定的容器必须拥有 `Permission[] value()` 元素。
2. **容器注解的保留策略不能短于重复注解**：`@Repeatable` 要求容器的 `@Retention` **至少与重复注解一样长**，否则**编译期直接报错**（不是运行时返回空数组）：

   ```text
   error: retention of containing annotation interface (TagsClass) is shorter than
          the retention of repeatable annotation interface (TagR)
   ```

   为什么要在编译期拦？因为"标签声称活到运行时、装它的盒子却在编译后就消失"本身自相矛盾。三种组合的实测结果（JDK 24）：

   | 重复注解 `Tag` | 容器 `Tags` | 结果 |
   |---|---|---|
   | `RUNTIME` | `CLASS` / `SOURCE` | ❌ **编译失败**（容器保留期短于重复注解） |
   | `CLASS` | `CLASS` | ✅ 编译通过；但运行时 `getAnnotationsByType(Tag.class)` 返回**长度 0 的数组**，`getAnnotation(Tags.class)` 返回 `null` |
   | `RUNTIME` | `RUNTIME` | ✅ 编译通过，且运行时能读到重复注解 |

   所以要运行时读到，**两个都必须标 `RUNTIME`**；只标 `CLASS` 时编译能过，但运行时一无所获。可以记成：**先过编译关（容器不能比标签短），再过运行时关（两个都要 `RUNTIME`）**。
3. **使用位置要一致**：重复注解允许贴在方法上时，容器注解也应允许贴在方法上；否则编译器无法合法组织容器。
4. **不能同时混用容易冲突的写法**：同一位置直接重复 `@Permission` 时，不应再手动额外声明一个保存相同信息的 `@Permissions`，否则会产生重复或歧义。
5. **重复不是数组参数的替代品**：如果数据天然属于一个整体列表，使用一个带数组元素的注解可能更清晰；只有多个独立标签需要分别表达时，才适合 `@Repeatable`。

#### 与普通数组元素的选择

下面两种设计都可以表达多个值：

```java
// 一个注解，内部携带数组
@Roles({"admin", "auditor"})

// 同一种注解重复出现
@Role("admin")
@Role("auditor")
```

选择建议：

- 这些值共同组成一组配置，使用数组元素；
- 每个标签都需要单独表达、单独扩展，使用 `@Repeatable`。

> `@Repeatable` 解决的是“同一种注解能否在同一位置出现多次”，容器注解解决的是“这些重复实例如何在类文件中组织和保存”，`getAnnotationsByType` 解决的是“调用方如何统一读取它们”。

---

## 3. 反射 + 注解：手写迷你 IoC 容器

本章用前两章的知识——反射（`Class.forName`、`getDeclaredConstructor`、`getDeclaredFields`、`field.set`）和注解（自定义注解、`RUNTIME` 保留、`isAnnotationPresent`）——写一个几十行的迷你容器，模拟 Spring IoC 的核心流程。理解了这个容器，Spring 启动时“扫描、创建、注入”的日志就不再是黑盒。

### 3.1 先弄懂两个词：IoC 与 DI

**传统方式：每个类自己 new 依赖**

```java
public class OrderService {
    private UserService userService = new UserService();   // 自己创建、自己组装
}
```

问题：

- `OrderService` 把“用哪个 `UserService`”写死了，想换实现（如带缓存的版本）必须改源码；
- 依赖关系散落在各个类内部，没有统一的地方看到全貌。

**IoC：把创建对象的控制权交出去**

IoC = Inversion of Control，控制反转：

- “控制” = 创建对象、组装依赖的权力；
- “反转” = 这份权力从“各个类自己的 `new`”反转到“一个统一的容器”手里。

类比：传统方式像家家户户自己买菜做饭洗碗（每个类自己 new）；IoC 像食堂——平台统一备菜、烹饪、按需配餐。各个类只需要**声明需要什么**，不需要**自己制造**。

**容器：本质就是一个大 Map**

```text
key: 类名          value: 容器创建的对象
"UserService"   →  UserService 实例
"OrderService"  →  OrderService 实例
```

容器里管理的对象，在 Spring 术语里叫 **bean**。

**DI：依赖注入，IoC 的实现手段**

DI = Dependency Injection。容器检查对象的字段，发现“这个字段声明了需要某个依赖”，就自动把 Map 里对应的对象**塞进去**：

```java
public class OrderService {
    @Inject                              // 声明：我需要一个 UserService
    private UserService userService;     // 不写 new，容器负责填
}
```

一句话区分：**IoC 是思想（控制权交出去），DI 是手段（把依赖注入字段）**。

### 3.2 迷你容器的蓝图

| 步骤 | 动作 | 用到的技术 |
|------|------|------------|
| 1 | 拿到一批类名（模拟包扫描） | —— |
| 2 | 类上有 `@Component` → 创建对象放进 Map | `Class.forName` + `isAnnotationPresent` + `newInstance` |
| 3 | 遍历容器里每个对象的每个字段 | `getDeclaredFields` |
| 4 | 字段上有 `@Inject` → 从 Map 按类型找依赖 → 塞进字段 | `field.isAnnotationPresent` + `field.set` |
| 5 | 对外提供 `getBean(名字)` 取对象 | `Map.get` |

> 真正的 Spring 会递归扫描 jar 和目录、处理构造器参数、循环依赖、代理等，复杂得多；但核心骨架就是这 5 步。这里的第 1 步直接传入类名列表，把精力留给反射和注解。

### 3.3 第一步：定义两个注解

**`@Component`：贴在类上，声明“请容器管理我”**

```java
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
public @interface Component {
}
```

**`@Inject`：贴在字段上，声明“请给我塞一个依赖”**

```java
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.FIELD)
@Retention(RetentionPolicy.RUNTIME)
public @interface Inject {
}
```

说明：

- 两个注解都没有元素——它们只表达“有/没有”这个信号，不需要携带数据；
- 这是自定义的迷你版，与 Spring 的 `@Component` / `@Autowired` 一一对应；
- `@Target` 不同是因为职责不同：`@Component` 描述“类要被管理”，贴类上；`@Inject` 描述“字段要被填充”，贴字段上；
- 两者都必须 `RUNTIME`：容器在**程序运行时**通过反射读注解，`SOURCE`/`CLASS` 都读不到。

> **静默失败陷阱**：如果这两个注解误写成 `SOURCE` 或 `CLASS`，程序不会报“注解找不到”的错——容器运行时 `isAnnotationPresent(...)` 只是返回 `false`，类被静默跳过，直到 `getBean` 返回 `null`、使用处抛 NPE 才暴露。注解保留策略写错导致的都是这种“无报错失效”，排查时优先检查 `@Retention`。

### 3.4 第二步：编写两个业务类

被依赖的一方：

```java
@Component
public class UserService {
    public void register(String name) {
        System.out.println("注册用户：" + name);
    }
}
```

依赖别人的一方：

```java
@Component
public class OrderService {
    @Inject
    private UserService userService;   // 注意：没有 = new UserService()

    public void createOrder(String name) {
        userService.register(name);
        System.out.println("为 " + name + " 创建订单");
    }
}
```

四个关键点：

1. **字段只有声明，没有 `new`**——创建权完全交给容器，“控制反转”落到代码上就是这个样子；
2. **业务类不知道容器的存在**——`UserService` 里没有任何容器相关代码，它只是贴了标签；
3. **两个类都没写构造方法**——编译器赠送无参构造，容器反射调用无参构造才能成功（呼应 OOP 章：一旦写了带参构造，赠送立即消失，框架创建对象就会抛 `NoSuchMethodException`）；
4. **字段是 `private`**——容器注入时要靠 `field.setAccessible(true)` 绕过访问检查（呼应反射章的“撬锁”）。

> **延伸**：如果类只写了带参构造，上面的迷你容器无能为力（它只会调无参构造）。真 Spring 支持**构造器注入**——由容器调用带参构造并把参数从容器中配好；Spring 4.3 起若类只有一个构造器，连注解都不用加。另外，构造器上贴注解需要 `@Target` 包含 `ElementType.CONSTRUCTOR`，本例的 `@Inject` 只授权了 `FIELD`，贴上去会直接编译报错。

### 3.5 第三步：容器本体

```java
import java.lang.reflect.Field;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class MiniIoC {

    private final Map<String, Object> beans = new HashMap<>();

    public void init(List<String> classNames) throws Exception {
        createBeans(classNames);
        injectDependencies();
    }

    public Object getBean(String className) {
        return beans.get(className);
    }

    private void createBeans(List<String> classNames) throws Exception {
        for (String className : classNames) {
            // 拿字符串找类（模拟包扫描的产物）
            Class<?> clazz = Class.forName(className);

            // 没有 @Component 标签的类，容器不管
            if (!clazz.isAnnotationPresent(Component.class)) {
                continue;
            }

            // 反射调无参构造创建对象
            Object bean = clazz.getDeclaredConstructor().newInstance();

            // 放进 Map：key = 类名，value = 对象
            beans.put(className, bean);
            System.out.println("[容器] 创建 bean：" + className);
        }
    }

    private void injectDependencies() throws Exception {
        for (Object bean : beans.values()) {
            for (Field field : bean.getClass().getDeclaredFields()) {

                // 字段上没有 @Inject 就跳过
                if (!field.isAnnotationPresent(Inject.class)) {
                    continue;
                }

                // 撬锁：private 字段也能写
                field.setAccessible(true);

                // 按字段类型找依赖：
                // field.getType() → UserService.class
                // .getName()      → "UserService"，正好是 Map 的 key
                Object dependency = beans.get(field.getType().getName());

                // 把依赖塞进字段
                field.set(bean, dependency);
                System.out.println("[容器] 注入："
                        + bean.getClass().getSimpleName()
                        + "." + field.getName());
            }
        }
    }

    public static void main(String[] args) throws Exception {
        MiniIoC container = new MiniIoC();
        container.init(List.of("UserService", "OrderService"));

        OrderService orderService =
                (OrderService) container.getBean("OrderService");
        orderService.createOrder("张三");
    }
}
```

逐块解读：

**骨架**：`Map<String, Object> beans` 就是“容器 = 大 Map”本体。value 是 `Object`，因为容器编译期不知道会装什么类。`throws Exception` 统一抛出反射 API 的受检异常。

**创建**：`Class.forName`（字符串找类）→ `isAnnotationPresent`（读标签）→ `getDeclaredConstructor().newInstance()`（调无参构造造对象）→ `Map.put`。

**注入**：两层循环遍历“容器里每个对象的每个字段”，只处理贴了 `@Inject` 的字段。两个关键 API：

| API | 作用 | 为什么用它 |
|-----|------|------------|
| `bean.getClass()` | 从对象反推它的 Class | 遍历时变量是 `Object`，编译期不知道具体类型 |
| `field.getType().getName()` | 字段声明类型的类名字符串 | 恰好等于 Map 的 key，实现“按类型找依赖” |

**启动**：`List.of(...)` 模拟包扫描产物；`(OrderService)` 强转是因为 `getBean` 返回 `Object`。

运行输出：

```text
[容器] 创建 bean：UserService
[容器] 创建 bean：OrderService
[容器] 注入：OrderService.userService
注册用户：张三
为 张三 创建订单
```

第三行是关键：`OrderService` 源码里一个 `new` 都没有，`userService` 字段却有值了——这就是依赖注入的效果。

### 3.6 三个容易想错的点

**① 找不到依赖不抛异常，而是注入 null。**
`@Inject private String config;`——`field.getType().getName()` 得到 `"java.lang.String"`，`beans.get(...)` 查不到返回 `null`（`Map.get` 查不到 key 返回 null，不抛异常），`field.set(bean, null)` 也合法。字段悄悄变成 null，直到使用处才 NPE。注解驱动框架的失败大多是这种**静默失效**，排查时先查标签是否被正确读取、类型是否真的在容器里。

**② 注入循环为什么必须用 `bean.getClass()`。**
循环变量是 `Object bean`，容器编译期不知道遍历到的是哪个类（反射的核心前提）。写死 `OrderService.class` 只对一个 bean 有效，`bean.getClass()` 让同一段代码适用于任意 bean——"运行时从对象反推类型"存在的意义。真 Spring 中还有进阶理由：AOP 会用代理对象替换原对象，运行期实际类型可能与声明类型不一致。

**③ 为什么"先创建所有 bean，再统一注入"。**
单阶段（创建一个立刻注入一个）会产生**顺序依赖**：若类名列表是 `List.of("OrderService", "UserService")`，创建 `OrderService` 时 `UserService` 还不在 Map 里，注入 null。两阶段等于"先备好全部菜，再统一开饭"，类名顺序无关。
副产品：两阶段下**循环依赖天然可解**——A、B 先都创建，再互相注入。真 Spring 用构造器注入时循环依赖会直接抛 `BeanCurrentlyInCreationException`（不死锁、启动即报错），这是面试高频题。

### 3.7 bean 是实例引用，不是类模板副本

#### 先区分三个概念

在容器模型中，下面三者不是同一个东西：

| 概念 | 含义 |
|------|------|
| `Class` 对象 | 类的运行时说明信息，记录类名、字段、方法、构造器等 |
| bean 实例 | 通过构造器真正创建出来的对象，位于堆中 |
| 引用 | 指向 bean 实例的变量，可以理解为对象的“遥控器” |

`Class<?> clazz` 只是“说明书”，不是一份待复制的对象模板：

```java
Class<?> clazz = Class.forName("OrderService");
Object bean = clazz.getDeclaredConstructor().newInstance();
```

第一行得到类的描述信息；第二行根据描述信息调用构造器，创建一个真正的对象。

可以类比为：

- `Class` 对象 = 汽车的设计图或使用说明书；
- `newInstance()` = 按设计图制造一辆真实汽车；
- bean = 制造出来的那辆汽车；
- 引用 = 指向这辆汽车的遥控器。

设计图本身不会被“交给调用者”，也不会因为调用者拿走汽车就被修改。

#### Map 中保存的是什么

迷你容器的核心字段是：

```java
private final Map<String, Object> beans = new HashMap<>();
```

调用：

```java
beans.put("OrderService", bean);
```

时，Map 保存的是变量 `bean` 中的**对象引用**，不是对象的完整副本，也不是 `Class` 模板。

Java 中的引用可以类比为对象的“遥控器”或“地址凭证”，但它不是可以由 Java 代码直接读写的裸内存地址数字。Java 语言通常只允许通过引用访问对象，不提供像 C/C++ 指针那样直接进行地址运算的操作。

```text
Map
"OrderService" ─────┐
                    │ 引用
                    ▼
              堆中的 OrderService 对象
```

`getBean` 的实现：

```java
public Object getBean(String className) {
    return beans.get(className);
}
```

返回的仍然是同一个引用。调用方只是多获得了一个指向该对象的变量：

```java
OrderService a = (OrderService) container.getBean("OrderService");
OrderService b = (OrderService) container.getBean("OrderService");

System.out.println(a == b);   // true
```

`==` 比较的是两个引用是否指向同一个对象。输出 `true` 说明没有发生复制：`a`、`b` 和容器中的 value 指向同一个堆对象。

如果通过 `a` 修改对象状态，`b` 也能观察到修改：

```java
class Counter {
    int value;
}

Counter a = new Counter();
Counter b = a;
a.value = 10;

System.out.println(b.value);   // 10
```

原因是 `a` 和 `b` 不是两份 `Counter`，而是同一个对象的两个引用。修改发生在堆中的对象上，所有指向它的引用看到的都是同一份状态。

#### Spring 默认的 singleton bean

Spring 默认的 `singleton` 不是“整个 JVM 中这个类永远只能有一个对象”，而是：

> **在同一个 IoC 容器中，一个 bean 定义默认对应一个 bean 实例。**

因此：

- 同一个容器多次获取同一个 bean：通常得到同一个实例；
- 不同的 IoC 容器：可以各自创建一份实例；
- 修改 bean 的状态：同一容器中所有持有该 bean 引用的代码都可能观察到变化。

当前 `MiniIoC` 通过 `init` 创建对象并放入 Map，随后 `getBean` 反复返回 Map 中的引用，因此表现出“每个类在当前容器中一个实例”的单例效果。

#### 与 prototype 的区别

如果需求是每次获取都创建新对象，则属于 `prototype` 思路：

```java
public Object getPrototypeBean(String className) throws Exception {
    Class<?> clazz = Class.forName(className);
    return clazz.getDeclaredConstructor().newInstance();
}
```

每调用一次，就重新执行一次构造器：

```java
OrderService a = (OrderService) getPrototypeBean("OrderService");
OrderService b = (OrderService) getPrototypeBean("OrderService");

System.out.println(a == b);   // false
```

对比：

| 作用域 | 创建时机 | 多次获取的结果 |
|--------|----------|----------------|
| singleton | 容器创建或首次需要时创建一次 | 同一个实例引用 |
| prototype | 每次获取时创建 | 不同实例 |

实际 Spring 中还存在 request、session、application 等 Web 作用域；它们本质上是在回答“对象应该在多大的生命周期范围内复用”。

#### 当前迷你容器的边界

当前实现并没有完整实现 Spring 的所有 bean 作用域，只是因为：

1. `createBeans` 在初始化阶段为每个类创建一次对象；
2. 对象被放入 `beans` Map；
3. `getBean` 只返回 Map 中已有的引用；
4. 当前实现没有按作用域配置、懒加载、销毁回调、线程安全管理等完整生命周期功能。

此外，当前实现**不是“调用 `init` 永远只创建一次”**：如果再次调用 `init`，`createBeans` 会重新调用构造器，创建新的对象，并用新引用覆盖 Map 中同名 key 的旧引用。

---

### 3.8 实际运行

以上代码已落盘到本目录 `反射练习/` 下（共 6 个源文件：5 个容器本体 + 1 个单例验证），在 Windows 上编译运行的命令：

```powershell
Set-Location 反射练习
javac -encoding UTF-8 Component.java Inject.java UserService.java OrderService.java MiniIoC.java SingletonTest.java
java MiniIoC
java SingletonTest   # 输出末尾为 true，验证两次 getBean 拿到同一对象
```

实测输出（与预期一致）：

```text
[容器] 创建 bean：UserService
[容器] 创建 bean：OrderService
[容器] 注入：OrderService.userService
注册用户：张三
为 张三 创建订单
```

> **中文 Windows 编码坑**：源文件按 UTF-8 编译后，`System.out.println` 输出的中文在中文 Windows 控制台默认按 GBK 解释，可能出现乱码（IDEA 终端统一 UTF-8 后无此问题）。用 `java MiniIoC > out.txt` 重定向后按 GBK 打开即可看到正确内容。程序逻辑不受影响。
