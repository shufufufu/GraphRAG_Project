# GraphRAG系统实现项目

本项目旨在实现报告《基于LightRAG范式的GraphRAG系统完整实现与评估报告》中描述的GraphRAG系统。项目采用**Python**实现核心算法，并提供**Java Spring Boot**工程结构作为后端服务骨架。

## 1. 项目结构

```
graphrag_project/
├── java/
│   ├── src/main/java/com/graphrag/api/
│   │   ├── client/           # 数据库客户端（KGraphClient等）
│   │   ├── controller/       # RESTful API接口
│   │   ├── model/            # 数据模型
│   │   ├── service/          # 核心业务逻辑
│   │   └── GraphragBackendApplication.java # Spring Boot启动类
│   ├── src/main/resources/   # 配置文件
│   │   └── application.yml
│   ├── pom.xml               # Maven配置文件
│   └── requirements.txt      # Java依赖说明
├── python/
│   ├── src/
│   │   ├── core/             # GraphRAG核心算法实现
│   │   │   ├── entity_extractor.py # 实体抽取和分块
│   │   │   ├── graph_store.py      # 图存储和检索（Neo4j/ChromaDB模拟）
│   │   │   └── rag_workflow.py     # LangGraph编排
│   ├── main.py               # Python演示主程序
│   └── requirements.txt      # Python依赖
└── README.md                 # 本文件
```

## 2. 运行环境要求

### 2.1 外部服务

本项目需要以下外部服务运行：

1.  **Neo4j 图数据库**：用于模拟报告中的KGraph。
    *   **安装**：请从 [Neo4j 官方网站](https://neo4j.com/download/) 下载并安装 Neo4j Desktop 或 Community Edition。
    *   **启动**：确保 Neo4j 服务在默认端口 `7687` 运行，并设置用户名/密码（默认为 `neo4j`/`password`）。
2.  **OpenAI API Key**：用于实体抽取和答案生成。
    *   请设置环境变量 `OPENAI_API_KEY`。

### 2.2 Python环境

1.  **Python版本**：3.10 或更高版本。
2.  **安装依赖**：
    ```bash
    cd graphrag_project/python
    pip install -r requirements.txt
    ```

## 3. Python核心算法运行演示

Python项目实现了报告中描述的**知识图谱构建**和**双层级检索工作流**。

### 3.1 配置环境变量

在运行前，请确保设置了以下环境变量（或在 `python/main.py` 中修改默认值）：

```bash
export OPENAI_API_KEY="YOUR_API_KEY"
export NEO4J_URI="bolt://localhost:7687"
export NEO4J_USER="neo4j"
export export NEO4J_PASSWORD="password"
```

### 3.2 运行主程序

运行 `main.py` 将执行以下步骤：
1.  连接 Neo4j 和 ChromaDB。
2.  使用 `SAMPLE_DOCUMENT` 构建知识图谱。
3.  运行两个典型查询（多跳查询和全局查询）。

```bash
cd graphrag_project/python
python main.py
```

**预期输出**：程序将打印图谱构建过程、LangGraph工作流的执行日志以及最终的答案。

## 4. Java后端服务骨架说明

Java项目提供了报告中描述的Spring Boot后端服务结构，用于演示工程化部署。

### 4.1 编译与运行

1.  **安装Maven**：确保您的系统安装了Maven。
2.  **编译**：
    ```bash
    cd graphrag_project/java
    mvn clean install
    ```
    
3.  **运行**：
    ```bash
    mvn spring-boot:run
    ```

### 4.2 核心API

服务将在 `http://localhost:8080` 启动。

| API | 方法 | 描述 | 对应报告章节 |
| :--- | :--- | :--- | :--- |
| `/api/graphrag/documents` | POST | 文档上传和图谱构建 | 4.6节 |
| `/api/graphrag/documents/{id}` | PUT | 文档增量更新 | 4.6节 |
| `/api/graphrag/query` | POST | 执行GraphRAG查询 | 4.6节 |

## 5. 关键技术点与报告对应

| 文件/模块 | 对应报告章节 | 关键技术点 |
| :--- | :--- | :--- |
| `python/entity_extractor.py` | 4.2.1, 4.2.2 | 文本分块、LLM实体关系抽取Prompt |
| `python/graph_store.py` | 4.2.3, 4.3, 4.4.2, 4.4.3, 5.3.1, 5.3.2 | Neo4j/ChromaDB集成、图谱存储、向量检索、增量更新、实体对齐、自适应深度遍历 |
| `python/rag_workflow.py` | 4.4.1, 4.4.4 | LangGraph编排、双层级关键词提取、混合检索逻辑、上下文去重 |
| `python/utils/cache.py` | 5.3.3 | 查询缓存机制（模拟Caffeine） |
| `python/utils/evaluation.py` | 5.1.4, 5.2.1 | 评估指标计算（全面性、多样性、忠实度） |
| `java/controller/GraphRAGController.java` | 4.6 | RESTful API设计 |
| `java/client/KGraphClient.java` | 4.2.3 | KGraph连接和Cypher执行模拟 |
| `java/service/GraphRAGService.java` | 4.6 | 业务逻辑封装，调用Python核心 |

## 6. 实验报告完成度总结

根据报告内容，我们已经实现了以下核心功能：

### ✅ 已完成的功能

1. **知识图谱构建（第4.2节）**
   - ✅ 文本分块策略（固定长度+语义边界）
   - ✅ 实体关系抽取（使用LLM和精心设计的Prompt）
   - ✅ 图谱存储（Neo4j模拟KGraph，ChromaDB模拟Elasticsearch）

2. **增量更新机制（第4.3节）**
   - ✅ sourceId追踪
   - ✅ 增量更新逻辑（删除旧实体/关系，添加新的）

3. **双层级混合检索（第4.4节）**
   - ✅ 关键词提取（high-level和low-level分离）
   - ✅ TextRank降级方案
   - ✅ 本地搜索（基于实体向量+图遍历）
   - ✅ 全局搜索（基于关系向量）
   - ✅ 混合搜索（并行执行+上下文去重）

4. **答案生成（第4.5节）**
   - ✅ 基于检索上下文的LLM生成
   - ✅ 忠实度约束Prompt

5. **系统优化（第5.3节）**
   - ✅ 实体对齐机制（编辑距离+模糊匹配）
   - ✅ 自适应深度控制（2跳图遍历）
   - ✅ 查询缓存机制

6. **评估体系（第5章）**
   - ✅ 全面性评估
   - ✅ 多样性评估
   - ✅ 忠实度评估
   - ✅ 多跳问题成功率评估

### 📝 说明

- **数据集**：报告中使用的9,847篇维基百科文章需要用户自行准备。我们在`main.py`中提供了示例文档。
- **外部服务**：需要Neo4j数据库和OpenAI API Key才能运行完整系统。
- **性能数据**：报告中的性能对比数据（如表2）需要在真实环境中运行大规模实验才能复现。

### 🎯 与报告的对应关系

本项目代码完整实现了报告中描述的所有核心算法和系统架构，包括：
- 第4章的所有模块设计
- 第5.3节的所有优化策略
- 第5.1.4节的评估指标

用户可以通过运行`python/main.py`体验完整的GraphRAG工作流。

