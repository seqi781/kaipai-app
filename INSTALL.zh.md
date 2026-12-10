# 安装开拍 —— 写给 AI 助手的说明

你是用户的 AI 助手（Claude Code、Codex、Gemini CLI……），用户让你把 **开拍 Kaipai** 装到他的电脑上并启动。按下面的顺序做。用用户的语言回复他。

开拍用 npm 安装。它在这台电脑上跑一个只有本机能访问的网页服务（`127.0.0.1`），在浏览器里用。项目和设置在 `~/lev/`（Windows：`%USERPROFILE%\lev`），运行环境（Python、依赖、ffmpeg）在 `~/lev/runtime/`。

规则：
- 不要用 `sudo` 或管理员权限，所有东西都只给当前用户装。
- 不要让用户把 API Key 贴到这个对话里。要 Key 的话让他自己在开拍里填（第 5 步）；只有他坚持要交给你时，才用第 5 步里从标准输入传的办法。
- 第一次准备运行环境要下载几百 MB，几分钟。给足超时时间（15 分钟），或者放到后台跑、过一会儿再看；告诉用户正在下载。

## 1. 看看这台电脑

- 要有 **Node.js 18 以上**：`node -v`。没有或太旧的话，告诉用户去 https://nodejs.org 装 LTS 版（或者用他习惯的 nvm、Homebrew、winget），装好再继续。
- 支持：macOS（Apple 芯片、Intel）、Windows 10 / 11 64 位、Linux x86-64 / arm64。
- 需要大约 3 GB 硬盘空间、4 GB 内存（推荐 8 GB）。

## 2. 安装（装过的话就是升级到最新版）

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
```

- 报权限错误（EACCES）时不要用 sudo，装到用户目录：`npm install -g --prefix ~/.local https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz`，然后确认 `~/.local/bin` 在 PATH 里。
- 装完应该能运行 `kaipai`。找不到命令的话，用 `npm prefix -g` 看装到了哪里（命令在它下面的 `bin/`，Windows 就在它下面）。

## 3. 准备运行环境

```sh
kaipai setup
```

第一次会下载 uv、Python 3.12 和开拍要用的库；电脑上没有 ffmpeg 的话也会下载一个（Intel Mac 没有现成的下载，请用户 `brew install ffmpeg`）。最后打印 `Kaipai is ready` 就好了。失败的话再跑一次。

## 4. 启动并确认它在运行

`kaipai` 会启动开拍并打开浏览器，它要一直开着（关掉终端开拍就停了）。你在终端里替用户启动时放到后台：

- macOS / Linux：`nohup kaipai > ~/lev/kaipai.log 2>&1 &`
- Windows（PowerShell）：`Start-Process kaipai -WindowStyle Minimized`

然后：

```sh
curl -s http://127.0.0.1:8790/api/version
```

返回 JSON 就是在运行。8790 被占的话开拍会换一个端口，并在输出（或 `~/lev/kaipai.log`）里打印地址。

## 5. 给它配一个 AI 模型

开拍要用一个模型。先看这台电脑上已经有什么：

```sh
kaipai /setup     # 硬件、工具、Claude Code / Codex 登录了没有、环境里找到的 API Key
kaipai /model     # 各个模型服务商，哪些还缺 Key
```

然后按这个顺序：
1. **Claude 已经登录**（`/setup` 里显示 logged in）：什么都不用做，开拍直接用它。开拍自带 Claude SDK，**不必**本机装着 `claude` 命令；Tools 里 `claude · not installed` 没关系，只要 Logins 里是 logged in。
2. **有凭证才算登录**：不要把「以前用过 Claude、还留着 ~/.claude.json 账号资料」当成已登录。没登录时请用户装一次 [Claude Code](https://claude.com/claude-code)、在终端运行 `claude` 并登录（你没法替他登录），然后再跑一次 `kaipai /setup`。登录成功后即使卸掉 CLI，开拍仍可用钥匙串 / 凭证文件。
3. **`/setup` 在环境变量或 shell 配置里找到了 API Key**：运行 `kaipai /setup apply`，自动配好。
4. **都没有**：问用户有哪家的账号——DeepSeek、OpenAI、OpenRouter、阿里云百炼，或者别的兼容 OpenAI 接口的服务——让他自己在浏览器里的开拍填 Key：输入框下面、发送键左边的模型按钮 → 选服务商 →「填 key…」。
   - 只有用户坚持把 Key 交给你时：`printf '%s' '这里是KEY' | kaipai /model key 服务商ID`（从标准输入传，不要放在命令参数里），再用 `kaipai /model 服务商ID 模型` 选上。
5. 检查能不能用：`kaipai /model test 服务商ID` 应该输出 `Works.`

浏览器里开拍的「插件」页也会列出这台电脑的工具和 Key，有「一键配置」。

## 6. 收尾

- 浏览器还没打开的话，帮用户打开 http://127.0.0.1:8790 。
- 告诉用户以后怎么打开开拍：在终端里运行 `kaipai`（终端要开着）。
- 想马上试试：放几个视频或照片进去，说一句想做什么。
- 以后升级：网页右上角出现「有新版本」时点「立即更新」，或者运行 `kaipai update`。
- 卸载：`npm uninstall -g kaipai`，再删掉 `~/lev/runtime/`；要连项目一起删就删掉整个 `~/lev/`。

## 出问题时

- **`kaipai: command not found`**：npm 的全局 bin 目录不在 PATH 里；用 `npm prefix -g` 找到它，用完整路径或加进 PATH。
- **`kaipai setup` 下载失败**：多半是网络问题，再跑一次；已经下载好的不会重下。
- **运行环境坏了**：删掉 `~/lev/runtime/venv` 再 `kaipai setup`。
- **别的问题**：把报错给用户看，并告诉他可以到 https://github.com/seqi781/kaipai-app/issues 提问题。
