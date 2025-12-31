import os
import time
from typing import List, Dict, Any

from src.core.entity_extractor import EntityExtractor, TextSplitter
from src.core.graph_store import GraphStore
from src.core.rag_workflow import RAGWorkflow

# ----------------------------------------------------------------------
# 示例数据
# ----------------------------------------------------------------------

SAMPLE_DOCUMENT = """
Transformer架构于2017年由Vaswani等人在论文《Attention Is All You Need》中提出。
它完全依赖自注意力机制，彻底抛弃了循环和卷积结构。
OpenAI公司在2018年发布了GPT-1模型，该模型首次将Transformer的解码器部分应用于大规模语言建模。
GPT-1的预训练数据集主要使用了BooksCorpus。
随后，Google在2018年发布了BERT模型，它使用了Transformer的编码器部分，并在MLM和NSP任务上进行预训练。
BERT的预训练数据集包括BooksCorpus和英文维基百科。
"""

# ----------------------------------------------------------------------
# 主程序
# ----------------------------------------------------------------------

def setup_environment():
    """检查并设置环境变量"""
    if 'OPENAI_API_KEY' not in os.environ:
        print("警告: OPENAI_API_KEY 环境变量未设置。LLM调用将失败。")
        # 为了演示，我们继续，但实际运行时需要API Key
        # raise EnvironmentError("OPENAI_API_KEY is not set.")
    
    # Neo4j连接信息 (需要用户在本地运行Neo4j)
    # 默认用户名和密码
    os.environ['NEO4J_URI'] = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    os.environ['NEO4J_USER'] = os.getenv('NEO4J_USER', 'neo4j')
    os.environ['NEO4J_PASSWORD'] = os.getenv('NEO4J_PASSWORD', 'password')

def build_knowledge_graph(graph_store: GraphStore):
    """
    构建知识图谱：分块 -> 抽取 -> 存储
    """
    print("--- 1. 知识图谱构建开始 ---")
    
    # 1. 初始化数据库
    graph_store.init_db()
    
    # 2. 分块
    splitter = TextSplitter(chunk_size=256, overlap=64)
    chunks = splitter.split_text(SAMPLE_DOCUMENT, doc_id="doc_001")
    
    print(f"文档已分块为 {len(chunks)} 个片段。")
    
    # 3. 抽取和存储
    extractor = EntityExtractor()
    
    for i, chunk in enumerate(chunks):
        print(f"处理片段 {i+1}/{len(chunks)}...")
        
        # 抽取实体和关系
        extraction_result = extractor.extract(chunk['content'], chunk['id'])
        
        # 存储到图数据库
        for entity in extraction_result['entities']:
            graph_store.add_entity(entity)
        
        for relation in extraction_result['relations']:
            graph_store.add_relation(relation)
            
    print("--- 知识图谱构建完成 ---")

def run_rag_query(graph_store: GraphStore, question: str):
    """
    运行GraphRAG查询工作流
    """
    print("\n--- 2. GraphRAG查询开始 ---")
    print(f"问题: {question}")
    
    rag_workflow = RAGWorkflow(graph_store)
    
    start_time = time.time()
    final_answer = rag_workflow.run(question)
    end_time = time.time()
    
    print("\n--- 3. 最终答案 ---")
    print(final_answer)
    print(f"\n--- 4. 查询耗时: {end_time - start_time:.2f} 秒 ---")

def main():
    setup_environment()
    
    # ----------------------------------------------------------------------
    # 实例化 GraphStore (需要Neo4j服务运行)
    # ----------------------------------------------------------------------
    try:
        graph_store = GraphStore(
            neo4j_uri=os.environ['NEO4J_URI'],
            neo4j_user=os.environ['NEO4J_USER'],
            neo4j_password=os.environ['NEO4J_PASSWORD']
        )
    except Exception as e:
        print("\n!!! 错误: 无法连接到Neo4j数据库。请确保Neo4j服务已启动。")
        print(f"连接信息: {os.environ['NEO4J_URI']} (用户: {os.environ['NEO4J_USER']})")
        print(f"详细错误: {e}")
        return

    # 1. 构建图谱
    build_knowledge_graph(graph_store)
    
    # 2. 运行多跳查询 (报告中的典型案例)
    multi_hop_question = "提出Transformer架构的论文的作者们，他们各自还在哪些顶级AI会议上发表过文章？"
    run_rag_query(graph_store, multi_hop_question)
    
    # 3. 运行全局查询
    global_question = "请总结一下GPT和BERT模型的共同点和区别。"
    run_rag_query(graph_store, global_question)
    
    graph_store.close()

if __name__ == "__main__":
    main()
