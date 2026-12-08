# 安装开拍 —— 写给 AI 助手的说明

你是用户的 AI 助手（Claude Code、Codex、Gemini CLI……），用户让你把 **开拍 Kaipai** 装到他的电脑上并启动。按下面的顺序做。用用户的语言回复他。

开拍是桌面程序（自带 Python 和 ffmpeg，没有源代码要编译）。它在这台电脑上跑一个只有本机能访问的网页服务（`127.0.0.1`），在浏览器里用。项目和设置在 `~/lev/`（Windows：`%USERPROFILE%\lev`）。

规则：
- 不要用 `sudo` 或管理员权限，所有东西都只给当前用户装。
- 不要让用户把 API Key 贴到这个对话里。要 Key 的话让他自己在开拍里填（第 4 步）；只有他坚持要交给你时，才用第 4 步里从标准输入传的办法。
- 下载 400–600 MB，要几分钟。安装命令给足超时时间（15 分钟），或者放到后台跑、过一会儿再看；告诉用户正在下载。

## 1. 看看这台电脑

| 系统 | 能不能装 |
|---|---|
| macOS 11+，Apple 芯片（`uname -m` 是 `arm64`） | 能 |
| Windows 10 / 11，64 位 | 能 |
| Linux x86-64，glibc 2.35+（Ubuntu 22.04+、Debian 12+、Fedora 36+……） | 能 |
| Intel 芯片的 Mac、ARM 的 Linux、32 位 Windows | **暂时不能**——告诉用户，停下 |

需要大约 3 GB 硬盘空间、4 GB 内存（推荐 8 GB）。

## 2. 安装（装过的话就是升级）

macOS 和 Linux：

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

Windows（在 PowerShell 里）：

```powershell
irm https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.ps1 | iex
```

Windows 上如果你用的是 bash 或 cmd：`powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.ps1 | iex"`

脚本会从 https://github.com/seqi781/kaipai-app/releases 下载最新版、装好并打开开拍（macOS、Windows 装完直接打开；Linux 在第 3 步启动）。下载失败就再跑一次。

装到哪里——下面的 `LEV` 指这个路径上的 `lev` 命令：

| 系统 | 程序 | `LEV` |
|---|---|---|
| macOS | `/Applications/Kaipai.app`（或 `~/Applications/Kaipai.app`） | `/Applications/Kaipai.app/Contents/Resources/Kaipai/lev` |
| Windows | `%LOCALAPPDATA%\Programs\Kaipai` | `%LOCALAPPDATA%\Programs\Kaipai\lev.cmd` |
| Linux | `~/.local/share/kaipai` | `~/.local/bin/lev` |

## 3. 确认它在运行

```sh
curl -s http://127.0.0.1:8790/api/version
```

返回 JSON 就是在运行。没有的话：
- Linux：用 `~/.local/share/kaipai/Kaipai --no-browser &` 启动（用 8790 端口，被占了会换一个并打印出来）。
- macOS：日志在 `~/lev/desktop.log`；用 `open -a Kaipai` 再打开一次。
- Windows：开拍的黑色窗口里会显示地址；用 `"%LOCALAPPDATA%\Programs\Kaipai\Kaipai.cmd"` 再启动一次。
- 8790 被占的话，开拍换了别的端口并打印出来（Linux / Windows 在窗口里，macOS 在 `~/lev/desktop.log`）。

## 4. 给它配一个 AI 模型

开拍要用一个模型。先看这台电脑上已经有什么：

```sh
LEV /setup     # 硬件、工具、Claude Code / Codex 登录了没有、环境里找到的 API Key
LEV /model     # 各个模型服务商，哪些还缺 Key
```

然后按这个顺序：
1. **Claude Code 已经登录**（`/setup` 里显示）：什么都不用做，开拍直接用它。
2. **装了 Claude Code 但没登录**：请用户在终端里运行 `claude` 并登录（你没法替他登录），然后再跑一次 `LEV /setup`。
3. **`/setup` 在环境变量或 shell 配置里找到了 API Key**：运行 `LEV /setup apply`，自动配好。
4. **都没有**：问用户有哪家的账号——DeepSeek、OpenAI、OpenRouter、阿里云百炼，或者别的兼容 OpenAI 接口的服务——让他自己在浏览器里的开拍填 Key：输入框下面、发送键左边的模型按钮 → 选服务商 →「填 key…」。
   - 只有用户坚持把 Key 交给你时：`printf '%s' '这里是KEY' | LEV /model key 服务商ID`（从标准输入传，不要放在命令参数里），再用 `LEV /model 服务商ID 模型` 选上。
5. 检查能不能用：`LEV /model test 服务商ID` 应该输出 `Works.`

浏览器里开拍的「插件」页也会列出这台电脑的工具和 Key，有「一键配置」。

## 5. 收尾

- 浏览器还没打开的话，帮用户打开 http://127.0.0.1:8790 。
- 告诉用户以后怎么打开开拍：macOS——「应用程序」里的 Kaipai；Windows——开始菜单或桌面上的「开拍 Kaipai」（会出现一个黑色窗口，关掉它开拍就停了）；Linux——应用菜单里的「开拍」。
- 想马上试试：放几个视频或照片进去，说一句想做什么。或者装现成的新手教程项目（会下载约 520 MB 的开源电影）：`LEV tutorial`。
- 以后升级：再跑一次安装命令。卸载：见 https://github.com/seqi781/kaipai-app#readme 。

## 出问题时

- **「目前只有 Apple 芯片」/「目前只有 x86-64」**：这个系统暂时不支持。
- **Linux 上 `lev: command not found`**：`~/.local/bin` 不在 PATH 里；用完整路径，或者加进 shell 配置。
- **Windows 下载很慢**：是网络的问题，等它跑完。杀毒软件可能会扫描 400 MB 的安装包一分钟左右。
- **别的问题**：把报错给用户看，并告诉他可以到 https://github.com/seqi781/kaipai-app/issues 提问题。
