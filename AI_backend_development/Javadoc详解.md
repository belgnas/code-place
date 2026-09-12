# Javadoc 详解

> 本文档系统讲解 Java 的文档注释规范、JDK 自带的 `javadoc` 工具，以及如何生成可浏览的 API 文档。
> 适用环境：Windows 11、JDK 24。大部分语法同样适用于 JDK 8 及以上版本。
> 相关知识：见《Java反射与注解详解.md》中 `@Documented` 元注解。

## 目录

1. [Javadoc 是什么](#1-javadoc-是什么)
2. [三种 Java 注释的区别](#2-三种-java-注释的区别)
3. [文档注释的基本结构](#3-文档注释的基本结构)
4. [常用块标签](#4-常用块标签)
5. [常用行内标签](#5-常用行内标签)
6. [为类、字段、构造方法和方法写文档](#6-为类字段构造方法和方法写文档)
7. [在 Windows 上生成 API 文档](#7-在-windows-上生成-api-文档)
8. [可见性与生成范围](#8-可见性与生成范围)
9. [DocLint：文档检查](#9-doclint文档检查)
10. [`@Documented` 与 Javadoc 的关系](#10-documented-与-javadoc-的关系)
11. [常见问题与最佳实践](#11-常见问题与最佳实践)
12. [速查表](#12-速查表)

---

## 1. Javadoc 是什么

“Javadoc”在实际交流中常指三个相关但不同的概念。

### 1.1 文档注释规范

Java 使用 `/** ... */` 编写机器可识别的文档注释：

```java
/**
 * 根据编号查询图书。
 *
 * @param id 图书编号
 * @return 对应的图书
 */
public Book getById(Long id) {
    return null;
}
```

这段内容仍然位于 `.java` 源文件中，作用是描述公开 API 的用途、参数和返回值。

### 1.2 `javadoc` 命令行工具

JDK 自带一个名为 `javadoc` 的程序。它读取 Java 源码中的文档注释和代码声明，然后生成 HTML 文件。

```text
.java 源代码 + /** 文档注释 */
                ↓ javadoc 工具
       可浏览的 HTML API 文档
```

JDK 安装完成后，`javadoc.exe` 通常位于：

```text
%JAVA_HOME%\bin\javadoc.exe
```

### 1.3 生成出来的 API 文档

`javadoc` 工具生成的网站也常被简称为“Javadoc”。例如 Java 标准库在线文档中的 `String`、`List`、`HashMap` 页面，就是 Javadoc 风格的 API 文档。

因此，遇到“Javadoc”一词时，应结合上下文判断它指的是：

| 含义 | 具体所指 |
|------|----------|
| 文档注释 | 源码中的 `/** ... */` |
| 生成工具 | JDK 自带的 `javadoc` 命令 |
| API 文档 | 工具生成的 HTML 网页 |

### 1.4 它解决什么问题

普通代码告诉编译器“程序怎么执行”，Javadoc 主要告诉 API 使用者：

- 一个类负责什么；
- 一个方法做什么；
- 每个参数表示什么；
- 返回什么；
- 可能抛出什么异常；
- API 是否已经过时；
- 应参考哪些相关类或方法。

可以把源码比作机器内部结构，把 Javadoc 比作机器的使用说明书。使用者通常不需要阅读全部实现代码，只需根据 API 文档正确调用公开接口。

---

## 2. 三种 Java 注释的区别

### 2.1 单行注释 `//`

```java
int count = 0;   // 当前图书数量
```

主要供阅读源码的人理解当前代码，不会生成 API 文档。

### 2.2 普通块注释 `/* ... */`

```java
/*
 * 这是一段普通块注释，
 * 可以跨越多行。
 */
```

适合较长的源码说明，但同样不会被标准 Javadoc 工具当成 API 文档注释。

### 2.3 文档注释 `/** ... */`

```java
/**
 * 图书查询服务。
 */
public class BookService {
}
```

它以两个星号开头：`/**`。标准 Javadoc 工具可以识别它，并把内容写入生成的 API 文档。

| 写法 | 主要读者 | Javadoc 工具是否处理 |
|------|----------|:---:|
| `// ...` | 阅读源码的开发者 | ❌ |
| `/* ... */` | 阅读源码的开发者 | ❌ |
| `/** ... */` | API 使用者、IDE、Javadoc 工具 | ✅ |

> 文档注释必须紧邻它所说明的声明，通常放在类、字段、构造方法或方法的正上方。若与目标声明脱离，工具可能无法建立对应关系。

---

## 3. 文档注释的基本结构

一段完整的方法文档通常包含：

```java
/**
 * 根据编号查询图书。
 *
 * <p>编号必须是正整数；找不到图书时抛出异常。</p>
 *
 * @param id 图书编号，不能为 null
 * @return 对应的图书对象
 * @throws IllegalArgumentException 当 id 为 null 或非正数时抛出
 */
public Book getById(Long id) {
    return null;
}
```

可分成两部分：

1. **主体说明**：开头的自然语言段落，概括 API 做什么；
2. **块标签**：以 `@param`、`@return`、`@throws` 等开头的结构化信息。

第一句话尤其重要。Javadoc 会在方法摘要等位置使用首句作为简短描述，因此应直接说明核心行为。

---

## 4. 常用块标签

块标签通常从一行开头书写，每个标签描述一项结构化信息。

### 4.1 `@param`：参数

```java
/**
 * @param keyword 搜索关键词，不能为 null
 * @param limit 最大返回数量，必须大于 0
 */
public List<Book> search(String keyword, int limit) {
    return List.of();
}
```

方法有几个重要参数，通常就写几个对应的 `@param`。参数名必须与方法签名保持一致。

泛型类型参数也可以记录：

```java
/**
 * @param <T> 元素类型
 */
public class Box<T> {
}
```

### 4.2 `@return`：返回值

```java
/**
 * @return 图书总数
 */
public int count() {
    return 0;
}
```

`void` 方法没有返回值，通常不写 `@return`。

### 4.3 `@throws` / `@exception`：异常

```java
/**
 * @throws IllegalArgumentException 当 id 非法时抛出
 * @throws BookNotFoundException 当图书不存在时抛出
 */
public Book getById(Long id) {
    return null;
}
```

`@throws` 与 `@exception` 含义相同，现代代码通常统一使用 `@throws`。

### 4.4 `@deprecated`：过时说明

```java
/**
 * 使用旧规则查询图书。
 *
 * @deprecated 自 2.0 起不再推荐，请使用 {@link #search(String)}。
 */
@Deprecated(since = "2.0", forRemoval = true)
public List<Book> oldSearch(String keyword) {
    return List.of();
}
```

两者分工不同：

- `@Deprecated`：Java 注解，编译器和 IDE 可以识别；
- `@deprecated`：Javadoc 块标签，向读文档的人解释原因和替代方案。

通常二者一起使用。

### 4.5 `@see`：相关参考

```java
/**
 * @see Book
 * @see #getById(Long)
 * @see <a href="https://docs.oracle.com/en/java/">Java 文档</a>
 */
```

`@see` 在文档中生成“另请参阅”一类的关联信息。

### 4.6 其他常见标签

| 标签 | 作用 |
|------|------|
| `@since` | 说明从哪个版本开始提供 |
| `@author` | 记录作者；团队项目是否使用取决于规范 |
| `@version` | 记录版本信息 |
| `@serial` | 描述可序列化字段或格式 |

---

## 5. 常用行内标签

行内标签写在一段文字内部，使用 `{?...}` 形式；Javadoc 标签的准确语法是 `{@标签 内容}`。

### 5.1 `{@code ...}`：显示代码

```java
/**
 * 当参数为 {@code null} 时返回空列表。
 */
```

它会将内容按代码样式显示，并自动处理 `<`、`>` 等容易被 HTML 解释的字符。

### 5.2 `{@link ...}`：链接到 API

```java
/**
 * 详细查询规则见 {@link BookRepository#findByTitle(String)}。
 */
```

可以链接到类、字段、构造方法或方法。

常见形式：

```java
{@link Book}
{@link Book#getTitle()}
{@link BookService#getById(Long)}
{@link BookService#getById(Long) 查询方法}
```

最后一种在链接目标后添加自定义显示文字。

### 5.3 `{@literal ...}`：按普通文字显示

```java
/**
 * 判断条件是 {@literal price < 0}。
 */
```

适合显示包含 `<`、`>`、`&` 等 HTML 特殊字符的普通文本。

---

## 6. 为类、字段、构造方法和方法写文档

下面是一个自包含示例：

```java
package com.example.library;

import java.util.List;

/**
 * 提供图书查询和维护功能。
 *
 * <p>该服务只处理业务规则，数据持久化由仓库层负责。</p>
 *
 * @since 1.0
 */
public class BookService {

    /** 默认单次查询上限。 */
    public static final int DEFAULT_LIMIT = 20;

    /**
     * 创建图书服务。
     */
    public BookService() {
    }

    /**
     * 根据编号查询图书。
     *
     * @param id 图书编号，不能为 null
     * @return 对应的图书
     * @throws IllegalArgumentException 当 id 为 null 时抛出
     */
    public Book getById(Long id) {
        if (id == null) {
            throw new IllegalArgumentException("id 不能为空");
        }
        return null;
    }

    /**
     * 按标题搜索图书。
     *
     * @param keyword 标题关键词
     * @return 匹配的图书列表；没有结果时返回空列表
     */
    public List<Book> search(String keyword) {
        return List.of();
    }
}
```

文档重点应描述调用者需要知道的**契约**，而不是逐行复述实现。

不推荐：

```java
/**
 * 把 id 传给 repository，然后返回结果。
 */
```

更有价值：

```java
/**
 * 根据唯一编号查询图书。
 *
 * @param id 正数图书编号，不能为 null
 * @return 对应的图书
 * @throws BookNotFoundException 当图书不存在时抛出
 */
```

---

## 7. 在 Windows 上生成 API 文档

### 7.1 确认工具可用

在 PowerShell 中运行：

```powershell
java -version
javadoc --version
```

若 `javadoc` 无法识别，应确认安装的是完整 JDK，而不是只有运行环境，并检查 `JAVA_HOME` 与 `PATH`。

### 7.2 为单个源文件生成文档

假设当前目录有 `Book.java`：

```powershell
javadoc -encoding UTF-8 -charset UTF-8 -d docs Book.java
```

参数含义：

| 参数 | 含义 |
|------|------|
| `-encoding UTF-8` | 源文件使用 UTF-8 读取 |
| `-charset UTF-8` | 生成的 HTML 使用 UTF-8 |
| `-d docs` | 把文档输出到 `docs` 目录 |

生成完成后，入口通常是：

```text
docs\index.html
```

### 7.3 按包生成文档

标准 Maven 项目中，源码通常位于 `src/main/java`：

```powershell
javadoc `
  -encoding UTF-8 `
  -charset UTF-8 `
  -d docs `
  -sourcepath src/main/java `
  -subpackages com.example.library
```

这里的 PowerShell 反引号表示命令续行。也可以写成一行：

```powershell
javadoc -encoding UTF-8 -charset UTF-8 -d docs -sourcepath src/main/java -subpackages com.example.library
```

`-subpackages` 会处理指定包及其子包。

### 7.4 外部依赖与类路径

如果源码引用第三方依赖，Javadoc 解析类型时可能需要类路径：

```powershell
javadoc -classpath "lib\*" -d docs -sourcepath src/main/java -subpackages com.example.library
```

Maven 项目通常更适合使用 Maven Javadoc Plugin，由 Maven 统一处理依赖类路径。学习基础机制时，先掌握 JDK 原生命令即可。

---

## 8. 可见性与生成范围

标准 Javadoc 工具默认主要生成 `public` 和 `protected` API。可以通过选项控制范围：

| 选项 | 生成范围 |
|------|----------|
| `-public` | 只包含 `public` |
| `-protected` | 包含 `public`、`protected`；标准工具默认值 |
| `-package` | 再包含包级可见成员 |
| `-private` | 包含所有成员，包括 `private` |

例如生成全部成员：

```powershell
javadoc -private -encoding UTF-8 -charset UTF-8 -d docs Book.java
```

API 文档通常面向调用者，因此公开库一般不需要展示内部 `private` 实现。学习或内部审查时可以使用 `-private`。

---

## 9. DocLint：文档检查

现代 Javadoc 工具包含 DocLint，用于检查文档注释中的常见问题，例如：

- HTML 标签没有闭合；
- `@param` 参数名不存在；
- 错误的链接目标；
- 不合法的文档结构；
- 部分可访问性问题。

例如方法参数叫 `id`，文档却写成：

```java
/**
 * @param bookId 图书编号
 */
public Book getById(Long id) {
    return null;
}
```

工具可能报告 `bookId` 与实际参数不匹配。

应优先修正文档问题。确有特殊需求时，可以通过 `-Xdoclint` 相关选项调整检查，但不应把关闭检查作为默认解决方式。

```powershell
javadoc -Xdoclint:none -d docs Book.java
```

该命令关闭 DocLint，只适合临时排查或处理无法立即修复的旧文档。

---

## 10. `@Documented` 与 Javadoc 的关系

`@Documented` 是一个元注解，用于定义“某个注解是否应出现在被标记元素的 Javadoc 中”。

```java
@Documented
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface ImportantApi {
    String reason();
}
```

使用：

```java
@ImportantApi(reason = "会永久删除数据")
public void deleteUser() {
}
```

因为 `ImportantApi` 的定义上有 `@Documented`，生成 `deleteUser()` 的 API 文档时，Javadoc 会展示这个注解。

三个元注解的分工：

| 元注解 | 控制的问题 |
|--------|------------|
| `@Documented` | Javadoc 是否展示该注解 |
| `@Target` | 注解能贴在哪些程序元素上 |
| `@Retention` | 注解保留到哪个生命周期阶段 |

`@Documented` 不会让注解产生运行时业务行为，也不会改变反射可见性。

---

## 11. 常见问题与最佳实践

### 11.1 文档注释必须是 `/**`

```java
/* 普通块注释，不会生成 API 文档 */

/** 文档注释，会被 Javadoc 识别 */
```

### 11.2 文档应描述契约而不是复述代码

应重点说明：输入约束、返回语义、异常、边界情况、副作用和线程安全等调用者需要知道的信息。

### 11.3 文档必须随代码同步维护

错误文档通常比没有文档更危险。修改方法参数、返回行为或异常契约时，应同步更新 Javadoc。

### 11.4 使用 `{@code}` 展示代码

不推荐：

```java
/** 当 value < 0 时抛出异常。 */
```

推荐：

```java
/** 当 {@code value < 0} 时抛出异常。 */
```

### 11.5 使用 `{@link}` 建立可跳转关联

```java
/**
 * 具体规则见 {@link BookValidator#validate(Book)}。
 */
```

比只写类名或方法名更利于导航和重构检查。

### 11.6 不要记录容易腐烂的信息

源代码已有的信息无需机械重复，例如“getter 返回字段”“setter 设置字段”。优先记录无法仅从签名看出的约束和语义。

### 11.7 中文乱码

Windows 上生成中文文档时，显式指定：

```powershell
javadoc -encoding UTF-8 -charset UTF-8 -d docs Book.java
```

如果源文件并非 UTF-8，应将 `-encoding` 改成真实编码；长期建议统一项目源码为 UTF-8。

---

## 12. 速查表

### 注释类型

| 写法 | 用途 |
|------|------|
| `//` | 单行源码注释 |
| `/* ... */` | 多行源码注释 |
| `/** ... */` | Javadoc 文档注释 |

### 常用块标签

| 标签 | 用途 |
|------|------|
| `@param name 描述` | 方法参数 |
| `@param <T> 描述` | 泛型类型参数 |
| `@return 描述` | 返回值 |
| `@throws Type 描述` | 可能抛出的异常 |
| `@deprecated 描述` | 过时原因和替代方案 |
| `@see 引用` | 相关 API |
| `@since 版本` | 首次提供的版本 |
| `@author 作者` | 作者信息 |
| `@version 版本` | 版本信息 |

### 常用行内标签

| 标签 | 用途 |
|------|------|
| `{@code text}` | 代码样式并转义特殊字符 |
| `{@link Target}` | 生成到 API 的链接 |
| `{@literal text}` | 按普通文本展示特殊字符 |

### 常用命令

```powershell
# 查看版本
javadoc --version

# 单文件生成
javadoc -encoding UTF-8 -charset UTF-8 -d docs Book.java

# 按包递归生成
javadoc -encoding UTF-8 -charset UTF-8 -d docs -sourcepath src/main/java -subpackages com.example.library

# 包含 private 成员
javadoc -private -encoding UTF-8 -charset UTF-8 -d docs Book.java
```

---

## 延伸学习

- Java 标准库 API 文档：观察 `String`、`List`、`Map` 的文档结构。
- Maven Javadoc Plugin：在 Maven 生命周期中统一生成项目 API 文档。
- Doclet API：自定义 Javadoc 的输出形式和处理逻辑。
- Java 模块系统中的 `module-info.java` 文档。

---

*Javadoc 是“源码中的结构化说明 + JDK 生成工具 + HTML API 文档”的完整体系。高质量文档应描述调用契约，而不是机械复述实现。*
