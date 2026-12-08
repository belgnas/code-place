# 课时作业操作手册：创建用户 qwe / asd 并配置共享目录

> 作业要求
> 1. 创建 `qwe` 用户
> 2. 创建 `asd` 用户
> 3. 创建并配置一个共享目录，两个用户都能访问
>
> 适用环境：任意主流 Linux（CentOS / openEuler / Rocky / Ubuntu / Debian），通过本机 SSH 登录服务器操作。
> 方案原理：**建一个共享组 `sharegrp` → 目录属组设为该组 → 目录给组 `rwx` + setgid → 两个用户都加入该组**。这是作业/考试的标准答案，也是生产环境最常见的做法。

---

## 0. 阅读约定

- `$ ` 开头表示普通用户提示符，`# ` 开头表示 root 提示符。下面所有命令直接复制命令本身即可。
- 需要特权时用 `sudo`；若服务器提示 `sudo: command not found`，说明你就是以 root 登录的，**把命令里的 `sudo` 去掉**再执行。
- 每条命令都单独执行、看清输出再执行下一条，方便逐段截图。
- 截图统一用 Windows 的 `Win + Shift + S`（矩形区域截取），按 `图01-xxx.png` 命名。
- **一张合格的截图 = 提示符（`用户@主机`）+ 命令 + 输出**，三者同框；不要只截输出。

---

## 1. 阶段一：环境留底（执行前）

```bash
# 1.1 记录系统与环境信息
cat /etc/os-release | head -n 3
uname -r
whoami
id
hostname

# 1.2 确认 qwe / asd 还不存在（无输出 = 不存在，正常）
getent passwd qwe asd
getent group sharegrp
ls -ld /home/share

# 1.3 确认可用的 shell（后面 -s 参数要用）
cat /etc/shells
```

📸 **图01（必截）**：1.1 的输出——证明作业在自己的服务器上完成，写清系统版本。
📸 **图02（必截）**：1.2 的输出——"操作前基线"，最后恢复原状时用它对比，是加分项。

---

## 2. 阶段二：创建 qwe 用户

```bash
# 2.1 创建用户并建立家目录，指定登录 shell
sudo useradd -m -s /bin/bash qwe

# 2.2 设置密码（执行后按提示输入两次；输入时屏幕不回显，属正常）
sudo passwd qwe

# 2.3 验证
id qwe
ls -ld /home/qwe
sudo grep -E '^qwe:' /etc/passwd
```

📸 **图03（必截）**：2.1 + 2.3 同框（`useradd` 本身无输出，所以必须紧跟 `id qwe` / `grep /etc/passwd` 来证明创建成功）。
📸 **图04（必截）**：2.2 的 `passwd: All authentication tokens have successfully updated.`（Ubuntu 为 `password updated successfully`）——这是"已设置密码"的唯一证据。

> 💡 免交互写法（一个用户一次截不完 / 想省时间时用，跨发行版通用）：
> ```bash
> printf 'qwe:Qwe@12345\n' | sudo chpasswd
> ```
> 若服务器开了密码复杂度策略（`pam_pwquality`），简单密码会被拒；换一个含大小写+数字+符号的即可，或改用 `chpasswd`。

---

## 3. 阶段三：创建 asd 用户

```bash
# 3.1 创建用户
sudo useradd -m -s /bin/bash asd

# 3.2 设置密码
sudo passwd asd

# 3.3 验证
id asd
ls -ld /home/asd
sudo grep -E '^(qwe|asd):' /etc/passwd
```

📸 **图05（必截）**：3.1 + 3.2 的输出（含密码设置成功提示）。
📸 **图06（必截）**：3.3 的 `grep` 一次列出两行用户记录——作为"任务 1、2 均完成"的总结性证据。

---

## 4. 阶段四：创建并配置共享目录（核心）

```bash
# 4.1 建共享组（若提示 group 'sharegrp' already exists，换个组名，如 hwshare，后续命令同步替换）
sudo groupadd sharegrp

# 4.2 建共享目录
sudo mkdir -p /home/share

# 4.3 把目录属组交给共享组，属主留 root（root 不参与日常读写，权限更清晰）
sudo chown root:sharegrp /home/share

# 4.4 权限：属主 rwx + 属组 rwx + 其他人无权限；setgid(2) 让目录内新建内容自动继承 sharegrp 组
sudo chmod 2770 /home/share

# 4.5 把两个用户加入共享组（-aG：追加附加组，漏写 -a 会把用户其它附加组清空！）
sudo usermod -aG sharegrp qwe
sudo usermod -aG sharegrp asd

# 4.6 验证配置
ls -ld /home/share
getent group sharegrp
sudo grep -E '^(qwe|asd):' /etc/passwd
```

📸 **图07（必截）**：4.1~4.4 后执行 `ls -ld /home/share`，输出应为
`drwxrws---. 2 root sharegrp 4096 ... /home/share`
（`drwxrws---` 里的 `s` 就是 setgid 生效的标记，是本题最关键的采分点）。

📸 **图08（必截）**：`getent group sharegrp`，输出应为 `sharegrp:x:100x:qwe,asd`——证明两个用户都属于该组。

> 说明：`/etc/passwd` 里看不到组关系（第 4 字段只是**主组** GID），附加组记录在 `/etc/group` 里，所以必须用 `getent group` 截图证明。

---

## 5. 阶段五：验证"两个用户都能访问"

> ⚠️ 加入附加组**必须重新登录才生效**。当前 shell 里的 `id` 看不到 `sharegrp`，这不是失败，是特性。
> 下面用 `sudo -iu qwe` 开一个"全新登录会话"来验证（也可用 `su - qwe` 输密码）。

### 🚨 粘贴纪律（本节最容易翻车的地方，务必看完再做）

`sudo -iu qwe` 起的是一个**交互式登录 shell**。如果你把"进 shell 后的几条命令 + 后面阶段的命令"整块粘贴进去，会发生：

- 后面的行被送进**错误的 shell**（qwe 不在 sudoers 里，`sudo` 直接被拒），或者被 `exit` / `logout` 打断而**根本没执行**；
- 表现就是日志里出现一串**空白提示符**（`qwe@host:~$` 后面什么都没有）——这种截图**不能当采分点**；
- 更坑的是：命令看起来"跑了"，实际是在**上一个 root shell** 里跑的。典型症状：`ls -l /home/share` 里文件的**属主是 `root` 而不是 `qwe`**。看到属主不对，就说明这一步作废，必须重做。

**正确做法：一条命令一行、行内自带命令、只粘贴一次。**

> ⚠️ 坑：`sudo -i` 会把**整个引号串合成"一个参数"**再交给登录 shell，引号内的 `;`、`>` 不会被解析。
> 所以 `sudo -iu qwe id` 能成功，而 `sudo -iu qwe 'echo x > f; ls'` 会报
> `-bash: line 1: echo x > f; ls: No such file or directory`（整串被当成一个命令名，且**什么都没执行**，无副作用）。
> 带重定向/管道/多条命令时，改成**显式让 bash 用 `-c` 解析**：

```bash
sudo -u qwe -H bash -lc 'id; echo "written by qwe" > /home/share/qwe.txt; ls -l /home/share'
sudo -u asd -H bash -lc 'id; ls -l /home/share; cat /home/share/qwe.txt; touch /home/share/asd.txt; ls -l /home/share'
sudo -u asd -H bash -lc 'echo "again" >> /home/share/qwe.txt'      # 期望 Permission denied
```

> ✅ **root 登录时更推荐 `su - 用户 -c`**（不需要 sudo，且 `su` 本来就把整串交给登录 shell 解析，天然没有上面的引号坑，还会输出一条完整的会话记录便于截图）：
>
> ```bash
> su - qwe -c 'id; echo "written by qwe" > /home/share/qwe.txt; ls -l /home/share'
> su - asd -c 'id; ls -l /home/share; cat /home/share/qwe.txt; touch /home/share/asd.txt; ls -l /home/share'
> su - asd -c 'echo "again" >> /home/share/qwe.txt'                # 期望 Permission denied
> ```
> 注意外层用**单引号**包住整串、串内字符串用双引号，二者不能反。

> 若老师要求截图里必须出现 `qwe@主机名:~$` 这种交互提示符，就改用 `su - qwe`（root 切用户**不需要密码**），但**务必一行一行手动敲**，不要粘贴；`exit` 一次只退一层，退完敲 `whoami` 确认回到 root。

### 判据（截图前自查）

- `id` 输出里必须能看到 `sharegrp`（形如 `groups=1000(qwe),1002(sharegrp)`）。
- `qwe.txt` 的属主必须是 **`qwe`**、属组必须是 **`sharegrp`**：`-rw-r--r-- 1 qwe sharegrp 15 ... qwe.txt`。
- asd 之后，目录里要**同时**出现 qwe 与 asd 两个属主的文件。

```bash
# 5.1 以 qwe 身份测试
sudo -iu qwe
id                       # 应看到 共享组 sharegrp
pwd
touch /home/share/qwe.txt
echo "written by qwe" > /home/share/qwe.txt
ls -l /home/share
exit                     # 回到原来的管理员 shell

# 5.2 以 asd 身份测试
sudo -iu asd
id
ls -l /home/share        # 能看到 qwe 建的文件 → 说明"能访问共享目录"
cat /home/share/qwe.txt  # 能读出内容
touch /home/share/asd.txt
echo "written by asd" >> /home/share/qwe.txt   # 可能 Permission denied，见下方说明
ls -l /home/share
exit
```

📸 **图09（必截）**：5.1 的 `id` + 建文件 + `ls -l /home/share`（能看到 `-rw-r--r-- 1 qwe sharegrp` 的行）。
📸 **图10（必截）**：5.2 的 `id` + `ls -l /home/share` + `cat` 成功（同一个目录里同时出现 qwe 和 asd 两个属主的文件，这一张就是任务 3 完成的决定性证据）。

> **关于 5.2 里那句 `Permission denied`（这是老师最可能追问的点）**
> 目录是 `rwx` 给组，所以两人都能在目录里**新建/删除**文件；但新建文件默认权限由 `umask` 决定（通常 `022` → `-rw-r--r--`），组只有 `r`，所以**别人建的文件自己写不了**。
> 若作业/老师要求"互相可改写"，二选一：
> - **简单法**：让用户建文件前先 `umask 002`（或写进 `~/.bashrc`）→ 新文件变 `-rw-rw-r--`，组内可写。
> - **正规法（推荐，进阶加分）**：给目录设 ACL 与默认 ACL，新建内容自动组可写：
>   ```bash
>   sudo apt install -y acl    # CentOS/Rocky/openEuler: sudo yum install -y acl
>   sudo setfacl -m  g:sharegrp:rwx /home/share
>   sudo setfacl -d -m g:sharegrp:rwx /home/share
>   getfacl /home/share
>   ```
>   `getfacl` 输出里有 `group:sharegrp:rwx` 和 `default:group:sharegrp:rwx` 两行。
>   此时属主是 qwe 的文件会显示为 `-rw-rw-r--+`（结尾的 `+` 表示带 ACL），asd 就能追加/修改了。
>   📸 **图11（选截）**：`getfacl /home/share` + asd 成功改写 qwe 文件的 `ls -l`。

> **防止互删/互改的对照写法**：`sudo chmod 3770 /home/share`（`2`=setgid，`1`=sticky，等价于 `drwxrwsr-t` 的目录版），像 `/tmp` 一样"大家能写、但不能删别人的文件"。作业里作为"权限设计讨论"写一句即可。

📸 **图12（选截，反向验证，很能体现思路）**：用一个不在 `sharegrp` 里的账号尝试 `ls /home/share`，得到 `Permission denied`，证明"共享"是精确授权而非 `777` 大开门。

```bash
sudo -iu asd            # 先确保 asd 已移出组，或用另一个用户
# 或临时对比：sudo su - nobody 2>/dev/null
sudo usermod -G "" asd   # 清空 asd 的附加组（仅作演示，演示完记得加回来）
```
（演示完必须补回：`sudo usermod -aG sharegrp asd`）

---

## 6. 阶段六：恢复原状（把服务器还原成图02 的样子）

> 顺序很重要：**先退出所有以 qwe/asd 身份开的 shell**，否则 `userdel` 会提示 `user is currently used by process`。

```bash
# 6.0 确认已回到自己的管理员 shell；没有残留会话
exit                     # 若还在 qwe/asd 里，多敲几次
whoami
ps -u qwe,asd 2>/dev/null   # 应无输出

# 6.1 删除共享目录（连带里面所有文件，此目录是本作业新建的，可安全删除）
sudo rm -rf /home/share

# 6.2 删除用户，-r 同时删除家目录 /home/qwe、/home/asd 和邮件池
sudo userdel -r qwe
sudo userdel -r asd

# 6.3 删除共享组
sudo groupdel sharegrp

# 6.4 核验：下面三条都必须"无输出/报错为不存在"，才算恢复干净
getent passwd qwe asd
getent group sharegrp
ls -ld /home/share

# 6.5 顺手确认自己的账号和环境没被动过
whoami; id; ls /home
```

📸 **图13（必截）**：6.1~6.3 的执行过程。
📸 **图14（必截）**：6.4 的三条核验全部为空（`ls: cannot access '/home/share': No such file or directory`），和图02 逐条对上——这就是"已恢复原状"的证明。

> ⚠️ 安全提醒：
> - `userdel -r` / `rm -rf` 是不可逆的，执行前**务必核对路径与用户名**，只删本作业新建的对象；不要对服务器上原本就存在的用户执行 `-r`。
> - 若 `userdel` 报 `process in use`：先 `sudo pkill -u qwe` 再删（仅限本作业用户）。
> - 若你之前跑过 5.x 的 ACL 或 `-G ""` 实验，`rm -rf /home/share` + `userdel -r` + `groupdel` 已把这些一并清掉，无需额外处理。

---

## 7. 一键执行版（先分步截图，最后再用它自查/重来）

```bash
# ⚠️ 会改动系统，确认无误后整块粘贴；密码请自行改成符合策略的值
sudo groupadd -f sharegrp
sudo useradd -m -s /bin/bash qwe
sudo useradd -m -s /bin/bash asd
printf 'qwe:Qwe@12345\nasd:Asd@12345\n' | sudo chpasswd
sudo mkdir -p /home/share
sudo chown root:sharegrp /home/share
sudo chmod 2770 /home/share
sudo usermod -aG sharegrp qwe
sudo usermod -aG sharegrp asd
ls -ld /home/share; getent group sharegrp
```

一键恢复版：

```bash
sudo rm -rf /home/share
sudo userdel -r qwe; sudo userdel -r asd
sudo groupdel sharegrp
getent passwd qwe asd; getent group sharegrp; ls -ld /home/share
```

---

## 8. 报告写作要点（交作业时照着写）

| 采分点 | 用到的命令 | 关键证据（截图） |
|---|---|---|
| 创建用户 | `useradd -m -s /bin/bash` | 图03、图06：`/etc/passwd` 中出现 qwe、asd 记录 |
| 设置密码 | `passwd` / `chpasswd` | 图04、图05：密码更新成功提示 |
| 创建共享目录 | `mkdir` + `chown root:sharegrp` | 图07：`drwxrws--- root sharegrp /home/share` |
| 目录授权 | `chmod 2770`、`groupadd`、`usermod -aG` | 图07（`s` 位）、图08（组内含 qwe,asd） |
| 双方都能访问 | `sudo -iu` / `su -` 后 `touch`、`cat` | 图09、图10：同一目录内两人各自的文件 + 互相可读 |
| 恢复原状 | `rm -rf`、`userdel -r`、`groupdel` | 图02 ↔ 图14 前后对比为空 |

可在报告里补的两句"理解性"内容（老师常问）：

1. **为什么用组而不是 `chmod 777`？** —— 最小权限原则：`777` 让任何账号都能读写共享数据；用"共享组 + `2770`"把权限只授予明确加入组的成员。
2. **setgid 位的作用？** —— 目录带 `s` 后，其中新建的文件/子目录属组继承目录的组（`sharegrp`），而不是创建者的主组，共享协作才不会断链；同时组内新建文件的可写性还要由 `umask` 或默认 ACL 决定。
