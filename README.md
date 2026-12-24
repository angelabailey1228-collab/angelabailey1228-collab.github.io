![王贝乐 · 华东师范大学统计学 · 数据分析、量化研究与 AI 产品](assets/masthead.png)

**[在线作品集](https://angelabailey1228-collab.github.io/)　 /　 [作品集 PDF](Beile_Portfolio.pdf)　 /　 [经历与荣誉](profile/README.md)　 /　 [体验 QuantLens](https://angelabailey1228-collab.github.io/projects/quantlens/QuantLens_Demo.html)　 /　 [产品需求文档](projects/quantlens/QuantLens_Demo_PRD.docx)**

我在华东师范大学读统计学。我关心怎样用有限的标注预算评估模型，以及怎样把复杂的量化结果讲给业务团队听。

## 成果速览

| [![北京公共充电站 · 853 万笔订单中，怎样区分站点规模与单位功率产出？](projects/ev-analysis/cover.png)](projects/ev-analysis/README.md) | [![多模态皮肤影像识别 · 在 198 类纯图像迁移任务中，文本监督后融合的 Top-1 为 62.78%。](projects/deep-learning/cover.png)](projects/deep-learning/README.md) |
| :---: | :---: |
| [![AI 模型抽样审计 · 核验 500 条时，八层奈曼分配较简单随机抽样的 RMSE 低 24.91%。](projects/sampling-audit/cover.png)](projects/sampling-audit/README.md) | [![BSD68 图像去噪 · 统一配置在中等噪声下胜出 20 张，强噪声下只胜出 1 张。](projects/bsd68-doe/cover.png)](projects/bsd68-doe/README.md) |

点击图表可查看实验设计、数据口径与复核代码。

## 项目索引 · 10 项

### 商业与数据分析

| 项目 | 方法 | 关键问题或发现 |
| --- | --- | --- |
| **[北京公共充电站](projects/ev-analysis/README.md)**<br>多元统计分析 | PCA · 典型相关 | 853 万笔订单中，怎样区分站点规模与单位功率产出？ |
| **[上海精品夜市](projects/night-market/README.md)**<br>市场调研负责人 | 分层调查 · 结构方程 | 从 684 份问卷筛出 365 名到访者，用 2,137 条评论核对体验。 |
| **[芯片材料产业化](projects/business-model/README.md)**<br>挑战杯 · 上海市特等奖 | 财务建模 · 情景分析 | 拆解代加工与配件销售，比较回款周期对资金缺口的影响。 |

### 机器学习与统计推断

| 项目 | 方法 | 关键问题或发现 |
| --- | --- | --- |
| **[多模态皮肤影像识别](projects/deep-learning/README.md)**<br>深度学习 | PubMedCLIP · DINOv2 | 在 198 类纯图像迁移任务中，文本监督后融合的 Top-1 为 62.78%。 |
| **[AI 模型抽样审计](projects/sampling-audit/README.md)**<br>抽样调查 | HT 估计 · 奈曼分配 | 核验 500 条时，八层奈曼分配较简单随机抽样的 RMSE 低 24.91%。 |
| **[BSD68 图像去噪](projects/bsd68-doe/README.md)**<br>试验设计 | 全因子试验 · 响应面 | 统一配置在中等噪声下胜出 20 张，强噪声下只胜出 1 张。 |
| **[心理健康研究助手](projects/rag/README.md)**<br>子项目负责人 | RAG · QDoRA | 从 294 个数据集条目出发，核查检索证据能否支撑回答。 |

### 量化研究与产品

| 项目 | 方法 | 关键问题或发现 |
| --- | --- | --- |
| **[QuantLens 组合分析台](projects/quantlens/README.md)**<br>独立模拟原型 | 压力测试 · 产品设计 | 用交互原型、PRD 和单页周报向业务方解释配置变化。 |
| **[LAMP-FT 多智能体研究](projects/lamp-ft/README.md)**<br>科研助理 | 时间序列 · 消融实验 | 对齐 2,038 个观测日，区分语言信息增益与额外调用成本。 |
| **[链上行为与事件验证](projects/onchain/README.md)**<br>研究设计 | 时间留出 · 分组评价 | 用按事件等权的对照，识别热门事件对命中率的影响。 |

## 数据与复核

课程项目提供团队实验的汇总值与复核脚本。研究、竞赛和量化产品中的独立示例使用模拟数据，原始问卷、患者记录、交易策略和合作方内部资料不在仓库中。

在仓库根目录运行下列命令可依次查看 9 个已登记示例。当前版本使用 Python 3.10 或更高版本的标准库。

```bash
python portfolio.py run
```

[查看维护说明](MAINTAIN.md)
