# Maven 详解

> 本文档系统讲解 Maven——Java 生态最重要的项目构建与依赖管理工具。
> 面向有 C/C++ 基础、Java 语法已掌握、未接触过工程化构建工具的学习者。
> 前置：见《Java语言基础详解.md》《Java面向对象详解.md》《Java常用核心类详解.md》《Java反射与注解详解.md》。
> 环境：Windows 11、JDK 24、PowerShell。
>
> **为什么要学 Maven**：Spring Boot 项目从创建、编译、打包到运行，全程由 Maven 驱动。
> 看懂 `pom.xml`、理解依赖从哪来、命令在做什么，是进入 Spring Boot 前必须补上的一环。

## 目录

1. [Maven 是什么](#1-maven-是什么)
   - 1.1 [三层身份：构建工具、依赖管理、项目规范](#11-三层身份构建工具依赖管理项目规范)
   - 1.2 [没有 Maven 之前：三大痛点](#12-没有-maven-之前三大痛点)
   - 1.3 [Maven 与 javac 的关系：编排而非替代](#13-maven-与-javac-的关系编排而非替代)
   - 1.4 [与 C/C++ 的 Make/CMake 类比](#14-与-cc-的-makecmake-类比)
2. [安装与配置](#2-安装与配置)
3. [pom.xml 与坐标](#3-pomxml-与坐标)
4. [构建生命周期](#4-构建生命周期)
5. [依赖管理](#5-依赖管理)
6. [仓库体系](#6-仓库体系)
7. [标准目录结构](#7-标准目录结构)
8. [常用命令速查](#8-常用命令速查)
9. [常见坑与最佳实践](#9-常见坑与最佳实践)

---

## 1. Maven 是什么

### 1.1 三层身份：构建工具、依赖管理、项目规范

Maven 是 Apache 软件基金会的一个开源项目，通常被叫作“构建工具（build tool）”。实际上它同时扮演三个角色：

| 身份 | 解决的问题 | 类比 |
|------|------------|------|
| **构建工具** | 把源码变成可运行/可分发的产物（编译、测试、打包） | C/C++ 的 Make / CMake |
| **依赖管理工具** | 自动下载第三方库并管理版本 | 操作系统里的软件包管理器 |
| **项目规范** | 统一项目目录结构和构建流程 | 公司统一的文档模板 |

这三个角色可以用一个生活类比串起来：装修一套房子。

- 自己买建材、自己找施工队、每套房子的水电走线都各画各的 → 手工作坊式开发；
- Maven 则像一家装修公司：统一建材采购（依赖管理）、统一施工流程（构建工具）、统一交付标准（项目规范）。

Maven 的名字来自意第绪语，原意是“知识的积累者”，本义就是“把散乱的东西收集整理起来”。

### 1.2 没有 Maven 之前：三大痛点

#### 痛点一：手动编译越来越痛苦

在《Java反射与注解详解.md》的迷你 IoC 练习中，编译 6 个文件用的是：

```powershell
javac -encoding UTF-8 Component.java Inject.java UserService.java OrderService.java MiniIoC.java SingletonTest.java
```

真实项目有几百上千个源文件，分布在多层包目录下，还要处理：

- 编译顺序和文件之间的依赖关系；
- 统一的编码、JDK 版本、警告级别等参数；
- 编译后再执行单元测试；
- 最后把所有 `.class` 文件打包成 `.jar` 或 `.war`。

每一条手动做一遍都容易出错，而且换一台机器又要重新来一遍。

#### 痛点二：依赖地狱（jar hell）

一个 Spring Boot 项目动辄依赖几十个第三方库。手动管理意味着：

- 逐个去官网下载 `.jar` 文件；
- 记住每个 jar 依赖的其它 jar（传递依赖）；
- 处理版本冲突：A 库要 `spring-core 5.3`，B 库要 `spring-core 6.0`，该听谁的；
- 编译时和运行时使用的 classpath 都要手动维护。

这套组合拳在 Java 圈有专门的名字：**依赖地狱（dependency hell / jar hell）**。

Maven 的做法是：开发者只在配置文件中声明“我需要什么库、什么版本”，Maven 自动下载该库及其所有传递依赖，并按照规则解决版本冲突。

#### 痛点三：项目结构不统一

没有统一规范时，两个项目的目录结构可能完全不同：

```text
项目 A                      项目 B
├── src/                     ├── code/
├── libs/                    ├── 源码/
├── 输出/                    ├── bin/
└── 说明.txt                 └── 项目说明.docx
```

新人接手一个项目要先摸清目录，构建命令也各不相同。

Maven 规定了**约定优于配置（Convention over Configuration）**的标准目录结构，所有 Maven 项目长得一样：

```text
项目根目录
├── pom.xml               ← 项目描述文件
└── src/
    ├── main/
    │   ├── java/         ← 正式源码
    │   └── resources/    ← 配置文件
    └── test/
        ├── java/         ← 测试源码
        └── resources/    ← 测试配置
```

开发者不用写配置指定“源码在哪、输出到哪”，因为大家默认都知道。

### 1.3 Maven 与 javac 的关系：编排而非替代

Maven **不是**一个编译器。Java 编译仍然由 `javac` 完成，打包由 `jar` 工具完成，测试由测试框架完成。

Maven 的角色是**总指挥（编排者）**：

```text
开发者输入：mvn compile
              ↓
Maven 解析 pom.xml，确定编译参数和 classpath
              ↓
Maven 调用 javac 编译源码
              ↓
Maven 报告结果
```

类比：Maven 是总包工头，`javac` 是具体施工的工人。工头不亲自砌墙，但他决定什么时候、按什么顺序、用什么材料砌墙。

### 1.4 与 C/C++ 的 Make/CMake 类比

有 C/C++ 背景的学习者可以用这张表快速定位：

| 概念 | C/C++ | Java + Maven |
|------|-------|--------------|
| 编译单个文件 | `gcc -c main.c` | `javac Main.java` |
| 构建自动化 | Makefile / CMake | Maven |
| 链接第三方库 | 手动下载源码或 `.lib/.a/.so` | Maven 自动下载 `.jar` |
| 依赖版本管理 | 通常手动（或 Conan/vcpkg） | Maven 自动管理 |
| 统一项目结构 | 无强制标准 | Maven 标准目录结构 |
| 构建描述文件 | `Makefile` / `CMakeLists.txt` | `pom.xml` |

区别在于：

- Make/CMake 主要解决“怎么编译”；
- Maven 在“怎么编译”之外，还内置解决了“依赖从哪来、版本怎么管、项目怎么组织”。

因此 Java 生态的 Maven 更像是 **CMake + vcpkg/Conan + 项目模板** 三合一。

### 1.5 核心概念预告

后续章节会展开四个核心概念，先在这里混个脸熟：

| 概念 | 一句话解释 | 类比 |
|------|-----------|------|
| `pom.xml` | 项目描述文件，Maven 的一切入口 | CMakeLists.txt / 项目档案 |
| 坐标（GAV） | 每个库的唯一标识：groupId + artifactId + version | 全球唯一的身份证号 |
| 仓库（repository） | 存放 jar 的地方：本地仓库 + 中央仓库 | 家门口的储物柜 + 网上建材城 |
| 生命周期（lifecycle） | 一组标准化的构建阶段：compile → test → package | 标准施工流程 |

---

## 2. 安装与配置

### 2.1 检查 Maven 是否可用

在 PowerShell 中运行：

```powershell
mvn -v
```

若能输出版本信息则说明安装成功。一台已装好的机器（Windows 11 + JDK 24）的输出示例：

```text
Apache Maven 3.9.16 (2bdd9fddda4b155ebf8000e807eb73fd829a51d5)
Maven home: D:\apache-maven\apache-maven-3.9.16
Java version: 24, vendor: Oracle Corporation, runtime: C:\Program Files\Java\jdk-24
Default locale: zh_CN, platform encoding: UTF-8
OS name: "windows 11", version: "10.0", arch: "amd64", family: "windows"
```

逐行解读：

| 行 | 含义 |
|----|------|
| `Apache Maven 3.9.16 (...)` | Maven 自身的版本号（括号里是源码提交哈希） |
| `Maven home: ...` | Maven 的安装目录，后续讲的 `bin`、`conf` 都在这里 |
| `Java version: 24 ...` | Maven **运行在哪个 JDK 上** |
| `Default locale ... platform encoding ...` | 地区和平台编码 |
| `OS name ...` | 操作系统信息 |

第 3 行是理解 Maven 本质的关键：**Maven 本身就是一个 Java 程序**。

- 它必须有 JDK 才能运行（不是 JRE）；
- 它自己跑在一个 JVM 里，用 `javac` 编译你的代码时又是另一个进程；
- 因此 JDK 版本必须与 Maven 兼容（Maven 3.9 要求 Java 8+，而 Spring Boot 3 要求 JDK 17+，实际由项目决定）。

### 2.2 Maven 安装目录结构

以 `D:\apache-maven\apache-maven-3.9.16` 为例：

```text
apache-maven-3.9.16/
├── bin/          ← mvn 命令本体（Windows 下是 mvn.cmd 批处理）
├── conf/
│   └── settings.xml   ← 全局配置文件（镜像、本地仓库位置）
├── lib/          ← Maven 自身运行所需的 jar
├── boot/         ← 引导加载相关
└── LICENSE、README.txt 等
```

三个核心目录：

| 目录 | 作用 | 类比 |
|------|------|------|
| `bin/` | 存放 `mvn` 命令 | 厨房里的出餐口 |
| `conf/settings.xml` | 全局配置 | 餐厅的总菜单 |
| `lib/` | Maven 自己依赖的 jar | 厨房里的锅碗瓢盆 |

`mvn` 命令本质是一个**批处理脚本**：设置 classpath，然后执行 `java ... org.codehaus.plexus.classworlds.launcher.Launcher ...` 启动 Maven 主程序。

### 2.3 环境变量

| 变量 | 作用 | 是否必需 |
|------|------|:---:|
| `MAVEN_HOME`（或旧名 `M2_HOME`） | 指向 Maven 安装目录 | 不严格必需 |
| `PATH` 中加入 `%MAVEN_HOME%\bin` | 让任意目录都能直接敲 `mvn` | **必需**（否则每次要写完整路径） |
| `JAVA_HOME` | 指向 JDK 安装目录 | **必需**（Maven 靠它找 java 和 javac） |

验证方法：`mvn -v` 能正常输出即说明配置正确。

### 2.4 两个配置文件：全局与用户

`settings.xml` 有两个层级，按「用户覆盖全局」合并：

| 层级 | 位置 | 作用范围 |
|------|------|----------|
| 全局配置 | `Maven安装目录\conf\settings.xml` | 这台机器上所有项目、所有用户 |
| 用户配置 | `C:\Users\<用户名>\.m2\settings.xml` | 仅当前用户（默认不存在，需要手动创建） |

日常使用推荐改**用户级**配置：不动安装目录、升级 Maven 版本时配置不丢失。

### 2.5 本地仓库

Maven 下载下来的所有 jar 都缓存在**本地仓库**，默认位置：

```text
C:\Users\<用户名>\.m2\repository\
```

生活类比：中央仓库是网上建材城，本地仓库是家门口的储物柜——第一次买的材料放进储物柜，以后再用直接从储物柜拿，不用每次都跑建材城。

本地仓库位置可通过 `settings.xml` 修改：

```xml
<localRepository>D:\maven-repo</localRepository>
```

### 2.6 镜像配置（国内网络加速）

默认情况下 Maven 从 Maven 中央仓库下载依赖：

```text
https://repo.maven.apache.org/maven2
```

国内网络直连可能较慢。常用做法是在 `settings.xml` 配置阿里云镜像：

```xml
<mirrors>
    <mirror>
        <id>aliyunmaven</id>
        <mirrorOf>central</mirrorOf>
        <name>阿里云公共仓库</name>
        <url>https://maven.aliyun.com/repository/public</url>
    </mirror>
</mirrors>
```

逐项解读：

| 标签 | 含义 |
|------|------|
| `<mirror>` | 声明一个镜像 |
| `<id>` | 镜像的唯一名字 |
| `<mirrorOf>central</mirrorOf>` | 拦截哪些仓库的请求。`central` = 只镜像中央仓库；`*` = 镜像所有仓库 |
| `<url>` | 镜像的实际地址 |

生效机制：Maven 本想去中央仓库下载 → 发现 `central` 被镜像拦截 → 改道去阿里云地址下载 → 结果照常缓存进本地仓库。**镜像只是换了个取货渠道，本地仓库的缓存逻辑不变。**

### 2.7 本机实测：镜像已配置并生效（2026-09-12）

本机已在**用户级**创建 `C:\Users\belgnas\.m2\settings.xml`（安装目录的 `conf\settings.xml` 保持出厂模板**不动**）：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0"
          xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
          xsi:schemaLocation="http://maven.apache.org/SETTINGS/1.0.0
                              https://maven.apache.org/xsd/settings-1.0.0.xsd">

  <mirrors>
    <mirror>
      <id>aliyun-public</id>
      <name>阿里云公共仓库</name>
      <url>https://maven.aliyun.com/repository/public</url>
      <mirrorOf>central</mirrorOf>
    </mirror>
  </mirrors>

</settings>
```

> `<id>` 可以自定义（上一节示例里叫 `aliyunmaven`，本机叫 `aliyun-public`）——它只是这个镜像在本地的名字，但**会被写进下面的"进货单"**，所以起个有意义的名字更好。
> 这里没有写 `<localRepository>`，即保持默认的 `C:\Users\belgnas\.m2\repository`。
> 📌 本机**最终使用的是学习者亲手写的最小版**（id `my-aliyun-public`、不写命名空间、11 行），功能与上面的写法完全等价——见 §2.8 的实测结论。

**验证方式**（「文件存在」不等于「生效」，要看到 Maven 真的改道）：

```powershell
mvn dependency:get -Dartifact=junit:junit:4.13.2
```

真实输出（节选）：

```text
[INFO] Downloading from aliyun-public: https://maven.aliyun.com/repository/public/org/apache/maven/plugins/maven-dependency-plugin/3.7.0/maven-dependency-plugin-3.7.0.jar
[INFO] Downloaded  from aliyun-public: ... (207 kB at 1.2 MB/s)
```

下载完成后，构件落在本地仓库：

```text
C:\Users\belgnas\.m2\repository\junit\junit\4.13.2\
├── junit-4.13.2.jar          384 KB
├── junit-4.13.2.pom
└── _remote.repositories      ← "进货单"：记录这个构件是从哪个远程仓库来的
```

**一个能看穿「镜像与缓存是两件事」的证据** —— 对比 `_remote.repositories` 的内容：

| 构件 | 缓存时间 | 进货单内容 |
|------|---------|-----------|
| `junit-4.13.2`（本次下载） | 2026-09-12 | `junit-4.13.2.jar>aliyun-public=`<br>`junit-4.13.2.jar>central=` |
| `aopalliance-1.0`（旧缓存） | 2026-04-14 | `aopalliance-1.0.jar>central=` |

旧缓存只记着 `central` —— 说明这台机器以前是**直连中央仓库**的；新构件记着 `aliyun-public`，证明镜像确实生效了。

**本地仓库缓存的是「构件本身」，远程仓库只是「进货渠道」**；换镜像不会让已缓存的内容失效。

也正因如此，换镜像后会看到下面这类提示（**不是错误**）：

```text
[INFO] Artifact ... is present in the local repository, but cached from a remote
       repository ID that is unavailable in current build context, verifying that
       is downloadable from [aliyun-public (https://maven.aliyun.com/repository/public, default, releases)]
```

含义是：本地已有旧缓存，但它记录的来源（`central`）与当前生效的仓库（`aliyun-public`）对不上，Maven 便去阿里云核对一次「还能不能下载到」。核对通过后照常使用本地缓存，不会重新下载整份。

### 2.8 XML 命名空间：头几行那串网址到底是什么

官方模板的 `settings.xml` 开头是这样的：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0"
          xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
          xsi:schemaLocation="http://maven.apache.org/SETTINGS/1.0.0
                              https://maven.apache.org/xsd/settings-1.0.0.xsd">
```

#### 2.8.1 为什么 XML 需要"命名空间"

XML 允许任何人自定义标签，于是同名标签可能来自不同体系——**同名不同义**。

这和 C++ 遇到的问题完全同源：

```cpp
std::vector<int> a;      // 标准库的 vector
mylib::vector<int> b;    // 某个第三方库自己的 vector
// 若没有 namespace，两个 vector 必然冲突
```

XML 的解法与之同理：给一批标签挂一个**全局唯一的标识符**，这个标识符就是**命名空间（namespace）**。

```xml
<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0">
<!-- 自此开始，所有【无前缀】的标签都属于 "Maven settings 1.0.0" 这套词汇表 -->
```

> **关键认知：命名空间的值是一个「名字」，不是一个「网址」。**
> 写成 `http://...` 只是行业惯例——因为**域名天然全球唯一**，用自己掌控的域名就不会与别人撞名。
> **Maven 永远不会去访问这个地址。**
>
> 这跟 Java 包名是同一个思路：`package com.example.library;` 用**域名倒序**，目的同样是"全球唯一、不撞名"。

#### 2.8.2 三个属性各管一件事

| 属性 | 类型 | 作用 |
|------|------|------|
| `xmlns="..."` | **默认命名空间声明** | 声明本元素及其**无前缀**子元素都属于该命名空间。所以 `<settings>`、`<mirrors>`、`<mirror>` 自动归入 Maven 的词汇表 |
| `xmlns:xsi="..."` | **带前缀的命名空间声明** | 把前缀 `xsi` 绑定到 W3C 的 XML Schema Instance 命名空间。因为 `xsi:*` 属性**不属于 Maven**，而是 W3C 定义的标准属性族，必须用前缀区分开 |
| `xsi:schemaLocation="..."` | **schema 位置提示** | 告诉校验工具：**哪个命名空间的规则**、以及**规则文件（XSD）在哪** |

`xsi:schemaLocation` 的值是**成对**出现的，读法是"两两一组"：

```text
http://maven.apache.org/SETTINGS/1.0.0            ← 第一组：命名空间 URI
https://maven.apache.org/xsd/settings-1.0.0.xsd   ← 第一组：对应的 XSD 文件位置
（后面还可以继续跟第二组、第三组……）
```

类比：默认命名空间像 C++ 的 `using namespace maven;`；`xsi:` 前缀像给另一个命名空间起别名 —— `namespace xsi = w3c::schema_instance;`。直觉上都是"**用限定名区分不同家族的成员**"。

#### 2.8.3 那 Maven 为什么不校验它

因为 **Maven 解析 `settings.xml` 时只按标签名匹配**，不做命名空间校验。实测（Maven 3.9.16 / JDK 24，用 `-s` 指定探针文件）：

| 探针 | 结果 |
|------|------|
| 完全不写命名空间 | ✅ Maven 正常读取，镜像生效 |
| 命名空间**故意写错** | ✅ **照样正常读取**，镜像同样生效 |

所以这三行的真实用户**不是 Maven，而是编辑器与校验工具**：VS Code 的 XML 插件、IDEA、`xmllint` 等拿到 XSD 之后，才知道 `<settings>` 里允许出现哪些标签、层级如何、属性怎么写——**于是敲 `<` 有补全、标签拼错会标红**。

编辑器拿到 XSD 之后，具体能得到这些能力：

| 能力 | 举例 |
|------|------|
| **标签补全** | 在 `<mirror>` 里敲 `<`，只列出该位置合法的标签 |
| **拼写 / 大小写校验** | `<mirrorof>` 当场标红（正对应本文探针 A 那个错误） |
| **必填项校验** | 少了 `<mirrorOf>` 时提示"缺少必需元素" |
| **取值与类型提示** | 枚举型元素给出合法值；属性格式（如 URL）被检查 |
| **悬停文档** | XSD 里的 `xs:annotation` 会显示成鼠标悬停说明——**XSD 本身就是官方文档的载体** |
| **结构树 / 折叠导航** | 知道元素层级，才能在大纲视图里折叠与跳转 |

> 编辑器一般**不会每敲一个字就联网**：IDEA 内置了大量常见 schema，VS Code 的 XML 插件也会把取到的 schema 缓存在本地。

#### 2.8.4 顺带一个更一般的判断：什么时候"静默失败"，什么时候"立刻报错"

把学过的两件事对照起来看：

| 机制 | 谁在读声明 | 什么时候读 | 出错表现 |
|------|-----------|-----------|---------|
| **Maven 读 `settings.xml`** | Maven 内置的**强类型结构模型** | **启动 / 解析期** | 缺必填项 → **立刻 ERROR，进程退出** |
| **注解 + 反射**（如 `@Retention` 配错） | 框架在**运行期**用反射读 | **运行期** | 读不到 → **静默失效**，不报错 |

判断标准就三条：**谁在读这份声明、它在什么时候读、它有多严格。**

> 这也解释了探针 A 的一个细节：`Unrecognised tag: 'mirrorof'` 只是 **WARNING**（未知标签被忽略），真正致命的是它**间接导致必填项 `mirrorOf` 缺失**（ERROR）。所以"Maven 到底宽松还是严格"，取决于你问的是哪一层。

再把"Maven 这一层"细分成四档，就得到完整画像（四档全部有实测支撑）：

| 档 | 例子 | Maven 的反应 | 失败时机 |
|----|------|-------------|---------|
| **完全不看** | 命名空间 `xmlns` 写错 | 无视 | —— |
| **警告级** | 未知标签 `<mirrorof>` | `[WARNING] Unrecognised tag`，忽略该标签 | 解析期（仅警告） |
| **硬错误** | 缺必填字段（没有 `<mirrorOf>`） | `[ERROR] ... is missing` → **进程退出** | 解析期 |
| **照单全收** | 值不合法（`<url>这不是一个网址</url>`）；语义无意义（`<mirrorOf>胡写模式</mirrorOf>`） | 原样接受并拿去用 | **使用时**才炸，或**永远静默** |

**一句话结论：Maven 管「结构契约」很严，管「值的对错」很松。**

> 实用推论：镜像地址写错时，症状往往不是"配置错误"，而是**下载失败 / 超时 / 取不到构件**——因为 Maven 压根没校验 `<url>` 的值。所以排查配置类问题的第一个动作永远是：**先确认它实际用了哪个地址**（`mvn help:effective-settings`，探针 D 的输出里就能看到那个非法地址被原样打印出来）。

#### 2.8.5 结论：到底写不写

| 场景 | 建议 |
|------|------|
| 只想让 Maven 能跑 | 可以不写（本机 `settings.xml` 就是最小版） |
| 用编辑器写、想要补全与拼写检查 | **写** —— 这是唯一实际收益 |
| 与团队规范/教程保持一致 | 写，免得别人以为你抄漏了 |
| 交给 `xmllint` 或 CI 做 XML 校验 | **必须写**，否则校验器找不到规则文件 |

---

## 3. pom.xml 与坐标

> 本章对应 **Step 0 第三小步**。当前项目根：`AI_backend_development\book-api\`。

### 3.1 pom.xml 是什么

`pom` = **P**roject **O**bject **M**odel（项目对象模型），是 Maven 认识一个项目的**唯一入口**，同时扮演三个角色：

| 角色 | 内容 | 对应 pom 里的部分 |
|------|------|------------------|
| **身份证** | 我叫什么 | `groupId` / `artifactId` / `version` |
| **说明书** | 我要用别人的什么 | `<dependencies>`（第 4 章） |
| **施工图** | 我要怎么被构建、打包 | `<build>`、插件、生命周期（第 6 章） |

**Maven 只认「当前工作目录」下的 `pom.xml`**。但"没有 pom"的后果**分两种情况**（实测）：

| 命令类型 | 例子 | 没有 pom 时 |
|---------|------|------------|
| **生命周期阶段** | `mvn validate`、`compile`、`package` | ❌ **明确报错并退出**：<br>`The goal you specified requires a project to execute but there is no POM in this directory (...). Please verify you invoked Maven from the correct directory.` |
| **独立插件目标** | `dependency:get`、`help:effective-settings` | ⚠️ **用桩项目照常执行**，可能"成功"：<br>`Building Maven Stub Project (No POM)` / `org.apache.maven:standalone-pom` |

差异的原因：插件目标本来就可以脱离项目运行（比如"帮我下载一个 jar"），所以 Maven 不能因为没 pom 就崩；而生命周期阶段是"对项目做的事"，没有项目自然无从谈起。

> **诊断习惯**：每次跑 `mvn`，先扫一眼输出头部的项目名——
> `Building <你的名字> <版本>` = 读到了你的 pom；`Building Maven Stub Project (No POM)` = 它在拿桩项目糊弄你。
> 需要跨目录运行时，用 `mvn -f <pom 文件路径>` 显式指定。

```text
[INFO] Building Maven Stub Project (No POM) 1
[INFO] ------------------< org.apache.maven:standalone-pom >-------------------
```

### 3.2 坐标（GAV）：唯一地指认一个构件

世界上有几百万个 jar，"我要哪一个"必须能**唯一**表达。这就是 GAV 三要素：

| 坐标 | 含义 | 例子 |
|------|------|------|
| **g**roupId | 谁家的（组织 / 项目组） | `org.apache.commons` |
| **a**rtifactId | 叫什么（具体项目 / 模块） | `commons-lang3` |
| **v**ersion | 第几版 | `3.14.0` |

**坐标 → 本地仓库路径**是一一映射的（§2.5 已见过实物）：

| 坐标 | 映射到路径 |
|------|-----------|
| `groupId` | `org.apache.commons` → `repository\org\apache\commons\`（**点换成目录分隔符**） |
| `artifactId` | → `repository\org\apache\commons\commons-lang3\` |
| `version` | → `repository\org\apache\commons\commons-lang3\3.14.0\` |
| 构件文件 | → `commons-lang3-3.14.0.jar` |

**groupId 为什么长成反向域名的样子？** 与 §2.8.1 的 XML 命名空间、Java 包名是同一招——**反向域名保全球唯一**：

| 场景 | 唯一标识 | 手段 |
|------|---------|------|
| XML 命名空间 | `http://maven.apache.org/SETTINGS/1.0.0` | 反向域名 |
| Java 包名 | `com.example.library` | 反向域名 |
| **Maven groupId** | `org.apache.commons`（= `commons.apache.org`） | **反向域名** |

**个人项目没有自己的域名怎么办**：用你**真实拥有**的命名空间。例如 GitHub 用户名是 `belgnas`，可以写 `io.github.belgnas`（即 `github.com/belgnas` 的反向）。

> 反面例子：`com.example` 的含义是"示例占位符"，不指向任何真实组织，不该出现在真实项目里。

**真实世界的 groupId 长什么样**（全部取自本机 `~/.m2/repository` 的实际目录）：

| 形态 | 真实例子 | 段数 | 说明 |
|------|---------|------|------|
| 单段 | `junit` | 1 | 早期项目/小项目并不强制反向域名 |
| 单段 + 横线 | `commons-io` | 1 | Apache Commons 早期风格（groupId 与 artifactId 同名） |
| 反向域名（可反推归属） | `ch.qos` | 2 | `qos.ch` → 瑞士（Logback 作者所在） |
| 反向域名 | `com.baomidou` | 2 | MyBatis-Plus |
| 反向域名（更深一层） | `com.fasterxml.jackson` | 3 | Jackson |
| 反向域名 | `org.springframework.boot` | 3 | **本项目 Step 1 之后要用到的** |
| 官方插件 | `org.apache.maven.plugins` | 4 | Maven 自己的插件 |

两个要点：

1. **groupId 通常与 Java 包名前缀一致**，但不是必须——它是"归属声明"，不是"代码结构"。
2. **它唯一的硬性职责是保证 `artifactId` 不撞名**：全世界有几百个项目叫 `common`、`core`、`utils`，靠 groupId 才能区分是"谁家的 core"。

### 3.3 最小可用的 pom

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
                             https://maven.apache.org/xsd/maven-4.0.0.xsd">

  <modelVersion>4.0.0</modelVersion>

  <groupId>io.github.belgnas</groupId>
  <artifactId>book-api</artifactId>
  <version>0.0.1-SNAPSHOT</version>

</project>
```

逐行解释：

| 行 | 内容 | 说明 |
|----|------|------|
| 1 | `<?xml version="1.0" encoding="UTF-8"?>` | 编码声明 |
| 2–5 | `<project xmlns=...>` | 根元素 + 命名空间 + schemaLocation。**与 `settings.xml` 是同一套机制**（§2.8），只是词汇表换成 `POM/4.0.0`；按 §2.8.3 的实测，这几行对 Maven 运行可选，写了是为了编辑器补全与校验 |
| 7 | `<modelVersion>4.0.0</modelVersion>` | **pom 这份文件格式的版本**，固定值，照写 |
| 9 | `<groupId>` | 谁家的（反向域名） |
| 10 | `<artifactId>` | 叫什么。会成为构件文件名的一部分，也是 Spring Initializr 生成目录的默认名 |
| 11 | `<version>` | **你的项目**的版本 |
| 13 | `</project>` | 闭合 |

> `packaging` 可以不写，默认即 `jar`。

**最容易混的一对：**

| 元素 | 指的是什么 | 值 |
|------|-----------|-----|
| `modelVersion` | **pom 文件格式**的版本 | 固定 `4.0.0` |
| `version` | **你的项目**的版本 | 自定，如 `0.0.1-SNAPSHOT` |

### 3.4 version 里的 `SNAPSHOT` 是什么

`0.0.1-SNAPSHOT` 读作"开发中的 0.0.1"：**同一个版本号允许被后续构建覆盖**。相对地，发布版本（如 `0.0.1`）一经发布内容就不再改变。Spring Initializr 生成的新项目默认就写 `0.0.1-SNAPSHOT`。此处只需记住形状，依赖管理与版本策略留到第 4 章。

**`SNAPSHOT` 不是 Maven 自动追加的后缀**，而是**你写在 `<version>` 里的字符串的一部分**。

`finalName`（产物文件名，默认 = `artifactId` + `-` + `version`）会**原样**反映你写的 version：

| 你写的 `<version>` | 产物文件名 |
|-------------------|-----------|
| `0.0.1-SNAPSHOT` | `book-api-0.0.1-SNAPSHOT.jar` |
| `1.0.0` | `book-api-1.0.0.jar` |
| `1.0.0-SNAPSHOT` | `book-api-1.0.0-SNAPSHOT.jar` |
| `2.0` | `book-api-2.0.jar` |

> 换句话说：**要让产物是快照版，必须自己把 `-SNAPSHOT` 写进 version**；把它去掉，Maven 就当它是发布版。

**版本号里哪些词有特殊含义？**（实测：直接用 Maven 自带的 `ComparableVersion` 比较，JDK 24 + Maven 3.9.16）

| 档 | 词 | 相对正式版 `1.0.0` 的位置 |
|----|----|--------------------------|
| **预发布词**（更小） | `alpha` < `beta` < `milestone` < `rc` / `cr` < `snapshot` | 排在正式版**之前** |
| **正式版等价词**（相等） | `ga`、`final`、`release` | 与正式版**完全相等** |
| **服务包**（更大） | `sp` | 排在正式版**之后** |
| **任意其他词** | 例如 `zhangsan`、`20240101.120000-1` | 排在正式版**之后**（不认识的词**不会变小**） |

实测样例：

```text
1.0.0.Final    ==  1.0.0        Final 属正式版等价词，且大小写不敏感
1.0.0.GA       ==  1.0.0
1.0.0.RELEASE  ==  1.0.0
1.0.0-snapshot <   1.0.0        小写 snapshot 一样认得
1.0.0-rc1      <   1.0.0
1.0.0-sp       >   1.0.0
1.0.0-zhangsan >   1.0.0        ⚠️ 不认识的词排到正式版之后
2.0            ==  2.0.0        末尾的 0 被忽略
```

**两个必须记住的结论**：

1. **`SNAPSHOT` 是唯一带「行为语义」的词**——它让 Maven 把这个版本视为**可变**（会去远程查有无更新、部署时可覆盖）。其他所有词**只影响排序，或纯属装饰**。
2. **版本里其余内容 Maven 不校验**，你写什么它都收；但"随便写"有代价：**不认识的词会被排到正式版之后**，可能打乱依赖仲裁时"哪个更新"的判断。
   **实践建议：发布版就写 `1.0.0`，不加修饰词。**

### 3.5 目录布局与 `target/`

```text
AI_backend_development\        ← 笔记与文档
└── book-api\                  ← 【项目根】以后所有 mvn 命令都在这里执行
    ├── pom.xml                ← 本节的主角
    └── target\                ← Maven 自动生成的工作输出区（编译结果、打包产物、报告）
```

**`target/` 属于构建产物，不应进 git**——本项目 `.gitignore` 需补一条 `target/`（现有规则里只有 `output/`）。

**`target/` 什么时候出现？**（实测）只在「**有插件产出文件**」的阶段才会被创建：

| 命令 | 是否生成 `target/` | 原因 |
|------|:---:|------|
| `mvn validate` | ❌ 不生成 | 生命周期的第一个阶段，**没有任何插件绑定在它上面**，跑完不产出任何文件 |
| `mvn package` | ✅ 生成 | 依次触发 resources → compile → test → package，每一步都在往 `target/` 写东西 |

> 想确认"谁绑定在哪个阶段"，直接看 `mvn help:effective-pom` 中 `<plugins>` 各条目的 `<phase>`——里面**找不到 `validate`**。

**一个反直觉的实测**：项目里**一行源码都没有**时，`mvn package` 照样成功，并打出一个「空壳 jar」（约 1.2 KB）：

```text
target\<artifactId>-<version>.jar
├── META-INF/MANIFEST.MF
└── META-INF/maven/<groupId>/<artifactId>/
    ├── pom.xml          ← Maven 把项目元数据嵌进了产物
    └── pom.properties
```

两个含义：① compile 阶段「没有源码」不算错误（跳过）；② **jar 里会嵌入项目坐标与 pom**，便于日后追溯"这个 jar 是谁、哪个版本打的"。

### 3.6 验证

```powershell
mvn validate            # 语义校验，期望 BUILD SUCCESS
mvn help:effective-pom  # 期望顶部显示自己的坐标，而不再是 standalone-pom
```

**实验（务必亲手做一次）**：删掉 `<version>` 那一行再跑 `mvn validate`，观察报错的形状：

```text
[ERROR] 'version' is missing @ ...\pom.xml
```

这正是 §2.8.4 里"**严格区**"的现场：Maven 管「有没有」很严，缺必填项就直接拒绝启动。

### 3.7 `<properties>`：pom 的变量区，以及编码声明

#### 它是什么

`<properties>` 是 pom 里的**变量区**：里面每一对「标签 = 值」就是一个变量，定义后可在 pom 任何地方用 `${变量名}` 引用。

```xml
<properties>
  <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  <!--  ↑ 变量名（本身就是个 XML 标签）        ↑ 变量值 -->
</properties>
```

注意它长得有点怪：**变量名本身就是 XML 标签名**，所以带点的名字会出现 `<project.build.sourceEncoding>` 这种标签。

类比：C++ 的 `#define` / `const`，CMake 的 `set(VAR value)`，shell 的环境变量。你也可以定义自己的：

```xml
<properties>
  <java.version>24</java.version>
</properties>
<!-- 之后就能写 ${java.version} -->
```

#### 但 `project.build.sourceEncoding` 不是随便起的名字

它是 Maven 生态的**约定名（well-known property）**，Maven 的内置插件会专门去读它：

| 谁读它 | 读来干什么 |
|--------|-----------|
| `maven-resources-plugin` | 复制资源文件时按什么编码读写 → **不设它就只能"用平台默认"，于是报下面那条警告** |
| `maven-compiler-plugin` | 作为传给 `javac` 的 `-encoding` 参数 |

所以：**名字一个字母都不能改**（改成 `myEncoding` 就没人读了）；值写 `UTF-8` 是跨平台一致的标准选择。

> 类比 `JAVA_HOME`：你可以随便起环境变量名，但只有叫 `JAVA_HOME` Maven 才认。

#### 那条警告在说什么

```text
[WARNING] Using platform encoding (UTF-8 actually) to copy filtered resources,
          i.e. build is platform dependent!
```

拆开读：

| 片段 | 含义 |
|------|------|
| `Using platform encoding` | 没拿到你指定的编码，只能用操作系统默认值 |
| `(UTF-8 actually)` | 碰巧这台机器的默认正好是 UTF-8——**纯属运气** |
| `build is platform dependent` | 因此构建结果**依赖平台**，换台机器（例如默认 GBK 的中文 Windows）就可能不同 |

**这不是错误，是"你的构建不可复现"的警告。** 修它的意义在于：任何机器上构建结果都一致。

#### 怎么补

位置：惯例放在 `<version>` 之后、`<dependencies>` 之前（实测**顺序不强制**——放在 `<modelVersion>` 之前也能 `BUILD SUCCESS`）。

```xml
  <version>0.0.1-SNAPSHOT</version>

  <properties>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>

</project>
```

#### 怎么验证它真的生效

```powershell
mvn clean package
# ① 那条 Using platform encoding ... build is platform dependent! 应该消失

mvn help:evaluate -Dexpression=project.build.sourceEncoding -q -DforceStdout
# ② 应输出：UTF-8
```

#### 坏了怎么排查

| 症状 | 原因 |
|------|------|
| 警告仍在 | 变量名拼错（必须与 `project.build.sourceEncoding` 完全一致） |
| `Unrecognised tag: 'properties'` | 标签拼错或未闭合 |
| 警告消失但**中文仍乱码** | 那是**控制台显示**或**源码文件本身**的编码问题，不归这个属性管 |

#### 另一个必懂的约定名：`maven.compiler.release`（编译成哪个版本的字节码）

看一眼编译日志的这一行（本机实测输出）：

```text
[INFO] Compiling 1 source file with javac [debug target 1.8] to target\classes
```

`target 1.8` 是 maven-compiler-plugin 的**默认值**：不配置时，源码按 Java 8 的语法检查、编译成 Java 8 的字节码——**哪怕你用的是 JDK 24**。

后果有两个：

1. **用不了 Java 8 之后的语法**——`var`、record、switch 表达式、文本块……写了直接编译报错；
2. **Spring Boot 3 的 jar 是按 Java 17 编译的**——字节码版本低于 17 的项目运行时会抛 `UnsupportedClassVersionError`。所以进 Step 1 之前必须解决。

修法：又一个约定名，和 `project.build.sourceEncoding` 住在同一个 `<properties>` 里：

```xml
<properties>
  <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  <maven.compiler.release>24</maven.compiler.release>
</properties>
```

| 要点 | 说明 |
|------|------|
| 为什么用 `release` 而不是老的 `source`/`target` | `release`（JDK 9+）更安全：连"该版本的平台 API 是否存在"一起检查，避免"编译过了、运行时找不到类" |
| 值写多少 | 本机 JDK 是 24 就写 `24`；`17` 是 Spring Boot 3 的**最低**要求 |
| Spring Initializr 用哪个名字 | 它生成的项目写的是 `<java.version>`（约定名，效果相同）——Step 1 就会见到 |

**验证**：加完后 `mvn clean compile`，日志那行应从 `[debug target 1.8]` 变成 `[debug release 24]`。

---

## 4. 构建生命周期

> 本章对应 **Step 0 第四小步**。

### 4.1 三条独立的生命周期

Maven 有**三条互不相通**的生命周期：

| 生命周期 | 用途 | 主要阶段 |
|---------|------|---------|
| **default** | 编译、测试、打包、安装、部署 | `validate` … `compile` … `test` … `package` … `install` … `deploy` |
| **clean** | 删除 `target/` | `pre-clean` → **`clean`** → `post-clean` |
| **site** | 生成项目文档站点 | `pre-site` → `site` → `post-site` → `site-deploy` |

**关键认知：`clean` 不在 default 链上。**
所以 `mvn package` 永远不会帮你清理旧产物——想要清理必须**显式**写 `mvn clean package`。这正是"改了 `<version>` 之后旧 jar 还躺在 `target/` 里"的原因。

### 4.2 default 生命周期的主链

| 阶段 | 干什么 | 默认绑定的插件 |
|------|--------|---------------|
| `validate` | 校验项目描述是否有效 | **（无）** ← 所以它什么都不产出 |
| `process-resources` | 复制 `src/main/resources` → `target/classes` | maven-resources-plugin |
| `compile` | 编译 `src/main/java` → `target/classes` | maven-compiler-plugin |
| `process-test-resources` | 复制测试资源 | maven-resources-plugin |
| `test-compile` | 编译测试源码 → `target/test-classes` | maven-compiler-plugin |
| `test` | 运行单元测试（默认 `*Test.java`） | maven-surefire-plugin |
| `package` | 打包 → `target/<artifactId>-<version>.jar` | maven-jar-plugin |
| `verify` | 对产物做最终校验 | （无） |
| `install` | 把产物**装进本地仓库** `~/.m2/repository` | maven-install-plugin |
| `deploy` | 上传到**远程仓库** | maven-deploy-plugin |

中间还有大量细粒度阶段（`initialize`、`generate-sources`、`process-classes`、`pre-integration-test` …），它们是留给**特殊插件挂钩子**的扩展点，日常几乎不用手敲——但要知道它们存在。

### 4.3 核心规则一：敲一个阶段 = 从链头一路跑到它

`mvn package` 会依次执行 `validate → … → compile → … → test → … → package` 的**全部**阶段。

所以"`mvn package` 顺手把代码编译了"不是巧合，而是生命周期的定义：**阶段是有序的，指定后面的阶段必然先跑前面的。**

反过来说：只要编译不要打包，就敲 `mvn compile`——它只跑到 `compile` 为止。

### 4.4 核心规则二：阶段本身不干活，是插件的「目标」绑在阶段上

这就解释了两个此前的实测现象：

| 现象 | 原因 |
|------|------|
| `mvn validate` 不生成 `target/` | 该阶段**没有任何插件绑定**，跑完不产出任何文件 |
| `mvn package` 生成了 jar | `maven-jar-plugin` 的 `jar` 目标绑定在 `package` 阶段上 |

**绑定清单一查就有**：`mvn help:effective-pom` 里 `<plugins>` 每一条的 `<phase>` 与 `<goal>`。

### 4.5 核心规则三：产物去向逐级「升级」

| 命令 | 产物去哪 | 谁能用 |
|------|---------|--------|
| `mvn compile` | `target/classes/*.class` | 只有本项目 |
| `mvn package` | `target/*.jar` | 可以手动拷贝给别人 |
| `mvn install` | 再加一份到 `~/.m2/repository/<groupId 路径>/<artifactId>/<version>/` | **本机其它项目可以直接依赖它** |
| `mvn deploy` | 再上传到远程仓库（公司私服 / 中央仓库） | 所有人 |

`install` 这一步正好把 §3.2 的"坐标 → 路径"映射用上：

```text
坐标  io.github.belgnas : book-api : 0.0.1-SNAPSHOT
  ↓
路径  ~/.m2/repository/io/github/belgnas/book-api/0.0.1-SNAPSHOT/
      └── book-api-0.0.1-SNAPSHOT.jar
      └── book-api-0.0.1-SNAPSHOT.pom
```

### 4.6 常用命令速查

| 命令 | 用途 |
|------|------|
| `mvn clean` | 删掉 `target/` |
| `mvn compile` | 只编译主源码 |
| `mvn test` | 跑单元测试（会先编译） |
| `mvn package` | 打包（会先编译 + 测试） |
| `mvn clean package` | **日常最常用**：先清理再打包 |
| `mvn install` | 装进本地仓库（多模块项目必需） |
| `mvn deploy` | 上传远程仓库 |
| `mvn -U package` | 强制刷新 SNAPSHOT 依赖后再打包 |

---

## 5. 依赖管理

> 本章对应 **Step 1 实战**：Spring Initializr 生成 pom 后逐块拆解时讲的全部依赖知识，此处系统化收拢。

### 5.1 依赖声明语法

一条依赖 = `<dependencies>` 容器里的一个 `<dependency>` 块：

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>      <!-- ① 谁家的：反向域名 -->
    <artifactId>spring-boot-starter-web</artifactId> <!-- ② 要哪个构件 -->
    <!-- ③ 版本号：这里【故意不写】——父 pom 统一裁决（见 5.2） -->
    <!-- ④ scope：不写 = compile（默认），主代码+运行时都用 -->
</dependency>
```

**自查句式**：我要**谁家的**（groupId）**哪个包**（artifactId），**版本听爹的**（父 pom 管时可不写 version），**全程都要用**（不写 scope）。

### 5.2 版本从哪来：父 pom 仲裁

不带版本号的依赖，版本由**父 pom**（`<parent>` 声明的构件）锁定：

```xml
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>4.0.8</version>
    <relativePath/>   <!-- 空标签 = 不在本地文件系统找爹，去仓库找 -->
</parent>
```

- 父 pom 也是普通构件：`~/.m2/repository/org/springframework/boot/spring-boot-starter-parent/4.0.8/`
- 它预置**几百个依赖的版本号**，保证整串传递依赖**互不冲突**——这就是"依赖仲裁"（version mediation）
- **自己硬写版本号反而可能跟父 pom 冲突**；要覆盖父版本时才显式写

### 5.3 传递依赖：你要一个，它带来一串

构件的 pom 里声明"我还依赖谁"，Maven 顺着 pom 链自动全部下载（下载时**先下 pom 再下 jar**，就是为了读传递依赖）。

```text
你声明：spring-boot-starter-web
   ↓ 它的 pom 声明
starter-tomcat、starter-jackson、spring-webmvc...
   ↓ 再下一层
tomcat-embed-core、jackson-databind、spring-web、spring-beans...
```

### 5.4 starter：按"场景"打包的依赖组合

Spring Boot 的发明。starter 本身常是个**空壳聚合 pom**（自己的 jar 几乎没代码），靠传递依赖把整个场景拽来：

| starter | 场景 | 带来 |
|---------|------|------|
| `spring-boot-starter` | 能跑的最小集合 | 核心容器 + 日志 + 自动配置 + snakeyaml |
| `spring-boot-starter-web` | Web/API | 上面 + 内嵌 Tomcat + Spring MVC + Jackson |
| `spring-boot-starter-test` | 测试（`scope=test`） | JUnit 5、Mockito、AssertJ |
| `mybatis-plus-boot-starter` | 数据库（Step 4 用） | MyBatis-Plus + 数据源 |

类比 C++：不用自己 link 十个库，一句"我要 Web 场景"全带上。

### 5.5 scope：依赖的作用范围

| scope | 编译 | 测试 | 运行打包 | 典型 |
|-------|:---:|:---:|:---:|------|
| `compile`（默认） | ✅ | ✅ | ✅ | spring-core |
| `test` | ❌ | ✅ | ❌ | junit、mockito |
| `provided` | ✅ | ✅ | ❌ | servlet-api（容器自带） |
| `runtime` | ❌ | ✅ | ✅ | JDBC 驱动 |

> 实测观察：`dependency:tree` 里 starter-test 那支的条目全标 `test`，但其中 `spring-core` 标 `compile`——这是 Maven 的 **scope 传递规则**（test 依赖引来的 compile 依赖会"泄漏"为 compile），知道有这回事即可，进阶仲裁细节用到再展开。

### 5.6 依赖树：`mvn dependency:tree`

**排错第一工具**。读法：

```text
+- org.springframework.boot:spring-boot-starter:jar:4.0.8:compile    ← 顶层（你声明的）
|  +- org.springframework.boot:spring-boot-starter-logging:...      ← 传递依赖
|  |  \- ch.qos.logback:logback-core:jar:1.5.38:compile             ← 再下一层
\- org.springframework.boot:spring-boot-starter-web:jar:4.0.8:compile
```

| 符号 | 含义 |
|------|------|
| `+-` | 还有兄弟节点 |
| `|` | 还在当前分支下 |
| `\-` | 本分支最后一个孩子 |

**用途**：① 确认某依赖有没有进来（如验证 starter-web 补对了）② 查版本冲突（`omitted for conflict with x.y.z`）③ 理解一个场景包的完整家当。

---


*（后续章节：仓库体系、标准目录结构、常见坑——将在教学中逐步补全。）*
