# 小红书教材图解 · xhs-source-cards

把文章、教材、文档里的关键信息整理成一篇可以照做的中文图文。由智能体理解原文、核对出处和改写，Python 负责提取本地文档文字、校验来源编号并排版。

![六张卡片的实际导出预览](preview.jpg)

## 在支持 Agent Skills 的客户端使用

```sh
npx skills add clf899/clf899 --skill xhs-source-cards
```

也可以将本目录完整放入客户端的技能目录。保留 scripts 和 references。准备 Python 3.10+、Pillow 10+、中文字体，PDF 文本提取另需 pdftotext。详见[运行说明](references/layout.md)。

> 用 $xhs-source-cards 读这几篇文章，给第一次用 AI 的家长做一篇小红书图解。先合并重复内容，标明哪些说法没有依据。围绕一个结果做 6 张图，用松绿配色。给我标题、配文、可编辑稿和各页出处。

## 不接 AI 也能预览排版

在此目录下运行以下命令。Linux 请先安装 fontconfig 和 Noto Sans CJK 字体，其他系统可指定字体文件。

```sh
python3 -m pip install "Pillow>=10"
python3 scripts/render.py references/example.json sample
```

- [示例数据](references/example.json)包含腾讯官方文档定位和虚构的教学场景。导出目录中查看 contact.jpg、1080×1440 PNG、cards.html、caption.txt、copy.txt 和 audit.md。
- 模板包括封面、步骤、参数、摘录、对比、检查表和真实截图。配色可选 pine、berry、ink。
- 扫描件及复杂表格应回原件核对。脚本只检查编号与版面，无法判断观点是否正确。示例未运行用户账户内的定时任务。工具不会自动发布笔记。
