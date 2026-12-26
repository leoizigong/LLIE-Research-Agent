# 相关工作与反例检索

DDIM 反演后按时间步逆序消费上采样块的输出投影，计算不满足条件时回到原注入路径，验证免重算的损失与时间界限。

检索时间（UTC） 2026-12-26T11:31:57.431826+00:00。去重保留 44 条。arXiv 检查标题及摘要，Crossref 只检查标题。匹配词用于安排精读顺序，不能判定技术等同。

## 检索轨迹

|轮次|查询|选取理由|原始返回或错误|新增|
|---|---|---|---|---|
|1|diffusion models + feature injection|LLM 选择 1 · draft · 父节点 0|{'arXiv': 8, 'Crossref': 8}|15|
|2|diffusion models + self attention injection|LLM 选择 1 · draft · 父节点 0|{'arXiv': 2, 'Crossref': 8}|9|
|3|diffusion models + attention caching|LLM 选择 1 · draft · 父节点 0|{'arXiv': 4, 'Crossref': 8}|9|
|4|diffusion models + lossless acceleration|LLM 选择 1 · draft · 父节点 0|{'arXiv': 5, 'Crossref': 8}|11|

## 大模型决策记录

父节点 0 为新方向。得分为新增题名数加上同时命中至少两组特征的新题名数的两倍。完整候选见 [search.json](search.json)。

- 第 1 轮 · local / DeepSeek-R1-Distill-Qwen-1.5B-Q4_K_M · LLM 选择 1 · draft · 父节点 0 · 6 个候选 · 得分 17
- 第 2 轮 · local / DeepSeek-R1-Distill-Qwen-1.5B-Q4_K_M · LLM 选择 1 · draft · 父节点 0 · 7 个候选 · 得分 11
- 第 3 轮 · local / DeepSeek-R1-Distill-Qwen-1.5B-Q4_K_M · LLM 选择 1 · draft · 父节点 0 · 7 个候选 · 得分 9
- 第 4 轮 · local / DeepSeek-R1-Distill-Qwen-1.5B-Q4_K_M · LLM 选择 1 · draft · 父节点 0 · 7 个候选 · 得分 13

## 按证据缺口补查

- 反演命中 2 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22diffusion+models%22+%22DDIM+inversion%22)
- 跨阶段注入命中 10 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22diffusion+models%22+%22feature+injection%22)
- 免计算命中 0 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22diffusion+models%22+%22skip+attention%22)
- 投影缓存命中 3 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22diffusion+models%22+%22output+projection%22)
- 无损核对命中 7 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22diffusion+models%22+%22lossless%22)

## 需优先复核的文献

按特征组命中数降序排列，同分优先显示较新记录。完整记录见同目录 JSON。

- [SceneTextStylizer: A Training-Free Scene Text Style Transfer Framework with Diffusion Model](https://arxiv.org/abs/2510.10910v1) · 2025 · 反演（inversion）、跨阶段注入（feature injection）
- [From Reusing to Forecasting: Accelerating Diffusion Models with TaylorSeers](https://arxiv.org/abs/2503.06923v2) · 2025 · 投影缓存（feature caching）、无损核对（lossless）
- [Real-World Image Variation by Aligning Diffusion Inversion Chain](https://arxiv.org/abs/2305.18729v3) · 2023 · 反演（inversion）、跨阶段注入（self attention injection/attention injection）
- [360FST: Fusing Spherical and Style LoRAs for Stylized 360-Degree Panoramic Image Generation](https://arxiv.org/abs/2612.33018v1) · 2026 · 跨阶段注入（feature injection）
- [Orthogonal feature injection and multimodal conditioning for structure-preserving image editing in diffusion models](https://doi.org/10.1016/j.sigpro.2026.110756) · 2026 · 跨阶段注入（feature injection）
- [DiffuMamba-H-8B: Efficient Diffusion Language Modeling with a Hybrid State-Space Backbone](https://arxiv.org/abs/2612.36106v1) · 2026 · 无损核对（exact）
- [LinCa: Accelerating Diffusion Models via Learnable Decomposed Feature Caching](https://doi.org/10.1007/978-3-032-37553-7_26) · 2026 · 投影缓存（feature caching）
- [Efficient Concept Unlearning in Latent Diffusion Models via Feature Caching](https://doi.org/10.1007/978-3-032-31920-3_37) · 2026 · 投影缓存（feature caching）
- [DFlash: Block Diffusion for Flash Speculative Decoding](https://arxiv.org/abs/2602.06036v2) · 2026 · 无损核对（lossless）
- [Dynamic Video Generation: Shaping Video Generation Across Time and Space](https://arxiv.org/abs/2605.21042v2) · 2026 · 无损核对（lossless）
- [CAPTAIN: Semantic Feature Injection for Memorization Mitigation in Text-to-Image Diffusion Models](https://arxiv.org/abs/2512.10655v1) · 2025 · 跨阶段注入（feature injection）
- [RichControl: Structure- and Appearance-Rich Training-Free Spatial Control for Text-to-Image Generation](https://arxiv.org/abs/2507.02792v5) · 2025 · 跨阶段注入（feature injection）
- [OmniInsert: Mask-Free Video Insertion of Any Reference via Diffusion Transformer Models](https://arxiv.org/abs/2509.17627v1) · 2025 · 跨阶段注入（feature injection）
- [Morse: Dual-Sampling for Lossless Acceleration of Diffusion Models](https://arxiv.org/abs/2506.18251v2) · 2025 · 无损核对（lossless）
- [FREE: Uncertainty-Aware Autoregression for Parallel Diffusion Transformers](https://arxiv.org/abs/2511.20390v1) · 2025 · 无损核对（lossless）

## 人工整理的对照材料

以下条目单独维护，含网页检索的专利，不计入自动检索数。

- 原项目 [MR. Illuminate · CVPR 2026](https://github.com/joshua-cho-story/MR-Illuminate/blob/013e013e0ab2112dfa5d43f2dc87d34aee4ee328/main_utils.py#L155-L174)。上采样块的采样自注意力在合头后被已存结果覆盖，反演缓存和注意力替换均已有实现。 本次从被覆盖的写入反向追踪，省掉不影响最终值的运算。
- 论文 [Plug-and-Play Diffusion Features for Text-Driven Image-to-Image Translation](https://openaccess.thecvf.com/content/CVPR2023/html/Tumanyan_Plug-and-Play_Diffusion_Features_for_Text-Driven_Image-to-Image_Translation_CVPR_2023_paper.html)。通过注入扩散特征和自注意力信息保持空间布局。 不能把特征注入本身当作创新。
- 论文 [Real-World Image Variation by Aligning Diffusion Inversion Chain](https://arxiv.org/abs/2305.18729)。RIVAL 结合反演链、跨图像自注意力注入与逐步分布对齐。 跨图注入不一定完整覆盖采样结果，不能普遍省略采样注意力。
- 论文 [DiTFastAttn: Attention Compression for Diffusion Transformer Models](https://arxiv.org/abs/2406.08552)。利用邻近时间步相似性和空间局部性等冗余压缩注意力。 本项目配对同一时间步反演与采样，不对相邻时间步作近似。
- 预印本 [FeatFix: Reuse What You Verify through Local Exact-Feature Correction for Faster Cached Diffusion Inference](https://arxiv.org/abs/2607.27842)。重新利用验证时已有的精确特征修正局部预测。 精确特征复用已有先例。这里判定当前计算必被完全覆盖，且无额外验证前向。
- 专利 [CN118536554B](https://patents.google.com/patent/CN118536554B/zh)。利用窗口注意力和全注意力之间的残差进行加速。 本实验不引入窗口近似，也不缓存两种注意力之间的残差。
- 专利 [US20260111733A1](https://patents.google.com/patent/US20260111733A1/en)。第 1 项按数据结构选择跳层并读取紧邻前轮输出，第 5 项追加校准。 本项目按同层同时间步跨阶段取值。

## 下一步

先读《SceneTextStylizer: A Training-Free Scene Text Style Transfer Framework with Diffusion Model》。逐项查正文和相关专利，重点看免计算、投影缓存、无损核对。
检索范围有限。未命中可能源于同义表达、索引缺失或查询失败，不能证明首创或可获专利。
