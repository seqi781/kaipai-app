开拍会做的事，大多来自插件。每个插件是一个 MCP 服务器，用法写在插件自己的说明里，开拍做视频时按需要调用。插件用到时才加载，第一次用某个插件会先问你一句。

- **内置插件**：装好开拍就有。
- **插件市场**：在侧边栏的「插件」页一键装上。有的要先装别的东西（比如 Codex 生图要先装好 Codex 并登录），有的要下载几百 MB，说明里都写了。
- **自己写一个**：插件放在源码的 `lev/plugins/` 里，每个是一个文件夹（`.claude-plugin/plugin.json` 加 `server.py`），详见 GitHub 上的 [AGENTS.md](https://github.com/seqi781/kaipai-app/blob/master/AGENTS.md)。

网页版用的是服务器上装好的插件，插件页只给管理员用。想自己装插件，请用本地版，见[网页版和本地版怎么选](choose.md)。
