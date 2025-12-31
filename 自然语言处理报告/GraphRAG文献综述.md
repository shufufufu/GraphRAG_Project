# GraphRAG技术文献综述

**作者**：赖景康  
**课程**：自然语言处理  
**日期**：2025年1月

---

## 一、问题定义

检索增强生成（RAG）技术通过从外部知识库检索相关文档来增强大语言模型的回答能力[1]。然而，传统的向量RAG存在显著局限：

1. **单跳检索局限**：只进行一次top-k检索，无法综合多处分散的信息
2. **关系感知缺失**：无法理解实体间的关联、因果、时序等结构化关系
3. **全局理解不足**：难以回答需要全局总结的问题（如"该领域的主要趋势是什么？"）

GraphRAG通过将文本中的实体关系显式化为知识图谱，使系统能够进行多跳推理和全局总结，从根本上解决了传统RAG的"关系盲"问题。

---

## 二、解决方法及分类

### 2.1 微软GraphRAG：开创性但成本高昂

微软研究院2024年提出的GraphRAG[2]首次系统性地解决了查询聚焦摘要（QFS）任务：

**核心思想**：
- 使用LLM从文档中抽取实体和关系，构建全局知识图谱
- 使用Leiden算法[5]进行社区检测，为每个社区生成摘要
- 提供全局搜索（检索社区摘要）和局部搜索（图遍历）两种模式

**优势**：在全面性和多样性指标上显著优于向量RAG  
**局限**：索引成本是向量RAG的数千倍；静态索引，难以增量更新；查询延迟高

### 2.2 LightRAG：轻量级增量方案

北京邮电大学与香港大学2024年提出的LightRAG[6]优化了效率和动态适应性：

**核心创新**：
- **双层级检索**：高层级（关系）用于全局问题，低层级（实体）用于具体问题
- **增量更新**：通过记录实体/关系的来源文档ID，实现细粒度更新
- **轻量化抽取**：降低LLM调用次数，索引成本降至微软方案的1/10

**实验结果**：
- 全面性得分4.52（相比向量RAG的2.67提升69%）
- 多样性得分4.63（提升82%）
- 检索效率提升99%，更新成本降低90%

### 2.3 DB-GPT：工程优化实践

蚂蚁集团的DB-GPT[8]在微软GraphRAG基础上进行工程优化，Token消耗降低50%，但仍未解决静态索引和高成本问题。

### 2.4 方法对比

| 方法 | 索引成本 | 增量更新 | 查询延迟 | 适用场景 |
|------|---------|---------|---------|---------|
| 微软GraphRAG | 极高 | ❌ | 秒级 | 离线分析 |
| DB-GPT | 高 | ❌ | 数百ms | 中小规模 |
| LightRAG | 中等 | ✅ | 数十ms | 大规模动态知识库 |

---

## 三、仍然存在的挑战

### 3.1 成本与效率平衡

即使是LightRAG，索引成本仍是向量RAG的数十倍。未来需要探索：使用更小的开源模型进行实体抽取；设计混合策略（重要文档用LLM，一般文档用规则）；开发专用的实体关系抽取模型。

### 3.2 实体对齐与消歧

同一实体的不同表述（如"OpenAI"、"OpenAI公司"）会导致图谱中出现重复节点。现有方法基于字符串匹配，无法识别语义相同但表述不同的实体（如"深度学习"和"神经网络"）。需要引入实体链接技术和语义嵌入方法。

### 3.3 多模态与时序知识融合

当前GraphRAG主要处理文本，缺乏对图像、表格、时间维度的建模。未来应该：将多模态数据作为特殊节点加入图谱；为实体和关系添加时间戳；实现知识的版本管理。

### 3.4 可解释性不足

GraphRAG的决策过程（为什么选择这些实体、为什么遍历到这个深度）对用户是黑盒的。需要可视化检索路径、提供置信度评分、支持用户干预。

---

## 四、个人观点与展望

通过对GraphRAG技术的研究和实践，我认为这一技术代表了RAG从"相似度匹配"向"关系推理"的重要范式转变，具有以下发展趋势：

### 4.1 从静态到动态

现实世界的知识是动态演化的。未来的GraphRAG应该能够自动检测知识的变化和冲突，维护知识的版本历史，支持时间旅行查询。

### 4.2 从被动到主动

当前系统是被动的（用户提问→系统回答）。未来应该探索主动模式：系统主动发现知识图谱中的缺失和矛盾；生成假设并通过图遍历验证；提出反问引导用户澄清查询。

### 4.3 从单模态到多模态

未来的GraphRAG应该能够理解图像中的视觉关系、解析表格和公式、融合音频视频等时序数据，实现真正的多模态知识推理。

### 4.4 工程落地的关键

尽管GraphRAG在学术界取得了令人瞩目的成果，但工业界的大规模应用仍面临成本挑战。未来研究应该更多关注：如何在保证效果的前提下降低LLM调用次数；如何设计混合架构（简单问题用向量RAG，复杂问题用GraphRAG）；如何量化GraphRAG的投资回报率。

---

## 五、结论

GraphRAG通过将知识图谱与检索增强生成相结合，成功解决了传统向量RAG在多跳推理和全局总结任务上的局限。从微软GraphRAG的开创性工作，到LightRAG的轻量级设计，这一技术路线正在快速演进。然而，成本效率平衡、实体对齐、多模态融合等挑战仍然存在。

我相信，随着图数据库、大语言模型和知识图谱技术的不断发展，GraphRAG将在更多领域展现其价值，成为构建下一代智能问答系统的核心技术。未来的研究应该在保持技术创新的同时，更多关注工程落地和实际应用。

---

## 参考文献

[1] Lewis, P., Perez, E., Piktus, A., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. arXiv:2005.11401.

[2] Edge, D., Trinh, H., Cheng, N., et al. (2024). From Local to Global: A Graph RAG Approach to Query-Focused Summarization. arXiv:2404.16130.

[3] LangChain. (2024). Graph RAG. https://python.langchain.com/docs/use_cases/graph/

[4] Neo4j. (2023). Graph Database vs. Relational Database. https://neo4j.com/blog/graph-database/

[5] Traag, V. A., Waltman, L., & van Eck, N. J. (2019). From Louvain to Leiden: guaranteeing well-connected communities. Scientific reports, 9(1), 5233.

[6] Guo, Z., Jin, L., Zhao, Z., et al. (2024). LightRAG: Simple and Fast Retrieval-Augmented Generation. arXiv:2410.05779.

[7] 项目内部调研资料. (2024). RAG与GraphRAG技术分析报告.

[8] DB-GPT Community. (2024). GraphRAG Implementation and Optimization. https://www.yuque.com/eosphoros/dbgpt-docs/uskmaanno5ezcixv

[9] Vaswani, A., Shazeer, N., Parmar, N., et al. (2017). Attention is All You Need. NeurIPS.

[10] Devlin, J., Chang, M. W., Lee, K., & Toutanova, K. (2018). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. arXiv:1810.04805.
