# 第三方数据来源与许可

## 考研英语大纲词表

本仓库的 `data/netem_reranked.json` 与 `data/netem_full_list.json`
**不随仓库分发**，需通过 `python3 tools/fetch_wordlist.py` 从上游下载。

- 来源仓库：https://github.com/exam-data/NETEMVocabulary
- 数据内容：《2024 年全国硕士研究生招生考试英语（一）考试大纲词汇表》全部 5530 词，
  含词频、释义、英式音标、CEFR 等级、学术/高级词汇标记
- 许可：**CC BY-NC-SA 4.0**（署名 - 非商业 - 相同方式共享）
- 许可全文：https://creativecommons.org/licenses/by-nc-sa/4.0/

### 本项目的使用方式

1. 词表仅在本地下载和使用，未修改、未再分发
2. 排序采用上游提供的「智能重排」版本（词频 x CEFR 难度 x 学术词汇 x 高级词汇）
3. 每篇 55 词的切分方案、故事文本、熟词僻义加餐为本项目原创

### 署名

> 词表数据来自 exam-data/NETEMVocabulary，依 CC BY-NC-SA 4.0 许可使用。

### 许可义务提示

若你基于本项目再创作并公开分发：

- 需保留上述署名
- 不得用于商业用途
- 衍生作品须采用相同许可（CC BY-NC-SA 4.0）

## 其他

本项目未包含任何考研真题原文。熟词僻义加餐中的搭配示例为通用英语搭配，
不引用具体真题文本。
