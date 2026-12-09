# 新手引导示例素材（kaipai-guide-samples-v1.zip）

网页「新手引导」在「放素材」这一步下载这个包（`lev/guide.py`），解开后把照片和音乐拷进项目的 `media/`。

- 内容（2.7 MB）：
  - `01`～`07` 七张照片：开拍用 Codex 生图做的《深秋柿饼》（项目 `20261208-221201`），JPEG 864×1536；
  - `08-village-consort-kevin-macleod.mp3`：Kevin MacLeod《Village Consort》（incompetech.com）的前 60 秒，结尾 4 秒淡出，128 kbps。授权 CC BY 4.0，用的时候要署名；
  - `CREDITS.txt`：署名说明（不会拷进项目）。
- 下载地址：`https://github.com/seqi781/kaipai-app/releases/download/guide-samples-v1/kaipai-guide-samples-v1.zip`
- sha256：`fd47930796bd0b1e53b6314d4695c78465a6fee5399ce8f1920a09995dd00249`。大小 2726622 字节，写死在 `lev/guide.py` 的 `PACK` 里。换了包要一起改。

发布：放在公开仓库 kaipai-app 一个单独的 Release 里，标成预发布（prerelease）、不设为最新版。安装和更新只认 `releases/latest`，所以不受它影响。

```bash
gh release create guide-samples-v1 deploy/guide-samples/kaipai-guide-samples-v1.zip -R seqi781/kaipai-app \
  --prerelease --latest=false --title "新手引导示例素材 v1 / Guide samples v1" \
  --notes '开拍网页「新手引导」用的示例素材，不是开拍的新版本。Sample media for the first-run guide; not a Kaipai release. Music: "Village Consort" by Kevin MacLeod (incompetech.com), CC BY 4.0, first 60 s, faded out.'
```

2026-12-09 已发布：https://github.com/seqi781/kaipai-app/releases/tag/guide-samples-v1 。下载不到的时候（20 秒内没下完，或者 404），引导会在这一步改用用户自己上传的素材。
