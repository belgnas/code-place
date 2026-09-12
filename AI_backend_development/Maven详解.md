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
4. [依赖管理](#4-依赖管理)
5. [仓库体系](#5-仓库体系)
6. [构建生命周期](#6-构建生命周期)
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

---

*（后续章节：pom.xml 与坐标、依赖管理、仓库体系、构建生命周期、标准目录结构、常用命令、常见坑——将在教学中逐步补全。）*
