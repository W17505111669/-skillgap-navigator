# SkillGap Navigator 中文版

SkillGap Navigator 是一个 Codex Skill，用来帮助学生从当前水平出发，找到通往目标实习或初级岗位的最高 ROI 路线。

它不是通用学习计划。它回答的是：

> 为了最快提升求职回报，我现在最该先学什么？

## 适用场景

- 简历弱、项目少、GPA 普通、实习经历少。
- 目标是 AI、机器学习、大模型、数据科学、AI 后端、AI 产品等方向。
- 时间有限，例如只剩 2 个月，需要先做最短可投递路径。
- 已经落后，需要砍掉低 ROI 任务并重新规划。

## 快速运行

生成英文 Markdown：

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format markdown
```

生成中文 Markdown：

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format markdown --language zh
```

只校验输入，不生成路线：

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --validate-only
```

维护模型时查看健康状态：

```bash
python scripts/score_route.py --format model-audit-json
```

## 中文版本包含什么

- `assets/markdown_zh_CN.json`：中文标题、表头、固定话术、技能名、技能说明和项目建议。
- `assets/output_template.zh-CN.md`：中文报告骨架。
- `--language zh`：确定性中文 Markdown 报告入口。

中文模式会翻译报告结构、技能名、优先级、阶段、证据说明、风险提醒和项目建议。底层 JSON 字段、schema、action code、证据引用仍保持英文稳定键，方便集成和测试。

## 输出章节

1. 当前诊断
2. 技能差距雷达
3. 高 ROI 学习顺序
4. 最短实习路径
5. 每周计划
6. 先别浪费时间在这些事上
7. 简历项目建议
8. 风险提醒
9. 每周调整策略

## 验证

当前项目包含单元测试、schema 约束、CLI smoke、JSON 解析和 skill quick validate。修改中文版本时，至少运行：

```bash
python -B -m unittest discover -s tests -v
python -B -m json.tool assets/markdown_zh_CN.json
python -B scripts/score_route.py --input examples/weak-ai-student.json --format markdown --language zh
```
