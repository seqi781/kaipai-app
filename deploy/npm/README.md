# Kaipai 开拍

[中文](#中文) · [English](#english)

## 中文

用 AI 剪视频：把素材放进来，说一句想要什么，开拍帮你挑镜头、剪辑、配字幕和声音，导出成片。装在你自己的电脑上，素材不上传。

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
kaipai setup      # 第一次：下载 Python 3.12 和要用的库（没有 ffmpeg 也会下载），几分钟
kaipai            # 打开开拍（在浏览器里）
kaipai update     # 升级（网页右上角也能升级）
```

其他参数会交给开拍的命令行，比如 `kaipai /setup`、`kaipai telemetry`。说明见 https://github.com/seqi781/kaipai-app 。

## English

Edit videos with AI: add your footage, say what you want, and Kaipai picks the shots, cuts, adds captions and sound, and exports the video. Runs on your own computer; your footage stays there.

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
kaipai setup      # first time: downloads Python 3.12 and libraries (and ffmpeg if missing), a few minutes
kaipai            # open Kaipai (in your browser)
kaipai update     # upgrade (or from the web page)
```

Any other arguments go to Kaipai's command line, e.g. `kaipai /setup`, `kaipai telemetry`. More: https://github.com/seqi781/kaipai-app
