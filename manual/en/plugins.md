Most of what Kaipai can do comes from plugins. Each plugin is an MCP server whose own description tells Kaipai how to use it, and Kaipai calls on them as a video needs them.

- **Built-in plugins** come with Kaipai.
- **Plugin market**: install them in one click on the Plugins page in Kaipai. Some need something else first (Codex images need Codex installed and signed in), and some download a few hundred MB; each description says so.
- **Write your own**: plugins live in `lev/plugins/` in the source, one folder each (`.claude-plugin/plugin.json` plus `server.py`). See [AGENTS.md](https://github.com/seqi781/kaipai-app/blob/master/AGENTS.md) on GitHub.

Kaipai Web uses the plugins installed on its server, and its Plugins page is for admins only. To install plugins yourself, use Kaipai Local; see [Kaipai Web or Kaipai Local](choose.md).
