# need-analysis｜需求分析 · 市场需求发掘 · 简历撰写

需求分析 Agent Skill：把零散的用户反馈、访谈、评论、工单，或一个行业/政策/竞品素材，压成**可决策、可复算、可证伪**的需求清单。用于岗位jd＋简历攥写会有奇效

兼容 Claude Code / Codex / Cursor / OpenClaw 等读取 `SKILL.md` 标准的 Agent。

## 它和别的需求分析 Skill 有什么不同

多数同类 Skill 是"报告生成器"：输入一句话，输出一套漂亮框架。本 Skill 是"判定流水线"，三个环节都有硬纪律：

1. **入口有人群筛选**（ICP screen）：素材先分 匹配/不匹配/存疑，防止聚类被非目标人群污染。
2. **中间有可审计的编码聚类**：编码六要素、频次矩阵、Touch Test（簇名必须抽象成机制句，话题不是洞察）、矛盾/离群/意外/缺席四张必查清单。
3. **出口有可复算排序和必出的判定清单**：评分公式 `S = 6I + 6U + 4R + 4W - 3C`，价值维度触底一票否决；被排除的伪需求必须列明理由。

其他特性：

- 双路径：A 从对话/数据挖需求（五步：信号抽取→方案剥离→三层追问→隐含需求探针→编码聚类）；B 从行业框架推需求缺口（五类结构错配算子 + Claim 台账）。
- 五级证据分层 L1–L5，"用户断言"与"行为实证"分开，断言不得单独支撑优先判定。
- 实验卡带失败标准（kill criteria），且必须在看数据之前写死。
- 可选竞品覆盖模式：四态覆盖（含"被错误满足"）+ Missed JTBD + 护城河四问。
- 输出四件套：结论、需求清单、反需求、判定清单；深度模式加交叉矩阵与确认区。

## 安装

**方式一：clone 到技能目录**

```bash
# Claude Code（个人级）
git clone https://github.com/kkcgoodjob/need-analysis.git ~/.claude/skills/need-analysis

# 项目级
git clone https://github.com/kkcgoodjob/need-analysis.git .claude/skills/need-analysis
```

其他 Agent 放到对应的 skills 目录即可（如 `.agents/skills/`、`.codex/skills/`）。

**方式二：npx skills**

```bash
npx skills add kkcgoodjob/need-analysis
```

## 使用

直接用自然语言触发：

- "分析一下这些客户反馈"（附访谈稿/评论/工单）
- "这个行业现在缺什么"（附行业报告/政策/框架）
- "帮我评估这几条需求的优先级"

批量打分与报告生成（可选，Python 3 标准库，无第三方依赖）：

```bash
python scripts/score_needs.py needs.csv --out scored.csv --md scored.md
python scripts/build_report.py scored.csv --kill kill.csv --title "需求分析" --out report.md
```

CSV 必需列：`need_id, subject, statement, I, U, R, W, C`（评分取 1/3/5）。

## 结构

```
├── SKILL.md                  # 入口分流、双路径工作流、输出契约、质量红线
├── references/
│   ├── need-schema.md        # 需求原子 9 字段、证据分级 L1–L5、陈述文法
│   ├── intake-customer.md    # 路径 A：ICP 筛选、信号抽取、编码聚类
│   ├── intake-industry.md    # 路径 B：五类错配、Claim 台账、框架扫描格
│   ├── competitive-coverage.md # 模式 C：覆盖四态、护城河四问
│   ├── prioritization.md     # 评分公式、一票否决、实验卡
│   ├── probe-library.md      # 追问探针、歧义词表、假设登记簿
│   ├── output-templates.md   # 速诊/标准/深度三档模板
│   └── examples.md           # 正反例
└── scripts/
    ├── score_needs.py        # 批量打分、排序、陈述质量自检
    └── build_report.py       # 报告骨架生成
```

## 设计来源

方法论综合了 JTBD、Kano、Mom Test、Opportunity Solution Tree、扎根理论编码（codebook / touch test）与商业分析（BABOK 式歧义审查、假设登记簿），并针对"AI 需求分析常见的三种注水"（把方案当需求、把趋势当需求、堆清单不做判断）做了显式防御。

部分机制直接借鉴了以下开源仓库（均为 MIT 或可自由使用许可），在此致谢：

| 仓库 | 借鉴的机制 |
|---|---|
| [45ck/business-analysis-skills](https://github.com/45ck/business-analysis-skills) | 追问探针库、歧义标记词表、假设登记簿、证据缺口审查 |
| [cookiy-ai/user-research-skill](https://github.com/cookiy-ai/user-research-skill) | 编码六要素、批次继承、频次矩阵、Touch Test、矛盾/离群/缺席分析 |
| [Elsevanderberg1/product-discovery-skills](https://github.com/Elsevanderberg1/product-discovery-skills) | ICP 素材三分类筛选（匹配/不匹配/存疑） |
| [liangdabiao/market-insight-claude-skill](https://github.com/liangdabiao/market-insight-claude-skill) | 痛点/痒点/爽点识别问句、"真实竞争对手不是同类产品"视角 |

## License

MIT
