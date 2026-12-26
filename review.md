# 低光扩散增强中的自注意力复用

**研究问题**　MR. Illuminate 在采样阶段重新计算自注意力，随后用反演特征覆盖结果。哪些计算可以安全省略？

本次将候选贡献限制在单图、冻结权重、完整覆盖情形下的跨阶段复用。已核对的单一来源中，尚未确认同时公开第 3 节的四个条件的记录。未核实的细节仍可能构成反例。

[Agent 说明](README.md) · [逐篇筛查矩阵](matrix.csv) · [补查队列](prior_art.md) · [代码与实验报告](https://github.com/leoizigong/MR-Illuminate/blob/e3ee5735f61e8e2329c3eab7387a08441137c134/report.md)

**另附模型实验**　[本地 DeepSeek 检索记录](deepseek-demo/review.md)展示 4 轮真实模型选择及反馈，共保留 44 条分支内题名。下表的原始三组检索由规则规划器完成，模型实验单独统计。 选中编号依次为 [1, 1, 1, 1]，与规则首选一致。比原始矩阵多出 2 个题名。采集时间与返回数量有差异，无法据此证明模型提升了检索效果。

## 1　检索如何改变了选题

|检索分支|UTC 日期|轮数|分支内题名|新增题名|来源调用失败|
|---|---|---:|---:|---:|---:|
|[低光增强](evidence/review.md) |2026-12-16|9|97|97|0|
|[扩散加速](efficiency/review.md) |2026-12-16|10|110|90|0|
|[同模型及邻域](targeted/review.md) |2026-12-26|7|30|23|0|

合计 26 轮，按规范化题名保留 **210** 条。arXiv 检查题名和摘要，Crossref 只检查题名。不同标题的预印本与正式稿可能重复。下方 17 项人工核对材料含补充来源，不能与自动检索数相加。

检索先从低光恢复出发，再转向扩散模型中的冗余计算。最后以原模型名称补查直接后续工作，并在没有新增题名时切换到图像编辑等邻域。以下为自动识别的阅读线索。

- 反演或注入与加速共同命中 1 条。先核对 [AdaDiffSR: Adaptive Region-aware Dynamic Acceleration Diffusion Model for Real-World Image Super-Resolution](https://arxiv.org/abs/2410.17752v1)。
- 注入与复用候选词共同命中 1 条。先核对 [MotifFlow: Training-Free, Self-Contained Style Transfer from Color to Motif in Rectified Flow Transformers](https://arxiv.org/abs/2611.33371v2)。
- 低光与反演共同命中 2 条。先核对 [Fast Training-Free Low-Light Video Enhancement with a Frozen Image Diffusion Prior](https://arxiv.org/abs/2611.22551v1)。

排序仅使用题名和已保存的命中词。attention output 可能只是讨论注意力输出，lossless 也可能指蒸馏目标。必须回到方法本身确认谁在读取原始张量。

## 2　相关工作与技术选择

### 从亮度恢复到结构保持

增强质量和加速是两个不同问题。固定作者的亮度调制、种子与轨迹后，才能把时间差定位到注意力实现。

|来源与核对范围|已有方法|对本项目的约束|
|---|---|---|
|[GDP](https://arxiv.org/abs/2304.01247) · 摘要|用预训练生成扩散先验统一处理复原和增强任务。|说明可以借助生成先验改善退化图像。这里要定位的是固定模型内部可删除的运算。|
|[联合频域先验](https://arxiv.org/abs/2411.13961) · 摘要|在扩散采样中组合小波与傅里叶域的光照和结构信息。|改变引导信号可能同时改变颜色、结构及耗时，无法单独验证无损加速。|
|[Cho 等早期预印本](https://arxiv.org/abs/2412.13401) · 摘要|利用预训练扩散模型及其内部特征，无需针对输入做优化。|与正式论文作者相同。题名去重可能把同一研究的不同版本分开，不能把它们当作独立实验证据。|
|[MR. Illuminate](https://openaccess.thecvf.com/content/CVPR2026/papers/Cho_MR._Illuminate_Zero-Shot_Low-Light_Image_Enhancement_with_Diffusion_Prior_CVPR_2026_paper.pdf) · 式 (1)、(2) 与图 7|调制全局统计，再通过反演自注意力特征恢复局部结构。|任务、调制、反演注入均属于作者贡献。判断可否跳算需要看实际实现。|
|[基于 MR 的视频增强](https://arxiv.org/abs/2611.22551) · 摘要|对运动补偿后的输入做时域融合，在非关键帧传播关键帧增强偏移量，缩短部分轨迹。|这是直接扩展同一模型的先例。跨帧传递依赖运动配准，本实验固定单张输入与全部时间步。|

### 从特征注入到完整覆盖

要判断原始输出是否仍被使用。只替换注意力权重、局部掩码或利用两路结果做差时，都可能需要保留原始分支。

|来源与核对范围|已有方法|对本项目的约束|
|---|---|---|
|[Plug-and-Play Diffusion Features](https://openaccess.thecvf.com/content/CVPR2023/html/Tumanyan_Plug-and-Play_Diffusion_Features_for_Text-Driven_Image-to-Image_Translation_CVPR_2023_paper.html) · 摘要及方法|注入空间特征和自注意力信息以保持编辑图像的布局。|保留注意力图时仍可能需要新值向量，不能据此直接返回完整输出。|
|[RIVAL](https://arxiv.org/abs/2305.18729) · 摘要|对齐反演链并通过跨图自注意力传递参考图信息。|只共享部分特征时，本轮查询仍可改变输出。|
|[AdaDiffSR](https://arxiv.org/abs/2410.17752v1) · 摘要|根据信息增益动态选步，渐进注入原图特征。|同时命中注入和加速。它改变步序，本实验以 25 步反演加 25 步采样隔离层内开销。|
|[CatVersion](https://arxiv.org/abs/2311.14631) · 摘要|在文本编码器的键和值上拼接嵌入，学习个性概念与基类的差异，并在注意力输出上形成残差。|inversion 指向个性化学习，attention output 仍参与残差计算。仅凭两词共现不能推断有同一步 DDIM 投影缓存。|
|[MotifFlow](https://arxiv.org/abs/2611.33371v2) · 摘要|用原生注意力输出和注入输出之间的差值引导潜变量更新。|补查中同时命中 attention output 与 attention injection。原生结果另有消费者，直接跳算会改变引导量。|

### 从近似缓存到精确复用

相似度方法要控制近似误差。这里的机会来自程序本身对返回值的指定，可以用数据依赖判断删除条件。

|来源与核对范围|已有方法|对本项目的约束|
|---|---|---|
|[DiTFastAttn](https://arxiv.org/abs/2406.08552) · 摘要|利用空间局部性、邻步相似性与条件冗余压缩计算。|邻步输出相似不足以推出本步逐像素相同。|
|[DisCa](https://arxiv.org/abs/2602.05449v3) · 摘要|在视频扩散中学习特征预测器，并研究兼容蒸馏的缓存。|摘要中的 lossless 修饰蒸馏，不能根据这个词判定缓存结果逐元素相等。|
|[FeatFix](https://arxiv.org/abs/2607.27842) · 摘要|利用验证时已计算的精确特征，在选定位置纠正完整的近似块输出。|已经有整块精确替换先例。这里的输出由反演分支指定，不需要对采样输入额外运行核验块。|

### 最接近的实现

论文公式描述 Q、K、V 注入。判断可删除计算时，以公开源码中实际写入和读取位置为准。

|来源与核对范围|已有方法|对本项目的约束|
|---|---|---|
|[MR 上游实现](https://github.com/joshua-cho-story/MR-Illuminate/blob/013e013e0ab2112dfa5d43f2dc87d34aee4ee328/main_utils.py#L148-L181) · attention_feature_injection|按位置、时间与层取反演特征，先计算采样注意力，覆盖批内首项后再投影。|最接近的起点。单图时覆盖已存在，原函数仍计算注意力和投影，读取使用 get。|

### 权利要求逐项对照

2026-12-26 通过 Google Patents 人工补查。专利条目不计入题名检索数，以下核对范围限于所列权利要求。

|来源与核对范围|已有方法|对本项目的约束|
|---|---|---|
|[CN118536554B](https://patents.google.com/patent/CN118536554B/zh#claims) · 权利要求 1–4|用全注意力与窗口注意力间的残差及阈值决定计算路径，在部分迭代重用残差。|本方案不构造窗口路径或残差，直接读取对应反演输出。|
|[US20260111733A1](https://patents.google.com/patent/US20260111733A1/en#claims) · 权利要求 1、5|第 1 项按数据结构选择是否执行指定层，跳过时读取紧邻前一轮的层值。第 5 项追加校准和阈值判断。|重用层输出已有先例。关键区别是跨阶段按同时间步寻址，通常不取紧邻上一轮。仅凭无需校准无法区分第 1 项。|
|[CN122391410A](https://patents.google.com/patent/CN122391410A/zh#claims) · 权利要求 8、9|第 9 项从属于第 8 项，以当前和上一时间步的中间特征相似度与阈值比较，选择历史特征或重新去噪。|本项目判据来自完整覆盖语义，不测量前后特征相似性。第 9 项还需结合其引用项理解。|

### 哪些来源应优先继续查

下列候选同时命中反演或注入，以及复用或加速。排序由特征组计数和跨组加权决定。已核对标记仅按链接标识匹配，不代表已审阅全部正文。

- [AdaDiffSR: Adaptive Region-aware Dynamic Acceleration Diffusion Model for Real-World Image Super-Resolution](https://arxiv.org/abs/2410.17752v1) · 已附核对记录 · 命中词 feature injection
- [CatVersion: Concatenating Embeddings for Diffusion-Based Text-to-Image Personalization](https://arxiv.org/abs/2311.14631v2) · 已附核对记录 · 命中词 attention output / inversion
- [MotifFlow: Training-Free, Self-Contained Style Transfer from Color to Motif in Rectified Flow Transformers](https://arxiv.org/abs/2611.33371v2) · 已附核对记录 · 命中词 attention injection / attention output

复查检索式　[扩散模型 注意力 缓存 复用 特征 跳过 去噪 计算](https://patents.google.com/?q=%E6%89%A9%E6%95%A3%E6%A8%A1%E5%9E%8B+%E6%B3%A8%E6%84%8F%E5%8A%9B+%E7%BC%93%E5%AD%98+%E5%A4%8D%E7%94%A8+%E7%89%B9%E5%BE%81+%E8%B7%B3%E8%BF%87+%E5%8E%BB%E5%99%AA+%E8%AE%A1%E7%AE%97) · [diffusion attention cache timestep skip computation self attention output projection diffusion models](https://patents.google.com/?q=diffusion+attention+cache+timestep+skip+computation+self+attention+output+projection+diffusion+models)

## 3　候选创新的成立条件

**候选技术名称：基于完整覆盖判定的扩散反演自注意力投影复用方法。** 技术目标是在冻结模型和固定采样步数下，消除不影响返回值的局部前向计算，同时限制缓存的存活时间。

### 为什么能删，什么时候不能删

以某个上采样子块为例。反演时多头合并结果为 $H_i$，同时间步采样时新算出的结果为 $H_s$。记 $P$ 为输出投影、评估态 dropout 和缩放的组合。原实现先计算 $H_s$，随后执行 $H_s[0]\leftarrow H_i$。当批量只有一项时，替换后的整批就是 $H_i$。在同一投影、相同运算配置且层内没有额外输入残差时，有

$$
Y_s=P(H_i)=Y_i .
$$

该式没有假定 $H_s$ 与 $H_i$ 数值接近。等价依据来自替换后实际参与计算的张量。若批量为二，第二张图仍依赖 $H_s[1]$。若还需要差值 $H_s-H_i$ 做引导，删去 $H_s$ 会破坏另一路输出。两种情形均不适用。

|条件|实现决策|可以推翻该条件的情形|
|---|---|---|
|A 同一步同一层跨阶段对应|用 UNet 位置、注意力名、时间步、层号及子块号联合索引|两条时间表不匹配，或同一个键被多次调用|
|B 识别完整覆盖并跳过无效分支|限单样本、三维输入、无掩码、无层内残差的评估态自注意力，保留交叉注意力|局部注入、批内多样本或原始输出另有用途|
|C 复用投影后的完整值|反演只保留投影后张量，采样直接返回，省去第二次投影|动态适配器切换、随机 dropout 或不同缩放系数|
|D 读取即释放并检查消费数量|读取时弹出缓存，每图应保存和命中 25×3×3＝225 项|多消费者需要同一特征，或有未消费条目|

[实现与保护条件](https://github.com/leoizigong/MR-Illuminate/blob/e3ee5735f61e8e2329c3eab7387a08441137c134/course/replay.py#L5-L70) · [计数检查](https://github.com/leoizigong/MR-Illuminate/blob/e3ee5735f61e8e2329c3eab7387a08441137c134/course/run.py#L46-L59)

代码检查输入形状、设备和部分运行条件。冻结权重、无其他消费者和串行执行由当前模型与实验设置保证。不能把当前钩子直接当成任意网络的自动证明器。缓存缺失时需要保留原始注入所需的特征，若只剩投影后值且条件改变，应中止本次复用，不能静默切换成无注入采样。

### 新颖性与创造性分开判断

**单一来源检验。** 最接近的公开实现已经有 A，也已经进行单样本覆盖。新增的是利用这一事实省略采样注意力、将复用位置跨过投影并约束生命周期。FeatFix 说明完整特征替换已有先例。美国申请第 1 项说明跳层并读取历史输出也已有先例。查新必须核实整套条件何时共同出现。

**组合反驳。** 如果审阅者从上游覆盖语句出发，先删除对返回值无影响的计算，再把确定性投影移到缓存侧，最后按最后一次使用释放内存，可能自然得到同一结果。这是最强的创造性反对理由。跨阶段的键对齐、只存一种表示、遇到状态变化即拒绝以及对消费次数的核验，是本实现为避免错配所做的工程设计。这些设计有实际用途，能否超出常规程序优化仍待论证。

**可验证的技术方案。** 反演时登记可复用的目标层和时间步，保存对应投影输出。采样命中并满足完整覆盖条件时，直接交付已保存值并释放该项。输出图像前核验消费计数和残余缓存。性能比较以固定同一组输入、权重和随机种子为前提。先检验输出，再谈速度。

## 4　用工作站数据检验主张

RTX 3090，600×400，单图、半精度，各分支先预热再轮换顺序。base 为同环境作者注入路径，pre 省去注意力但保留投影，projected 直接复用投影后结果。每张图每个分支正式计时一次。Agent 从原始记录按图配对，不重新执行 GPU 推理。

|划分|对照|张数|与基线哈希一致|平均时间，秒|峰值，MiB|
|---|---|---:|---:|---:|---:|
|LOLv1|base|15|15|1.7250|3227.57|
|LOLv1|pre|15|15|1.6614|2921.03|
|LOLv1|projected|15|15|1.6578|2921.03|
|LOLv2-Real|base|100|100|1.7486|3227.57|
|LOLv2-Real|projected|100|100|1.6772|2921.03|
|合并|base|115|115|1.7455|3227.57|
|合并|projected|115|115|1.6747|2921.03|

所有已测分支的解码像素摘要一致。 projected 与 base 一致 115/115 张，快于基线 115 张。平均耗时降幅 4.06%，配对时间差中位数 70.21 ms，峰值已分配显存减少 306.54 MiB。

在 LOLv1 上，pre 减去 projected 的平均耗时差仅 3.69 ms。两者都在读取后释放缓存。缺少只释放而不跳算的对照，不能将全部收益归给投影复用或释放中的某一项。

共享工作站的单次计时不代表其他设备上的稳定加速率。像素核对只覆盖解码后的 8 位输出，无法推出全部中间浮点状态逐位相同。 [LOLv1 原始记录](https://github.com/leoizigong/MR-Illuminate/blob/e3ee5735f61e8e2329c3eab7387a08441137c134/course/results/v1/run.csv) · [LOLv2-Real 原始记录](https://github.com/leoizigong/MR-Illuminate/blob/e3ee5735f61e8e2329c3eab7387a08441137c134/course/results/v2/run.csv)

## 5　查新结论与复核条件

已核对的单一来源中，尚未确认同时公开第 3 节的四个条件的记录。未核实的细节仍可能构成反例。

将“使用缓存”“精确特征替换”或“加速 MR. Illuminate”单独作为贡献都过宽。此次可复核的贡献是给出适用条件、实现并测量该特定组合。现有证据不足以证明全球首创或达到专利授权标准。保存的快照不包含所有专利族、未公开申请或全部论文正文。

发现同层同时间步跨阶段直接读取投影输出且一次性释放的早期实现时，应更新 [核对记录](sources.json)，复查公开日期和使用条件。若不同分辨率或精度出现像素差异，应缩小适用范围，并分别测量仅释放、仅跳算和二者组合。
