# LLIE Research Agent · 低光图像增强查新助手

**[阅读综合综述与创新性论证](review.md)**　·　[210 条题名矩阵](matrix.csv)　·　[论文复现与 GPU 实验](https://github.com/leoizigong/MR-Illuminate/blob/main/report.md)

这个 Agent 研究一个可以用代码和实验回答的问题。MR. Illuminate 在采样时用反演特征覆盖自注意力结果，能否跳过即将被覆盖的计算？它从相关工作中查找可能推翻该想法的先例，记录搜索失败，生成待核查清单，最后用逐图计时和像素摘要检验实验主张。

## 运行

使用 Python 3.11 或 3.12 标准库即可回放。无需 GPU、模型权重、密钥或原复现仓库。命令在本仓库根目录执行。

```bash
git clone https://github.com/leoizigong/LLIE-Research-Agent.git
cd LLIE-Research-Agent
python -B -X utf8 study.py
python -B -X utf8 -m unittest -v
git diff --exit-code
```

回放会重建三份分支综述、矩阵、阅读清单和根目录的 `review.md`。联网重检使用新目录，避免改写已提交的证据。

```bash
python -B -X utf8 study.py --live --out live/round-01
```

只想试一个课题时，复制 [topic.json](topic.json)，修改研究问题、种子词、相邻领域和特征组，再用下面的单分支入口。离线回放应使用相同配置和已有目录。综合分析器的六组特征与论证材料专用于 MR. Illuminate，换课题后应相应重做。

```bash
python -B -X utf8 agent.py --live --config topic.json --rounds 3 --size 8 --out live/quick
python -B -X utf8 agent.py --config topic.json --out live/quick
```

## Agent 如何工作

借鉴[李宏毅 2026 春 HW2「AI Agent as an AI Engineer」](https://speech.ee.ntu.edu.tw/~hylee/ml/2026-spring.php)的迭代思路。本项目的任务是提出可反驳的判断、调用检索工具、根据观测调整查询并验证结果。

```mermaid
flowchart LR
  A[候选主张与种子词] --> B[选择覆盖最少的特征]
  B --> C[arXiv 与 Crossref]
  C --> D[去重并记录新增与失败]
  D -->|还有轮次| B
  D -->|停止| E[按跨组命中安排阅读]
  E --> F[人工核查源码与专利条款]
  F --> G[比较实验记录并生成综述]
```

|步骤|证据与规则|
|---|---|
|规划|[agent.py](agent.py) 先查种子。随后优先补查命中最少的特征，零新增时转向邻域。达到轮数限制或候选用尽后停止。|
|检索|arXiv 使用题名和摘要，Crossref 只读题名。保存题名、来源、网址、命中词和每轮计数。请求失败与空结果分开记录。|
|反馈|[analyze.py](analyze.py) 按六组特征计数，同时出现反演或注入与复用或跳算线索时加 3 分。优先级只安排阅读顺序。|
|核查|[study.py](study.py) 将候选与[来源记录](sources.json)按链接匹配，标注待审材料。若发现单一来源覆盖四个条件，提示暂停创新主张。|
|验证|[逐图计时样本](samples)来自[固定复现提交](https://github.com/leoizigong/MR-Illuminate/tree/e3ee5735f61e8e2329c3eab7387a08441137c134/course/results)。重复、缺失和复用计数异常会中止生成。哈希不一致会触发撤回等价结论。|

本次运行使用规则规划器。可在联网时追加 `--ollama 本机模型名`，让本地模型隔轮建议短语。建议重复、格式错误或模型不可用时退回规则。未使用该可选功能生成已发布综述。联网模式会向文献源发送检索短语，避免包含保密内容。

## 检索结果与边界

|快照|轮数|各自保留|相对前面分支新增|
|---|---:|---:|---:|
|[低光增强](evidence/review.md)|9|97|97|
|[扩散加速](efficiency/review.md)|10|110|90|
|[同模型与邻域](targeted/review.md)|7|30|23|

共 26 轮，合并 210 个规范化题名。联网结果会随索引变化。原复现仓库保留早期两组的 187 条记录。独立版补入 23 条新题名。

人工核查资料由 [sources.json](sources.json) 和 [argument.md](argument.md) 提供。每条依次为类别、名称、网址、核查范围、已有机制、差异判断、四项证据标记。A–D 分别对应同一步跨阶段寻址、判定完整覆盖后跳算、直接返回投影后值和单次消费核查。Y 表示已证实，N 表示所查实现与该条件相反，? 表示未确认。[reviewed.json](reviewed.json) 保留早期分支的补充说明。联网重检不会自动更新这些人工核查材料。

综述把自动检索、人工解读与历史 GPU 实验分开标注。关键词漏检、摘要不全、预印本异名和未公开申请都会限制查新结论。项目没有作出专利授权保证。

## 版本与来源

从[课程项目](https://github.com/leoizigong/MR-Illuminate/tree/e3ee5735f61e8e2329c3eab7387a08441137c134/course)中拆出检索程序和快照，保留 [MIT 许可与上游声明](LICENSE)。使用 `git log --oneline` 查看拆分、补查和测试提交。文献和专利的权利归原权利人所有。
