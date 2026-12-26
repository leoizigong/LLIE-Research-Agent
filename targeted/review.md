# 相关工作与反例检索

检验 MR. Illuminate 是否已有跨阶段的注意力输出复用，重点排除同模型的后续改进及图像编辑领域先例。

检索时间（UTC） 2026-12-26T11:07:53.565434+00:00。去重保留 30 条。arXiv 检查标题及摘要，Crossref 只检查标题。匹配词用于安排精读顺序，不能判定技术等同。

## 检索轨迹

|轮次|查询|选取理由|原始返回或错误|新增|
|---|---|---|---|---|
|1|MR. Illuminate + diffusion|核对主问题|{'arXiv': 1, 'Crossref': 12}|2|
|2|MR. Illuminate + low light|核对主问题|{'arXiv': 1, 'Crossref': 12}|0|
|3|MR. Illuminate + video|核对主问题|{'arXiv': 1, 'Crossref': 12}|0|
|4|diffusion inversion + attention output|补查投影后复用，已有 0 条|{'arXiv': 0, 'Crossref': 12}|1|
|5|MR. Illuminate + attention output|补查投影后复用，已有 0 条|{'arXiv': 0, 'Crossref': 12}|0|
|6|diffusion editing + attention output|补查投影后复用，已有 0 条|{'arXiv': 0, 'Crossref': 12}|7|
|7|diffusion models + attention output|补查投影后复用，已有 0 条|{'arXiv': 11, 'Crossref': 12}|20|

## 按证据缺口补查

- 投影后复用命中 4 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22MR.+Illuminate%22+%22attention+output%22)
- 跨阶段注入命中 4 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22MR.+Illuminate%22+%22attention+injection%22)
- 省略计算命中 0 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22MR.+Illuminate%22+%22skip%22)
- 等价性命中 0 条。[继续核查专利全文与权利要求](https://patents.google.com/?q=%22MR.+Illuminate%22+%22exact%22)

## 需优先复核的文献

按特征组命中数降序排列，同分优先显示较新记录。完整记录见同目录 JSON。

- [MotifFlow: Training-Free, Self-Contained Style Transfer from Color to Motif in Rectified Flow Transformers](https://arxiv.org/abs/2611.33371v2) · 2026 · 投影后复用（attention output）、跨阶段注入（attention injection）
- [CatVersion: Concatenating Embeddings for Diffusion-Based Text-to-Image Personalization](https://arxiv.org/abs/2311.14631v2) · 2023 · 投影后复用（attention output）、跨阶段注入（inversion）
- [Fast Training-Free Low-Light Video Enhancement with a Frozen Image Diffusion Prior](https://arxiv.org/abs/2611.22551v1) · 2026 · 跨阶段注入（inversion）
- [Conditioning Matters: Stabilizing Inversion and Attention in Diffusion Image Editing](https://doi.org/10.1007/978-3-032-37657-2_22) · 2026 · 跨阶段注入（inversion）
- [Remember, but Drop the Clocks: Training-Free Denoising Residuals for Multimodal Diffusion Language Models](https://arxiv.org/abs/2612.11920v1) · 2026 · 投影后复用（attention output）
- [MAST: Mask-Guided Attention Control for Training-Free Regional-Multi Style Transfer](https://arxiv.org/abs/2604.12281v2) · 2026 · 投影后复用（attention output）
- [MR. Illuminate: Zero-Shot Low-Light Image Enhancement with Diffusion Prior](https://doi.org/10.1109/cvpr54509.2026.00793) · 2026 · 仅主题相关
- [Self-Attention Decomposition for Training Free Diffusion Editing](https://doi.org/10.1109/icassp55912.2026.11460432) · 2026 · 仅主题相关
- [Melodia: Training-Free Music Editing Guided by Attention Probing in Diffusion Models](https://doi.org/10.1609/aaai.v40i3.37204) · 2026 · 仅主题相关
- [Complementary Internal Responses for Input-Level Backdoor Detection in Text-to-Image Diffusion Models](https://arxiv.org/abs/2612.25377v1) · 2026 · 仅主题相关
- [FreqForcing: Autoregressive Long Video Generation via Spectral Self-Anchoring](https://arxiv.org/abs/2607.27110v3) · 2026 · 仅主题相关
- [TRACER: Temporal Response-Aware Calibration for Error Reduction in Quantized Causal World Models](https://arxiv.org/abs/2612.35525v1) · 2026 · 仅主题相关
- [Heat Diffusion Models - Interpixel Attention Mechanism](https://doi.org/10.1007/978-3-032-31236-5_1) · 2026 · 仅主题相关
- [Improving cell localization with attention-guided diffusion models](https://doi.org/10.1016/j.engappai.2025.113507) · 2026 · 仅主题相关
- [Correspondence-Attention Alignment for Multi-View Diffusion Models](https://doi.org/10.1109/cvpr54509.2026.00221) · 2026 · 仅主题相关

## 下一步

先读《MotifFlow: Training-Free, Self-Contained Style Transfer from Color to Motif in Rectified Flow Transformers》。逐项查正文和相关专利，重点看省略计算、等价性。
检索范围有限。未命中可能源于同义表达、索引缺失或查询失败，不能证明首创或可获专利。
