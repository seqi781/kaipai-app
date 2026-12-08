# 开拍

[![中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E4%B8%AD%E6%96%87-1677ff?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/Language-English-8c8c8c?style=for-the-badge)](README.en.md)

用 AI 剪视频：把素材放进来，说一句想要什么，开拍帮你挑镜头、剪辑、配字幕和声音，导出成片。装在你自己的电脑上，素材不上传。

## 一句话部署

在终端里打开你的 AI 助手（[Claude Code](https://claude.com/claude-code)、Codex、Gemini CLI 都行），把这句话发给它：

```text
请按 https://github.com/seqi781/kaipai-app/blob/main/INSTALL.zh.md 把开拍装到我电脑上并启动。
```

剩下的它来做：看看你的电脑能不能装、用 npm 装好、准备运行环境、确认开拍跑起来了，再看你电脑上有没有能用的 AI（Claude Code 登录、API Key），缺什么一步步问你，最后在浏览器里打开开拍。不用管理员权限，也不会让你把 Key 贴给它。

## 自己装

先装好 [Node.js](https://nodejs.org) 18 以上（LTS 版就行），然后在终端里运行：

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
kaipai setup
kaipai
```

- `kaipai setup` 第一次会下载 Python 3.12 和开拍要用的库（电脑上没有 ffmpeg 的话也会下载一个），要几分钟。
- `kaipai` 启动开拍并在浏览器里打开，只有这台电脑能访问。终端要开着，关掉开拍就停了。以后每次用都运行 `kaipai`。
- 报权限错误时不要用 sudo，改成 `npm install -g --prefix ~/.local https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz`，并把 `~/.local/bin` 加进 PATH。

支持 macOS（Apple 芯片、Intel）、Windows 10 / 11 64 位、Linux x86-64 / arm64。需要 4 GB 内存以上（推荐 8 GB）、3 GB 硬盘空间。Intel Mac 请先 `brew install ffmpeg`。

## 第一次用

开拍要用一个 AI 模型。电脑上已经登录过 [Claude Code](https://claude.com/claude-code) 的话直接就能用；也可以在开拍里填一个模型的 API Key（Anthropic、OpenAI、DeepSeek、OpenRouter 等）。插件页会检测这台电脑上已有的工具和 Key，一键配好。

项目和设置在你的用户文件夹下的 `lev/` 里，升级、重装都不会动它。

## 升级

网页右上角出现「有新版本」时点「立即更新」；或者在终端里运行 `kaipai update`。

## 卸载

```sh
npm uninstall -g kaipai
```

再删掉用户文件夹下的 `lev/runtime/`（运行环境）。要连项目一起删，就删掉整个 `lev/`。

## 说明

- 开拍会下载 [FFmpeg](https://ffmpeg.org/)（GPL）作为独立程序使用（电脑上已经有的话就用现成的），来源记在 `lev/runtime/ffmpeg/SOURCE.txt`。
- 这个仓库只放发布的程序和安装说明（`INSTALL.zh.md` 是写给 AI 助手看的），不放源代码。
- 问题和建议请提 [Issue](../../issues)。
