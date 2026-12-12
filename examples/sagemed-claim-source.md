# Sage-Med-Preview 发布要点（供 claim_extract 提取测试）

来源：上海人工智能实验室 Sage-Med 团队，技术报告 arXiv 2611.34575
（"Sage-Med: Scaling Medical Multimodal Intelligence"），HuggingFace 模型卡
Sage-Med/Sage-Med-Preview（权重亦发布于 internlm/Sage-Med-Preview），GitHub
Sage-Med/Sage-Med-Preview。发布 2026-11-26。

## 标题主张

Sage-Med-Preview 在 31 项公开医学多模态基准上平均 58.26 分，居开源模型第一，
超过总参数量约 7 倍激活参数的 Hulu-Med-235B-A22B（50.99）。与 GPT-6.2-Sol
对比：综合多模态理解 80.05 vs 76.81，MIMIC-CXR 报告生成 ROUGE-L 33.37 vs 30.31，
MedFrameQA 65.52 vs 62.78。在 14 家医院的 9 项留出理解任务（11 个分数）上平均
57.72，高于 GPT-6.2-Sol 的 51.24。

## 评估与数据

模型基于 Intern-S2-Preview（35B 总参 / 3B 激活 MoE）。训练候选记录约 3.227 亿条，
经分阶段筛选保留约 1.64 亿条、2260 亿 token。评测覆盖 74 个基准、238 项临床任务、
77 个对比模型（61 个公开基准 + 13 个来自 14 家机构的私有基准）。

关于数据泄漏：论文说明私有评测部分（医院数据）按机构与病人做了留出隔离；但论文
同时指出**未对训练数据集与公开基准的测试集重叠进行检查**，泄漏隔离仅覆盖医院数据。
报告生成面板包含与训练数据重叠的 PET/CT 影像，公开表已将其剔除。

## 已知对比细节

公开 31 基准均值：Sage-Med-Preview 58.3 vs GPT-6.2-Sol 64.7。私有留出表领先主要由
两项任务驱动：腹腔镜帧定位（IoU>0.3 命中 78.85 vs 最佳对手 58.90）与耳镜疾病识别
（41.40 vs 23.00）；若从私有表均值中剔除手术任务，对 GPT-6.2-Sol 的领先缩小到
1.6 分。标题与摘要未并列该分解。

## 许可与部署

权重、技术报告与推理代码公开；HuggingFace 模型卡未列 license，仓库无 license
文件。部署：单张 NVIDIA H200、BF16、vLLM、32768 上下文，首次下载约 131 GiB。
模型卡声明面向医学 AI 研发，临床应用需专业审查与场景验证。
