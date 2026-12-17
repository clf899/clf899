# 小红书图文制作规格

运行环境为 Python 3.10+ 和 Pillow 10+。Linux 安装 fontconfig 与 Noto Sans CJK SC 常规、粗体。也可将 XHS_REGULAR 和 XHS_BOLD 设为本地中文字体绝对路径，TTC 字库用 XHS_INDEX 选择字面。PDF 提取另需 Poppler 的 pdftotext。无需浏览器、密钥或外部 API 来排版。原始资料的阅读、语义提炼和事实核查由使用 Skill 的智能体完成。

## 试运行

从技能根目录执行，输出目录须不存在。

```sh
python3 scripts/render.py references/example.json sample
```

按 example.json 的结构在项目工作区写 deck.json。用 UTF-8 编码。给成品改字时优先改 JSON 后重新生成。网页也可编辑 SVG 文字，改长时应重新排版。不要把作者核对表或未脱敏资料发给读者。

- series 为短系列名。theme 可选 pine 松绿、berry 酒红或 ink 靛蓝。titles 是两条备选标题，caption 是独立可读的发布文案。
- facts 为事实 ID 对应的对象，source 是来源名或网址，loc 是页码、时间戳或小节，claim 是含条件的转述。skipped 列出未读取来源、未验证项和限制。不记录私人本地路径。
- pages 按阅读顺序排列。每页有 type、label（短栏目名）、title 和 refs（事实 ID 数组）。通用 note 可补一行具体提醒。refs 只核对编号是否存在，事实是否被原文支持仍要逐项复查。

| type | 适用内容 | 额外字段 |
| --- | --- | --- |
| cover | 首图，第一行讲痛点，第二行承诺可见结果 | title 用换行分两行，各约 8 字。lead 两行以内。badge 短关键词或时间，result 两行结果 |
| steps | 操作过程 | rows 含 2–3 组 [动作, 说明] |
| fields | 设置项或术语 | rows 含 3–4 组 [短字段, 值] |
| quote | 可复制指令、示范话术 | 单行标题，body 约 80–110 字。自动另存 copy.txt |
| compare | 两个方案、正误对比 | rows 恰好两组 [标签, 例子]，每例不超过约 42 字 |
| check | 验收、避坑 | rows 含 2–3 组 [检查点, 怎么做] |
| shot | 真实操作截图 | 单行标题，image 为 JSON 同目录或子目录中脱敏裁图的相对路径，alt 说明截图，note 指明点哪里 |

每组 rows 是含两个字符串的数组。shot 留给图片的区域是 948×690 像素，长截图先裁出关键局部。输出为 1080×1440 PNG、预览 contact.jpg、单文件 cards.html、标题配文 caption.txt 及作者核对表 audit.md。报错提示页码时缩短对应文字，保持字号。HTML 文字取决于阅读设备的字库，发布用 PNG。
