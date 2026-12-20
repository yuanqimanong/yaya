# Yaya · 牙牙学语

[English](README.en.md) · [下载 v1.3.0](https://github.com/yuanqimanong/yaya/releases/tag/v1.3.0) · [安装与更新](INSTALL.md) · [使用手册](docs/usage.md)

Yaya 是给 AI 助手用的写作编辑 Skill。你可以让它删掉套话、按读者的需要重排文档，或照着样稿的节奏写。改稿时，它会核对数字、条件、责任人和原文里的不确定性。

> **原稿**　目前我们正在积极推进索引的重建工作，预计将于周四完成。在此期间，用户仍然可以正常使用搜索功能。
>
> **改稿示例**　我们正在重建索引，预计周四完成。期间可以照常搜索。

“预计”保留了时间上的不确定性，读者也能一眼看到搜索是否受影响。

## 安装与试用

在 Codex 聊天中发送下面这行请求，安装简体中文和英文核心。

```text
$skill-installer Install https://github.com/yuanqimanong/yaya/tree/v1.3.0/core/yaya
```

手动安装时，从 [v1.3.0 发布页](https://github.com/yuanqimanong/yaya/releases/tag/v1.3.0) 下载 `yaya-core-1.3.0.zip` 和 `catalog.json`，按[安装指南](INSTALL.md#2-install-the-core)校验并解压。已有安装请先看[更新与回滚](INSTALL.md#4-update-remove-or-roll-back)。

在下一轮聊天中试试这条命令。`--` 把[命令参数和原文](docs/usage.md#start)分开。

```text
$yaya human -- 目前我们正在积极推进索引的重建工作，预计将于周四完成。在此期间，用户仍然可以正常使用搜索功能。
```

也可以直接说：“用 Yaya 给这段通知去 AI 味，保留预计完成时间和对用户的影响。”

改稿由当前 AI 助手完成，无需额外的模型账号、API Key 或后台服务。本地工具使用 Python 3.10+ 标准库，负责任务规划、措辞扫描和文件检查。

## 编辑文件

把文件放在助手能访问的位置。下面三条命令按需选一条。

| 你想做什么 | 在聊天中输入 |
| --- | --- |
| 先看问题和理由 | `$yaya review --domain tech --file README.md` |
| 查看改稿，保留原文件 | `$yaya polish --domain tech --file README.md` |
| 只改简介，直接写回 | `$yaya polish --domain tech --file README.md --write -- 只改简介，保留命令和链接。` |

`--file` 指定文件，`--write` 请求写回。批量修改时，Yaya 会先保留当前工作区里的原稿，包括未提交的改动。详见[文件与权限](docs/usage.md#files)。

## 选择写作任务

| 需求 | 命令 | 你会得到什么 |
| --- | --- | --- |
| 去 AI 味 | [`human`](docs/usage.md#human) | 减少空泛铺垫、重复和套话。加 `--focus direct` 可集中处理多余的反驳和限定 |
| 润色 | [`polish`](docs/usage.md#polish) | 按读者、语气和领域调整措辞与结构 |
| 只审不改 | [`review`](docs/usage.md#review) | 有问题的原句、理由和修改建议 |
| 核实说法 | [`verify`](docs/usage.md#verify) | 对照代码或指定来源，列明证据和未确认项 |
| 整理代码注释 | [`comment`](docs/usage.md#comment) | 结合附近代码修改普通注释，docstring 需单独指定 |
| 优化提示词 | [`prompt`](docs/usage.md#prompt) | 改写提示词本身，或调整它要求的回答风格 |
| 学习样稿 | [`style`](docs/usage.md#style) | 提炼可复用的风格卡，支持根据反馈另存新版 |
| 审阅写作来源 | [`origin`](docs/usage.md#origin) | 只读审阅正文与写作记录，说明能判断什么、还缺哪些证据 |
| 扫描措辞 | [`scan`](docs/usage.md#scan) | 本地规则匹配的词句和位置，供逐项判断 |
| 比较两个版本 | [`check`](docs/usage.md#check) | 受保护内容或 Python 普通注释的差异 |
| 检查安装 | [`doctor`](docs/usage.md#doctor) | 本地文件、语法和资源的检查结果 |

输入 `$yaya --help` 查看命令，或用 `$yaya help origin` 查询单项用法。每条命令只选一个任务。想组合操作，可以说：“用 Yaya 对照 config.py 核对部署说明，再润色已确认的部分。”

### 复用团队写法

先从样稿提取风格卡，再用它改另一篇稿子。收到反馈后，用 `--base` 选中旧卡，另存新版。请把示例文件名换成自己的，`--save` 需要一个新路径。

```text
$yaya style --file sample.md --save team-style.md
$yaya polish --style team-style.md --file draft.md
$yaya style --base team-style.md --file feedback.md --save team-style-v2.md
```

风格卡描述句长、节奏和叙述方式。新稿的数字、观点和经历以新稿材料为准。只想保留自己的语气，直接告诉助手即可。

### 能看出是不是 AI 写的吗？

```text
$yaya origin --file article.md --file revision-history.md -- 第一份是成稿，第二份是修改记录。
```

只有正文时，可以省去第二份文件和末尾的说明，但通常难以确定来源。草稿、修改历史和生成记录有助于区分人工撰写、AI 校对与 AI 生成。Yaya 只在你询问时评估，给出**偏向 AI 生成、偏向人工写作或无法判断**的理由，不提供百分比。`scan` 命中的套话不能证明作者身份。

## Yaya 怎样决定复核深度

| 自动选择的模式 | 用在什么地方 | 编辑重点 |
| --- | --- | --- |
| Lite | 日常消息、通知、短更新 | 精简措辞，保留行动条件和读者关心的变化 |
| Professional | 文件、专业稿件、复杂正文、注释和提示词 | 按任务加载指导。需要复核的正文自动选择精简或完整复核 |
| Style | 学习样稿或使用风格卡 | 迁移表达习惯，沿用目标材料的事实和文档约束 |

两种复核都对照原文和初稿。**精简复核**检查事实、数字和步骤能否接上。**完整复核**还会逐节核对责任分工、前提、例外和比较口径，适用于多文件、财务或数据分析、数字密集及多方协作的稿件。详见[选择条件](docs/usage.md#modes)和[五篇长文复测](tests/evals/professional-1.3.0-final.md)。

## 领域和语言

可单独设置领域、读者、语气和语言。五个[领域](docs/usage.md#domains)均为实验性指导。

| 领域 | 常见材料 | 重点核对 |
| --- | --- | --- |
| `tech` | README、API、运行手册 | 前置条件、接口、默认值与实际配置 |
| `finance` | 财报、经营指标 | 币种、期间、同比或环比、预测与风险 |
| `data` | 调查、实验、分析报告 | 样本、分母、时间窗、相关与因果 |
| `academic` | 摘要、方法、文献综述 | 研究设计、引用归属、证据强度和局限 |
| `business` | 邮件、提案、客户通知 | 责任人、审批、价格和交付承诺 |

```text
$yaya domains
$yaya domains finance
$yaya polish --domain finance --audience 普通读者 --tone 简明 --file report.md
```

核心自带简体中文 `zh-Hans` 和英语 `en`，本地 `scan` 规则也覆盖这两种语言。以下语言包可[按需安装](INSTALL.md#3-add-a-requested-language)。

| 语言 | ID | 语言 | ID |
| --- | --- | --- | --- |
| 繁体中文（台湾） | `zh-Hant-TW` | 西班牙语 | `es` |
| 繁体中文（香港） | `zh-Hant-HK` | 巴西葡萄牙语 | `pt-BR` |
| 日语 | `ja` | 俄语 | `ru` |
| 韩语 | `ko` | 阿拉伯语（从右到左） | `ar` |
| 法语 | `fr` | | |

所有语言包均为实验性编辑指导。台湾与香港的用词和语体分别处理，两个包互不替代。`zh-MO` 使用香港包。详见[语言选择](docs/usage.md#language)。

## 本地工具与开发

`$yaya` 和 `yaya` 是聊天入口，安装后不会向终端 PATH 添加命令。从源码仓库根目录运行以下命令可查看帮助、执行测试和构建发布包。

```text
python core/yaya/scripts/yaya.py --help
python -m unittest discover -s tests -v
python scripts/build_release.py
```

构建结果写入 `dist/`。在已安装的 `yaya/` 目录里，用 `python scripts/yaya.py --help` 查看帮助。终端里的编辑命令只生成任务计划，由 AI 助手执行。机械检查能定位差异，交付前仍需核对原意和读感。

[写作评测](tests/README.md)包含 24 道基础题和 8 道扩展题，单元测试不会调用模型给文章打分。

[组合工作流](docs/workflows.md) · [本地工具](docs/local-tools.md) · [设计](docs/design.md) · [语言包规范](docs/language-pack-spec.md) · [贡献](CONTRIBUTING.md) · [版本记录](CHANGELOG.md) · [MIT License](LICENSE)
