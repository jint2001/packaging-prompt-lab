# Packaging Prompt Lab

用一组固定主题检验包装生图提示词，找出每款礼盒最适合做封面的版本。

A Codex skill for packaging design prompts and visual reviews. Compare the same themes across versions, flag regressions, and choose a cover per theme.

[English quick start](#english-quick-start) · [示例评分表](examples/scores.csv) · [示例复盘](examples/review.md) · [MIT](LICENSE)

## 为什么要逐个主题选图

下面是一组虚构的演示数据。第三版均分最高，但「松林晨雾」的封面应该选第二版。

| 主题 | V1 | V2 | V3 | 建议 |
| --- | ---: | ---: | ---: | --- |
| 松林晨雾 | 66 | **94** | 87 | 用 V2。V3 加入的雾气削弱了字标和盒底轮廓。 |
| 夏日青柠 | 75 | 89 | **98** | 用 V3。侧光让压纹更清楚，字标暗边也保住了对比度。 |
| 同组均分 | 70.5 | 91.5 | **92.5** | 逐个主题挑选，避免用均分掩盖局部退步。 |

「松林晨雾」下一轮可以这样改写。

> 保留深绿纸上的单枝松针压纹和金属字标。雾气只出现在盒盖后方的远景，盒底与台面之间留一条清晰的接触阴影。

把图片缩到手机封面大小再看一遍。能辨认字标、看清盒底，而且仍有晨雾感，才算这次改写有效。

## 在 Codex 中使用

把下面这句话发给 Codex。

```text
请用 $skill-installer 从 https://github.com/jint2001/packaging-prompt-lab 安装仓库根目录的 Skill，路径为 .，技能名为 packaging-prompt-lab。
```

也可手动安装到个人技能目录。若已有同名目录，请先检查本地改动。

```sh
git clone https://github.com/jint2001/packaging-prompt-lab.git "${CODEX_HOME:-$HOME/.codex}/skills/packaging-prompt-lab"
```

重启 Codex 或新开会话后，试试下面任一条指令。

**只写提示词**

> $packaging-prompt-lab 为「深海月光」设计一款香水礼盒。主色深蓝，材质为磨砂纸和银箔，给我一条 3:4 的小红书封面生图提示词，先不出图。

**只评现有图片**

> $packaging-prompt-lab 对照我上传的三个版本。先给出每版提示词改了什么，再标出低分图和改后降分的图，分别推荐保留哪个版本。不要重新生图。

**从问题图迭代**

> $packaging-prompt-lab 从现有样图中选两个最难的主题，固定输入再改一轮，每个主题生成一张。把原图、改图、扣分理由和下一轮建议放在一起。

## 用 Python 离线算分

在仓库根目录运行，使用 Python 3.9 或更高版本，仅需标准库。

```sh
python3 scripts/review.py examples/scores.csv > report.md
python3 -m unittest discover -s tests -v
```

先由人或能看图的模型逐项评分。脚本读取 CSV，核对总分，按组比较同一批主题，再输出 Markdown 报告。它不会读图、联网或触发付费生图。

- 品牌辨识和主题落地各占 25%，结构材质和缩图可读各占 20%，氛围占 10%。
- 低于 80 分建议返工。若错标或结构失真，在「硬伤」列写明原因，即使总分很高也会排除。
- 将参考图编辑、纯文字生图和不同模型分组，避免混算。完整字段和判断标准见[评分说明](references/scoring.md)。

出图取决于当前环境的图像工具。Dify 和 APIMart 仅是[可选的工作流示例](references/packaging.md)，本仓库不含密钥、品牌原图或线上应用。请勿把密钥、客户图片或未公布的设计提交到公开 Issue。

## English quick start

Install the repository root as `packaging-prompt-lab` using the clone command above. In Codex, attach your images and try this prompt.

> $packaging-prompt-lab Compare these packaging versions. Answer in English. Explain each prompt change, flag regressions, and recommend one cover per theme. Use only the attached images.

The optional Python script takes **existing ratings** and produces a Chinese Markdown report. Keep the [example CSV](examples/scores.csv) headers intact. Rate brand recognition, theme, physical structure, thumbnail clarity and mood from 1 to 5. Use separate groups for different generation methods. The sample scores are fictional. No API key is needed to run the example.

## 反馈与贡献

如果这套方法帮你选出了更好的封面，欢迎点 **Star**。也欢迎在 [Issues](https://github.com/jint2001/packaging-prompt-lab/issues) 分享脱敏的反例，附上主题、改了哪句提示词，以及你希望看到的变化。

[MIT License](LICENSE) © 2026 jint2001
