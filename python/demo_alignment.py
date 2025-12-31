"""
实体对齐演示脚本
"""

from src.core.graph_store import GraphStore
import os


def demo_entity_alignment():
    """
    演示实体对齐功能
    """
    print("=== 实体对齐演示 ===\n")
    
    # 初始化
    graph_store = GraphStore(
        neo4j_uri=os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
        neo4j_user=os.getenv('NEO4J_USER', 'neo4j'),
        neo4j_password=os.getenv('NEO4J_PASSWORD', 'password')
    )
    
    graph_store.init_db()
    
    # 添加一些测试实体
    test_entities = [
        {"name": "OpenAI", "type": "Organization", "description": "AI research company", "source_id": "test_1"},
        {"name": "GPT-4", "type": "Model", "description": "Large language model", "source_id": "test_2"},
        {"name": "Transformer", "type": "Technology", "description": "Neural network architecture", "source_id": "test_3"}
    ]
    
    for entity in test_entities:
        graph_store.add_entity(entity)
    
    print("已添加测试实体:")
    for entity in test_entities:
        print(f"  - {entity['name']}")
    
    print("\n--- 测试实体对齐 ---\n")
    
    # 测试用例
    test_cases = [
        ("OpenAI", "精确匹配"),
        ("openai", "大小写不敏感匹配"),
        ("OpenAI, Inc.", "包含关系匹配"),
        ("GPT4", "编辑距离匹配"),
        ("Transformers", "编辑距离匹配"),
        ("BERT", "无匹配，新实体")
    ]
    
    for raw_name, expected_behavior in test_cases:
        aligned_name = graph_store.align_entity_name(raw_name)
        print(f"输入: '{raw_name}' -> 对齐后: '{aligned_name}' ({expected_behavior})")
    
    graph_store.close()
    print("\n=== 演示完成 ===")


if __name__ == "__main__":
    demo_entity_alignment()
