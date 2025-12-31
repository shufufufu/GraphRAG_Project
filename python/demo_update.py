"""
文档更新演示脚本
"""

import os
from src.core.entity_extractor import EntityExtractor, TextSplitter
from src.core.graph_store import GraphStore

# 测试文档更新场景
ORIGINAL_DOCUMENT = """
Transformer架构于2017年由Vaswani等人在论文《Attention Is All You Need》中提出。
它完全依赖自注意力机制，彻底抛弃了循环和卷积结构。
"""

UPDATED_DOCUMENT = """
Transformer架构于2017年由Vaswani等人在论文《Attention Is All You Need》中提出。
它完全依赖自注意力机制，彻底抛弃了循环和卷积结构。
Transformer已经成为现代NLP的基础架构，被广泛应用于GPT、BERT等模型中。
2023年，Vision Transformer (ViT)将Transformer成功应用于计算机视觉领域。
"""


def demo_incremental_update():
    """
    演示增量更新功能
    """
    print("=== 增量更新演示 ===\n")
    
    # 1. 初始化
    graph_store = GraphStore(
        neo4j_uri=os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
        neo4j_user=os.getenv('NEO4J_USER', 'neo4j'),
        neo4j_password=os.getenv('NEO4J_PASSWORD', 'password')
    )
    
    graph_store.init_db()
    
    splitter = TextSplitter(chunk_size=256, overlap=64)
    extractor = EntityExtractor()
    
    doc_id = "doc_transformer"
    
    # 2. 构建初始图谱
    print("--- 步骤1: 构建初始图谱 ---")
    chunks = splitter.split_text(ORIGINAL_DOCUMENT, doc_id)
    
    all_entities = []
    all_relations = []
    
    for chunk in chunks:
        result = extractor.extract(chunk['content'], chunk['id'])
        all_entities.extend(result['entities'])
        all_relations.extend(result['relations'])
    
    for entity in all_entities:
        graph_store.add_entity(entity)
    for relation in all_relations:
        graph_store.add_relation(relation)
    
    print(f"初始图谱构建完成: {len(all_entities)} 个实体, {len(all_relations)} 个关系\n")
    
    # 3. 增量更新
    print("--- 步骤2: 增量更新文档 ---")
    new_chunks = splitter.split_text(UPDATED_DOCUMENT, doc_id)
    
    new_entities = []
    new_relations = []
    
    for chunk in new_chunks:
        result = extractor.extract(chunk['content'], chunk['id'])
        new_entities.extend(result['entities'])
        new_relations.extend(result['relations'])
    
    # 调用增量更新方法
    graph_store.update_document(doc_id, new_chunks, new_entities, new_relations)
    
    print(f"增量更新完成: {len(new_entities)} 个新实体, {len(new_relations)} 个新关系\n")
    
    # 4. 验证更新结果
    print("--- 步骤3: 验证更新结果 ---")
    query_result = graph_store.local_search("Vision Transformer", top_k=5)
    
    if query_result:
        print("成功检索到更新后的实体:")
        for result in query_result:
            print(f"  - {result['source']}: {result['source_desc']}")
    else:
        print("未检索到相关实体（可能是LLM未成功抽取）")
    
    graph_store.close()
    print("\n=== 演示完成 ===")


if __name__ == "__main__":
    demo_incremental_update()
