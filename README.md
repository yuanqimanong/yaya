# Yaya · 牙牙学语

[English](README.en.md) · [完整用法](docs/usage.md) · [安装与更新](INSTALL.md)

Yaya 是装在 AI 助手里使用的写作编辑 Skill。它可以去 AI 味、润色文档、核对事实、整理代码注释、优化提示词、学习样稿风格。明确询问写作来源时，它还会审阅正文和你提供的写作记录。

当前工作区核心版本为 **1.3.0**。改稿由你正在用的 AI 助手完成，本地 Python 工具负责规划任务、扫描措辞和检查受保护的内容，不需要另配模型账号、API Key 或后台服务。

## 自动选择编辑方式

直接说想改什么，Yaya 根据任务和材料决定加载哪些指导。

| 模式 | 适用情况 | 编辑方式 |
| --- | --- | --- |
| Lite | 日常润色、通知、短更新 | 精简套话，保留有用信息，理清指代与比较 |
| Professional | 专业领域、文档、数据稿、代码注释、提示词 | 复杂正文自动选择精简或完整复核，重点检查数据口径、责任分工和例外条件 |
| Style | 从样稿学习写法、跨题材迁移、应用风格卡 | 保留写作节奏和叙述方式，沿用目标材料的事实与保护要求 |

单纯要求“保留我的语气”不需要学习样稿。来源评估 `origin` 只在请求时运行，与三种编辑模式分开。详见[选择和复核条件](docs/usage.md#modes)。

## 开始使用

把这句话发给支持安装 Skill 的 AI 助手：

> 阅读 https://github.com/yuanqimanong/yaya/blob/main/INSTALL.md，从 main 分支安装默认中英核心。

装好后在聊天中输入：

```text
$yaya --help
$yaya human --domain tech --file README.md
$yaya origin -- 这里粘贴需要判断来源的文字。
```

第二条返回改好的稿子；要直接改文件，加 `--write`。也可以直接说：“用 Yaya 给这份 README 去 AI 味，按技术文档润色，直接修改文件。”

`$yaya` 和 `yaya` 只在聊天中使用，安装不会往终端的 PATH 里加命令。在终端查看帮助：

```text
python core/yaya/scripts/yaya.py --help
```

这条命令在源码仓库根目录运行；在已安装的 `yaya/` 目录中运行时，去掉 `core/yaya/`。命令里的文件必须放在 AI 助手能访问的位置，见[调用方式与文件规则](docs/usage.md#start)。

## 都能做什么

| 需求 | 命令 | 结果与详细用法 |
| --- | --- | --- |
| 去 AI 味 | `human` | 改写套话、空泛铺垫、机械重复和过度防御的表达；[用法](docs/usage.md#human) |
| 润色正文 | `polish` | 按读者、语气和领域改善表达与结构；[用法](docs/usage.md#polish) |
| 只审不改 | `review` | 列出原句、问题和建议；[用法](docs/usage.md#review) |
| 核对事实 | `verify` | 对照代码或给定来源，列出证据和未确认项；[用法](docs/usage.md#verify) |
| 整理代码注释 | `comment` | 参照附近代码修改普通注释，docstring 需单独指定；[用法](docs/usage.md#comment) |
| 优化提示词 | `prompt` | 整理提示词措辞，或调整下游回答的风格；[用法](docs/usage.md#prompt) |
| 学习样稿风格 | `style` | 从样稿提炼风格卡，也可用 `--base` 根据反馈另存新版。[用法](docs/usage.md#style) |
| 审阅写作来源 | `origin` | 说明哪些证据支持 AI 参与、哪些问题仍无法判断。[用法](docs/usage.md#origin) |
| 本地措辞扫描 | `scan` | 用有限的字面规则定位中英文候选；[用法](docs/usage.md#scan) |
| 比较原稿与改稿 | `check` | 检查受保护内容或 Python 普通注释的边界；[用法](docs/usage.md#check) |
| 检查安装 | `doctor` | 检查本地运行文件、语法和资源；[用法](docs/usage.md#doctor) |

每条命令只做表中对应的一件事。用自然语言可以组合任务，例如“先核对部署说明，再润色已确认的部分”。全部参数、默认值、输入输出和示例见[使用手册](docs/usage.md)。

## “这是 AI 写的吗”能判断到什么程度

```text
$yaya origin --file article.md
$yaya origin --file article.md --file revision-history.md
$yaya help origin
```

`origin` 只读审阅，给出 **AI 生成倾向、人工写作倾向或无法判断**，并说明依据。仅有正文时通常无法判断。草稿、修订历史和生成记录有助于区分人工撰写、AI 校对和 AI 生成。Yaya 不给出“AI 百分比”，也不会把 `scan` 命中的套话当作作者身份证明。[完整说明](docs/usage.md#origin)

## 去掉过度防御的表达

```text
$yaya human --focus direct --domain tech --file draft.md
$yaya review --focus direct --file draft.md
```

`direct` 只处理无效的否定对比、假想的反驳和重复的限定。例如：

> 改前：这不是要重新定义协作。新版通讯录支持按部门查找联系人。
>
> 改后：新版通讯录支持按部门查找联系人。

影响操作的条件照样保留，例如“只在连接超时后重试，最多两次”。规则按上下文判断，同样适用于 GPT、Opus、DeepSeek、豆包等模型写出的文字，没有按模型品牌划分的预设。[适用范围](docs/usage.md#human)

## 支持的领域和语言

| 领域 ID | 适合的材料 | 编辑时重点保留 |
| --- | --- | --- |
| `tech` | README、API、运行手册、故障说明、代码注释 | 接口、前置条件、默认值、实际配置、完成状态 |
| `finance` | 财报、经营指标、投资者沟通、已有风险说明 | 币种、期间、指标口径、同比/环比、预测与风险 |
| `data` | 实验、调查、看板、分析报告 | 样本、分母、时间窗、缺失值、相关与因果 |
| `academic` | 摘要、方法、结果、讨论、文献综述 | 研究设计、引用归属、证据强度、局限 |
| `business` | 工作邮件、进展、提案、客户通知 | 责任人、日期、价格、审批、交付条件与承诺 |

```text
$yaya domains
$yaya domains finance
$yaya polish --domain finance --audience 普通读者 --tone 简明 --file report.md
```

领域、读者、语气和语言各自独立选择。五个领域目前都是 `experimental`，覆盖范围和排除项见[领域说明](docs/usage.md#domains)。

核心自带 **简体中文 `zh-Hans`** 和 **英语 `en`**。其他语言按需安装：

| 语言 | ID | 语言 | ID |
| --- | --- | --- | --- |
| 繁体中文（台湾） | `zh-Hant-TW` | 西班牙语 | `es` |
| 繁体中文（香港） | `zh-Hant-HK` | 巴西葡萄牙语 | `pt-BR` |
| 日语 | `ja` | 俄语 | `ru` |
| 韩语 | `ko` | 阿拉伯语（从右到左） | `ar` |
| 法语 | `fr` | | |

台湾和香港的用词、字形和语体不同，所以分成两个包，互不替代；`zh-MO` 使用香港包。所有语言包都是实验性的编辑指导。`scan` 的字面规则只有简体中文和英语。[语言选择与安装](docs/usage.md#language)

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [完整用法](docs/usage.md) | 每条命令的参数、默认值、输入输出和常见错误 |
| [组合工作流](docs/workflows.md) | 技术核对、金融改稿、风格复用与恢复 |
| [本地工具](docs/local-tools.md) | 终端扫描、保护检查、docstring 授权、批量证据、退出码 |
| [安装与更新](INSTALL.md) | 核心与语言包的安装、校验、更新、卸载和回滚 |
| [设计](docs/design.md) / [贡献](CONTRIBUTING.md) | 模块职责、扩展方式、开发检查 |
| [测试](tests/README.md) | 脚本、构建测试和 24 条中英文写作评测用例 |
| [语言包规范](docs/language-pack-spec.md) | 包格式、解析规则和新语言贡献 |

开发检查在仓库根目录运行，需要 Python 3.10+：

```text
python -m unittest discover -s tests -v
python scripts/build_release.py
```

构建结果写入 `dist/`。本地工具只用 Python 标准库。改文件时保留可恢复的原稿或 diff；机械检查通过后，仍要核对原意和读感。

[MIT License](LICENSE)
