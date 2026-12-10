---
id: workflow-overview
title: 制作流程总览
title_en: "Production workflow: overview"
topic: workflow
tags: [流程, 制作, 总览]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage, talsiach/take-one]
---
一条视频在开拍里从想法到发布，大致走这几步：问清需求 → 写稿、列镜头 → 拿素材（用户拍的、生成的、动效）→ 剪辑单出小样 → 改 → 自检 → 导出成片和发布文案 → 发布后复盘。越往后改越贵：需求错了，后面全白做；所以前两步多花几分钟，生成之前先让用户看首帧和计划。

在开拍里，一个项目就是一条片子的工作台：`media/` 放素材（生成的也放这里），剪辑单每改一次存一个新版本（`cut_propose`、`cut_edit`），`cut_export` 出 1080p 成片到 `output/`，`works_update` 记下成片的标题、分组和封面。同一种做法要反复做，就存成工作流（`workflow_save`）；能同时做的几件事，用 `task_start` 交给后台。

按顺序读：
1. [[creative-brief]] 需求单：目标、受众、平台、时长、语气、必须有的东西。
2. [[pre-production]] 前期准备：稿子、分镜表、素材清单、风格圣经。
3. [[ai-generation-pipeline]] AI 生成管线：首帧 → 检查 → 分批出片段 → 挑 → 重做 → 剪。
4. [[budget-and-cost]] 成本控制：价格、预估、便宜的试验、及时止损。
5. [[review-checklist]] 成片自检清单：开头、节奏、字、声音、结尾、规格。
6. [[versions-and-ab]] 多版本与 A/B：不同开头、长度、画幅。
7. [[delivery-specs]] 交付规格：分辨率、帧率、响度、封面、发布文案。
8. [[retrospective]] 复盘：看数据，把经验存成笔记。

另一条路：照着一条爆款的结构重做，见 [[remake-workflow]]。做哪种视频、各自的打法，见 [[format-overview]]。

<!-- en -->
In 开拍 a video goes from idea to publication in roughly these steps: settle the brief → write the script and list the shots → get the material (the user's footage, generated shots, motion graphics) → propose a cut with a preview → revise → review → export the video and its publishing copy → look back after publishing. Changes get more expensive the later they come: a wrong brief wastes everything after it, so spend a few extra minutes on the first two steps and show the user the starting frames and the plan before generating.

In 开拍 a project is the workbench for one video: `media/` holds the material (generated files go there too), every revision of the cut is saved as a new version (`cut_propose`, `cut_edit`), `cut_export` renders the 1080p video into `output/`, and `works_update` records its title, group and cover. A method you'll repeat can be saved as a workflow (`workflow_save`); jobs that can run side by side go to background agents with `task_start`.

Read in this order:
1. [[creative-brief]]: goal, audience, platform, length, tone, must-haves.
2. [[pre-production]]: script, shot list, asset list, style bible.
3. [[ai-generation-pipeline]]: frames → check → clips in batches → pick → regenerate → cut.
4. [[budget-and-cost]]: prices, estimates, cheap tests, stopping early.
5. [[review-checklist]]: hook, pacing, text, sound, ending, specs.
6. [[versions-and-ab]]: different openings, lengths and aspect ratios.
7. [[delivery-specs]]: resolution, frame rate, loudness, covers, publishing copy.
8. [[retrospective]]: read the numbers and save the lessons as notes.

The other road: rebuilding a hit's structure with new material, see [[remake-workflow]]. For the kinds of video and their playbooks, see [[format-overview]].
