# 反例优先阅读清单

共 26 轮，合并后 210 个题名。六组均出现的记录有 0 条。

只检查题名及已保存的命中词。1 表示文本出现线索（含 attention output 等宽泛候选词），0 表示未匹配。不能用 0 判断正文没有该方法。

[完整矩阵](matrix.csv) · [低光检索](evidence/review.md) · [加速检索](efficiency/review.md) · [定向检索](targeted/review.md)

|文献|反演|注入|复用|跳算|精确|低光|
|---|---|---|---|---|---|---|
|[AdaDiffSR: Adaptive Region-aware Dynamic Acceleration Diffusion Model for Real-World Image Super-Resolution](https://arxiv.org/abs/2410.17752v1)|0|1|0|1|0|0|
|[CatVersion: Concatenating Embeddings for Diffusion-Based Text-to-Image Personalization](https://arxiv.org/abs/2311.14631v2)|1|0|1|0|0|0|
|[MotifFlow: Training-Free, Self-Contained Style Transfer from Color to Motif in Rectified Flow Transformers](https://arxiv.org/abs/2611.33371v2)|0|1|1|0|0|0|
|[DisCa: Accelerating Video Diffusion Transformers with Distillation-Compatible Learnable Feature Caching](https://arxiv.org/abs/2602.05449v3)|0|0|1|1|1|0|
|[From Reusing to Forecasting: Accelerating Diffusion Models with TaylorSeers](https://arxiv.org/abs/2503.06923v2)|0|0|1|1|1|0|
|[LinCa: Accelerating Diffusion Models via Learnable Decomposed Feature Caching](https://arxiv.org/abs/2608.17973v1)|0|0|1|1|1|0|
|[Accelerating Diffusion Models via Equal-Risk Caching](https://doi.org/10.1007/978-3-032-37044-0_11)|0|0|1|1|0|0|
|[Accelerating Frequency Domain Diffusion Models with Error-Feedback Event-Driven Caching](https://arxiv.org/abs/2604.22901v2)|0|0|1|1|0|0|
|[Back-projection Residual Low-light Image Enhancement Network with Color Correction Matrix](https://doi.org/10.1109/icpeca56706.2023.10075845)|0|0|1|0|0|1|
|[CAPformer: Compression-Aware Pre-trained Transformer for Low-Light Image Enhancement](https://arxiv.org/abs/2407.07056v2)|0|0|0|0|1|1|
|[Cache Me if You Can: Accelerating Diffusion Models through Block Caching](https://doi.org/10.1109/cvpr52733.2024.00594)|0|0|1|1|0|0|
|[CacheParallel: Comprehensively Exploring Multi-level Acceleration for Diffusion Models](https://doi.org/10.1145/3770743.3804252)|0|0|1|1|0|0|

## 下一轮应优先排除的情形

- 注入结合缓存共同命中 1 条。检查它缓存相邻时间步，还是同层反演输出。先看 [MotifFlow: Training-Free, Self-Contained Style Transfer from Color to Motif in Rectified Flow Transformers](https://arxiv.org/abs/2611.33371v2)。
- 无损跳算共同命中 4 条。确认等价指逐像素一致，还是感知分数接近。先看 [DisCa: Accelerating Video Diffusion Transformers with Distillation-Compatible Learnable Feature Caching](https://arxiv.org/abs/2602.05449v3)。
- 低光反演共同命中 2 条。检查跳过的路径是否包含输出投影和缓存释放。先看 [Fast Training-Free Low-Light Video Enhancement with a Frozen Image Diffusion Prior](https://arxiv.org/abs/2611.22551v1)。

## 从线索到可证伪实验

固定相同权重、时间步和输入，比较原版、只跳过注意力、再跳过输出投影。任何通道出现像素差异，都需撤回该配置的逐像素等价结论。实测提速若小于波动，只报告操作数变化。
