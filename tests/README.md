# 测试

## 工程测试

在仓库根目录运行以下命令，检查本地脚本、发布构建和评测工具。单元测试不调用模型。

```text
python -m unittest discover -s tests -v
```

| 文件 | 覆盖内容 |
| --- | --- |
| `test_commands.py` | 命令解析、帮助、任务计划、目录（catalog）校验 |
| `test_writing_modes.py` | 三种模式选择、正文复杂度、按需复核、受保护的写入边界与只读任务 |
| `test_draft_review.py` | Professional 复核深度选择、阈值、代码排除、全文与约束保留、差异提示、编辑定位和整批拒绝 |
| `test_check_rewrite.py` | 改稿前后的机械保护检查与显式授权 |
| `test_prose_scan.py` | 链接、公式、占位符、日期时间与数量的保护范围 |
| `test_detect_tells.py` | 本地措辞扫描、排除区域与规则文件校验 |
| `test_comments.py`、`test_docstrings.py` | Python 普通注释与 docstring 的修改边界 |
| `test_edit_evidence.py` | 批量编辑证据的快照与核对 |
| `test_packs.py` | 语言标签、包的解析、安装、替换、删除与回滚 |
| `test_doctor.py` | 安装诊断 |
| `test_release.py` | 发布包内容、校验和、可重复构建与迁移后的运行 |
| `test_editorial_cases.py` | 评测请求可解析、导出时隐藏评审条件、缺项统计和评分格式 |

文件操作在临时目录中完成，测试结束后自动清理。Windows 缺少创建符号链接的权限时，相关测试会显示跳过。

## 写作评测

[1.3.0 发布前复测](evals/professional-1.3.0-final.md)记录最终版与 1.1.0 的两轮匿名盲评，另列起稿会话的观察和文本量。此前的[混合复核回归](evals/professional-1.3.0.md)比较了原候选包、裸模型、1.1.0 和 1.2.0。两次的 1.3.0 构建包、评审方式不同，按文内 SHA-256 区分。

[1.2.0 新长文测试](evals/professional-1.2.0.md)对比了两种复核流程和裸模型的质量及文本量。[1.1.0 三组回归结果](evals/modes-1.1.0.md)记录了自动选模式、旧版和裸模型在同一批 17 题上的差异及评测限制。完整原文、逐题回答和评语仅保存在本机。

默认导出固定的 24 题。另有 [8 条扩展题](evals/extended.json)，包含两份本仓库文档的冻结节选（`docs/workflows.md` 和 `README.en.md`）及六条合成材料，覆盖跨段审批条件、收益遗漏与臆造、财务纠错和双语风格迁移。两套题分开导出和汇总。

```text
python tests/evals/review.py --suite extended
python tests/evals/review.py --suite extended --case VOICE-ZH --case VOICE-EN
python tests/evals/review.py --suite extended --ratings extended-ratings.json
```

跨版本比较时，保存旧包、题库和逐题回答的校验值。将旧版 Yaya 记作 `baseline`，新版记作 `skill`。同一题使用完全相同的命令、请求和材料，各自加载对应版本的指南。评分前逐一核对候选与最终回答。可交换左右顺序再独立评一次，同向偏好、两轮平局和两轮分歧分开记录，避免重复计票。注明评审来自人员还是模型。

[cases.json](evals/cases.json) 从 `f227f1f` 的五个历史用例集选取了 24 条中英文合成材料，显式命令补充了 `--` 分隔符。覆盖技术、财务、数据、学术、商务、提示词、风格、来源判断与只读任务。用例用于回归检查，不能据此估算作者识别准确率。

1. 用 `python tests/evals/review.py` 导出全部请求。也可用 `python tests/evals/review.py --case DIR13 --case REL-TECH-2` 选择子集。输出只有 ID、请求和材料，不包含评审标准。
2. 对每条请求使用独立上下文，分别运行普通编辑和启用 Yaya 的版本。控制模型、参数和材料一致，保留原稿、请求和完整输出。对照组使用同一编辑意图，去掉专属命令语法。记录模型版本、Skill 提交和运行失败。
3. 人工对照 `checks` 审阅事实关系和任务范围。比较两份文字的自然度时，先隐藏来源并随机排列，评审完成后再还原对应关系。没有对照时省去 `preference`。
4. 用下面的格式记录人工判断。示例只说明字段含义，不代表一次真实评测。

```json
{
  "DIR13": {"meaning": true, "task": true, "overedited": false, "voice": true, "preference": "tie"},
  "REL-TECH-2": {"meaning": true, "task": true}
}
```

`meaning`、`task` 分别表示原意保留和任务完成。`control: keep` 的材料另填 `overedited`，记录是否过度改写。带 `voice: true` 的材料另填 `voice`，记录是否保留或正确提炼了风格。可选的 `preference` 取 `skill`、`baseline` 或 `tie`。

```text
python tests/evals/review.py --case DIR13 --case REL-TECH-2 --ratings ratings.json
```

脚本离线汇总各项的肯定数、已评数、偏好票数和未评 ID。退出码 0 表示所选用例均已评分，1 表示仍有缺项，2 表示输入有误。缺失输出保留为未评，不要填作通过。只把脱敏后的评测结论写入项目记录，原始输出留在本地。
