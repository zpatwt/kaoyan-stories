# 28 考研英语词汇故事（101 篇版）

把《考研英语大纲》5530 词编成 101 篇双语小故事，每篇 55 词，逐句中英对照，
文末附「熟词僻义」加餐。零基础也能无痛读完。

![预览](docs/preview.png)

## 成品

- 覆盖大纲词表全部 **5530 词**（每篇 55 词，第 101 篇为剩余 30 个零词频基础词）
- **5544 句**中英逐句对照，**1015 条**熟词僻义加餐
- 打印版 425 页 / 平板版 452 页

成品 PDF 见 [Releases](../../releases)。

## 每篇文末附「本篇词表」

背单词不能只读故事。每篇故事末尾都附完整词表，把本篇 55 个目标词一次性列清，
方便读完故事后集中记忆、也方便脱离故事单独复习。

![本篇词表](docs/wordlist.png)

词表内容：

- **序号**：该词在大纲词表中的位置（第 1-5530），可对照总目录定位
- **单词**：原形，与故事正文中加粗标注的词一致
- **中文释义**：取自大纲词表
- 虚词（the/a/of 等）用灰色显示，实词深红，与正文配色一致

五栏排版，一页放完 55 词，不跨页。

## 快速开始

```bash
# 1. 下载词表（第三方数据，不随仓库分发）
python3 tools/fetch_wordlist.py

# 2. 生成每篇词表切分
python3 tools/build_plan.py

# 3. 构建全部 101 篇（校验 + 生成 Word）
python3 tools/build_all.py $(seq 1 101)

# 4. 生成封面与总目录
python3 tools/make_front.py

# 5. 转 PDF
python3 tools/to_pdf.py
```

依赖：`python-docx`、`pypdf`、`pymupdf`，以及 LibreOffice（`soffice`，用于转 PDF）。

## 目录结构

```
data/                 词表（下载后生成，不入库）
stories/p001.py ...   101 篇故事源（PAIRS 双语对照 + NOTES 加餐）
tools/
  fetch_wordlist.py   从上游下载词表
  build_plan.py       生成每篇 55 词切分
  verify.py           校验器（词覆盖/逐句对照/a-an/标点）
  typeset.py          打印级 Word 排版引擎
  build_all.py        批量构建（含 ast 语法预检）
  make_front.py       封面与总目录
  to_pdf.py           批量转 PDF
  merge.py            合并全册
```

## 排版设计

- 顶部标签：`第X天 · 第Y篇 | 单词 XXX-XXX (首词 - 尾词)`
- 双语标题 + 金色分隔线
- 目标词加粗，标词性和中文释义；虚词（the/a/of 等）用灰色弱化，实词深红
- 每句英文正下方紧跟中文翻译
- 文末「考研加餐 · 熟词僻义」+ 本篇词表

双版本：打印版（词表五栏紧凑，末页无空白）、平板版（字号放大）。

## 为什么用「智能重排」而非纯词频

纯词频排序的前 55 词几乎全是 the/be/a/to/of 等虚词，编不出有内容的故事。
智能重排（词频 x CEFR 难度 x 学术词汇 x 高级词汇）保证每篇 49-53 个实词。

## 许可

本仓库原创部分（故事文本、工具脚本、切分方案）采用 **[MIT 许可](LICENSE)**。

使用前请阅读 **[免责声明](DISCLAIMER.md)**（许可边界、内容准确性、责任限制）。

### 词表来源

词表来自 [exam-data/NETEMVocabulary](https://github.com/exam-data/NETEMVocabulary)，
依 **CC BY-NC-SA 4.0** 许可使用。详见 [NOTICE.md](NOTICE.md)。

- 词表不随本仓库分发，用 `tools/fetch_wordlist.py` 下载
- 故事中的词义标注取自该词表
- 每篇 55 词的切分、故事文本、熟词僻义加餐为本项目原创
- 本项目不含任何考研真题原文

## 使用建议

每天 1 篇，101 天完成第一轮：先读故事，再看加餐，最后过一遍文末词表。
之后按艾宾浩斯节奏复习。
