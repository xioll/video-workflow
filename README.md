# Video Workflow · 视频剪辑工作流

一个给 Codex 使用的中文视频剪辑技能。从一个选题、一批素材或已有工程出发，先确定剪法，再把审核过的内容做成可播放样片和可编辑的成片。适用于教程、软件分享、访谈、口播及无旁白短片，也支持按截图或时间码局部返修。

## 安装

1. [下载技能包](dist/video-workflow.zip?raw=1)。
2. 将压缩包里的 `video-workflow` 文件夹解压到 Codex 的技能目录。Windows 默认为 `%USERPROFILE%/.codex/skills/`，设置过 `CODEX_HOME` 时使用其下的 `skills/`。解压后应能找到 `skills/video-workflow/SKILL.md`。
3. 在该环境中新开一个 Codex 会话，输入下面的请求即可开始。

~~~text
$video-workflow 把这段操作录屏剪成约两分钟的软件介绍。先让我确认方向，脚本通过后再做样片。
~~~

## 审片流程

| 环节 | 可以检查什么 |
| --- | --- |
| 确认方向 | 受众、发布平台、片长、推荐剪法和素材缺口 |
| 审核脚本 | 解说片看口播稿和分镜，访谈看原话和时间码，无旁白片看镜头与节奏表 |
| 看样片 | 用连续 15～30 秒检查字幕、声音、关键操作的引导和转场 |
| 验收成片 | 看全片与质检记录，按截图或时间点提出返修，保留之前确认的版本 |

## 环境与文件

项目管理脚本使用 Python 3.10 或以上版本，依赖 Python 标准库。完整制作需另外准备 OpenFilm（桌面版及 CLI）、FFmpeg 和 FFprobe。复杂动效可配合 `adu-motion-video`。在线配音需自行配置有权使用的服务，技能包不含模型、账号凭据或媒体素材。

- [SKILL.md](SKILL.md) 给出各阶段的操作与确认条件。
- [执行指南](references/usage.md) 介绍环境检查、统一命令、交付和返修。
- [剪辑细则](references/editing.md) 涵盖字幕、操作引导、音画衔接与质检。
- [模板](assets/templates/) 包含方向、分镜、素材清单与交付文案等文件。
- [动效依赖许可](assets/ADU-LICENSE) 随附在技能包中。
