命令行只有本地版有。装好以后，终端里有 `kaipai` 命令。从源码跑的话，命令叫 `lev`，用法一样：`kaipai` 不认识的参数都交给 `lev`。命令行的提示都是英文的。

## 打开、安装、升级

| 命令 | 做什么 |
|---|---|
| `kaipai` | 打开开拍（网页，只有这台电脑能访问）；第一次会先准备好运行环境 |
| `kaipai web --port 8800 --no-browser` | 换个端口，不自动打开浏览器 |
| `kaipai setup` | 只准备运行环境 |
| `kaipai update` | 升级到最新版 |
| `kaipai telemetry show` | 看每天发出去的匿名使用数据；`on` / `off` 打开或关掉 |

## 在终端里做视频

| 命令 | 做什么 |
|---|---|
| `kaipai "剪一条 30 秒的竖屏短片"` | 新建一个项目，做完这件事就退出（没做成时退出码是 1） |
| `kaipai -c` | 接着上一个项目，在终端里对话 |
| `kaipai -r 项目名` | 打开某个项目，在终端里对话 |
| `kaipai run` | 列出工作流和最近的运行 |
| `kaipai run 工作流 输入=值 …` | 没人看着跑一次工作流，结果以 JSON 打印出来 |
| `kaipai task "要做的事" 文件 …` | 把一件活交给后台智能体，在新项目里做（`--budget 美元`，默认 2） |
| `kaipai task [编号] [--stop]` | 列出后台任务，看某一个，或者停掉它 |
| `kaipai run 工作流 --review …` | 跑完复盘；`kaipai review 运行编号` 给跑完的补一次复盘 |
| `kaipai schedule` | 每天定时跑工作流 |
| `kaipai ideas`、`kaipai memory`、`kaipai works` | 玩法、记忆、成片 |

## 对话里的斜杠命令

在终端里和开拍对话时，输入 `/help` 看全部：

| 命令 | 做什么 |
|---|---|
| `/model` | 选模型；`/model key 服务商` 填 Key，`/model test 服务商` 试一下能不能用 |
| `/setup` | 看这台电脑有什么：硬件、工具、登录、Key；`/setup apply` 一键用上找到的 |
| `/plugins` | 列出插件；`market`、`install`、`remove`、`on`、`off` 管插件 |
| `/media`、`/output` | 列出素材、成片 |
| `/resume` | 列出以前的项目，打开一个 |
| `/cost` | 这次对话一共花了多少 |
| `/new`、`/exit` | 清空对话重新开始、退出 |

`/setup`、`/model` 也可以不进对话直接用，比如 `kaipai /setup`。
