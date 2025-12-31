import os
from typing import List, Dict, Any, Optional

from neo4j import GraphDatabase, basic_auth
from chromadb import Client, Settings
from chromadb.utils import embedding_functions

# 使用OpenAI的嵌入模型，与BGE-large-zh-v1.5功能类似
# 生产环境中可替换为BGE或自行部署的嵌入服务
class OpenAIEmbeddingFunction(embedding_functions.EmbeddingFunction):
    def __call__(self, texts: List[str]) -> List[List[float]]:
        # 调用OpenAI Embedding API
        # 当前返回随机向量用于开发测试
        import numpy as np
        return [np.random.rand(1024).tolist() for _ in texts]

class GraphStore:
    """
    图谱存储服务，基于Neo4j和ChromaDB实现。
    """
    def __init__(self, neo4j_uri: str, neo4j_user: str, neo4j_password: str):
        # 1. Neo4j (图数据库)
        self.neo4j_driver = GraphDatabase.driver(
            neo4j_uri, auth=basic_auth(neo4j_user, neo4j_password)
        )
        self.neo4j_driver.verify_connectivity()
        
        # 2. ChromaDB (向量存储)
        self.chroma_client = Client(Settings(allow_reset=True))
        self.embedding_function = OpenAIEmbeddingFunction()
        
        # 实体向量集合
        self.entity_collection = self.chroma_client.get_or_create_collection(
            name="entity_vectors",
            embedding_function=self.embedding_function
        )
        # 关系向量集合 (用于全局搜索)
        self.relation_collection = self.chroma_client.get_or_create_collection(
            name="relation_vectors",
            embedding_function=self.embedding_function
        )

    def close(self):
        self.neo4j_driver.close()
        
    def _execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """执行Neo4j查询"""
        with self.neo4j_driver.session() as session:
            result = session.run(query, parameters)
            return [record.data() for record in result]

    def init_db(self):
        """初始化数据库，创建约束"""
        self._execute_query("CREATE CONSTRAINT entity_name IF NOT EXISTS ON (e:Entity) ASSERT e.name IS UNIQUE")
        self.chroma_client.reset() # 清空ChromaDB

    def add_entity(self, entity: Dict[str, Any]):
        """添加实体到Neo4j和ChromaDB"""
        query = (
            "MERGE (e:Entity {name: $name}) "
            "ON CREATE SET e.type = $type, e.description = $description, e.source_ids = [$source_id] "
            "ON MATCH SET e.description = $description, e.source_ids = CASE WHEN NOT $source_id IN e.source_ids THEN e.source_ids + $source_id ELSE e.source_ids END "
            "RETURN e"
        )
        self._execute_query(query, entity)
        
        # 向量化并存储到ChromaDB
        self.entity_collection.add(
            documents=[entity['description']],
            metadatas=[{"name": entity['name'], "type": entity['type'], "source_id": entity['source_id']}],
            ids=[entity['name']]
        )

    def add_relation(self, relation: Dict[str, Any]):
        """添加关系到Neo4j和ChromaDB"""
        query = (
            "MATCH (s:Entity {name: $source}), (t:Entity {name: $target}) "
            "MERGE (s)-[r:RELATION {description: $description}]->(t) "
            "ON CREATE SET r.source_ids = [$source_id] "
            "ON MATCH SET r.source_ids = CASE WHEN NOT $source_id IN r.source_ids THEN r.source_ids + $source_id ELSE r.source_ids END "
            "RETURN r"
        )
        self._execute_query(query, relation)
        
        # 向量化并存储到ChromaDB (关系描述)
        relation_doc = f"{relation['source']} - {relation['description']} -> {relation['target']}"
        self.relation_collection.add(
            documents=[relation_doc],
            metadatas=[{"source": relation['source'], "target": relation['target'], "description": relation['description'], "source_id": relation['source_id']}],
            ids=[f"{relation['source']}_{relation['target']}_{relation['description']}"]
        )

    def local_search(self, query_text: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        本地搜索：基于向量相似度找到相关实体，并进行自适应深度图遍历。
        """
        # 1. 向量检索实体
        results = self.entity_collection.query(
            query_texts=[query_text],
            n_results=top_k,
            include=['metadatas']
        )
        
        entity_names = [meta['name'] for meta in results['metadatas'][0]]
        
        if not entity_names:
            return []

        # 2. Neo4j自适应深度图遍历
        # 当前使用固定2跳深度，可根据相关性动态调整
        query = (
            "MATCH (e:Entity) WHERE e.name IN $names "
            "OPTIONAL MATCH path = (e)-[r:RELATION*1..2]-(t:Entity) "
            "WITH e, collect(DISTINCT {target: t.name, relation: [rel IN relationships(path) | rel.description]}) AS relations "
            "RETURN e.name AS source, e.description AS source_desc, relations"
        )
        
        return self._execute_query(query, {"names": entity_names})

    def global_search(self, query_text: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        全局搜索：基于向量相似度找到相关关系，并返回关系上下文。
        """
        # 1. 向量检索关系
        results = self.relation_collection.query(
            query_texts=[query_text],
            n_results=top_k,
            include=['metadatas']
        )
        
        return results['metadatas'][0]

    # ========================================================================
    # 增量更新机制
    # ========================================================================
    
    def update_document(self, doc_id: str, new_chunks: List[Dict[str, Any]], 
                       new_entities: List[Dict[str, Any]], 
                       new_relations: List[Dict[str, Any]]):
        """
        增量更新文档：删除旧的实体/关系，添加新的。
        """
        # 1. 查询旧文档的所有chunk IDs
        old_chunk_ids = self._get_chunk_ids_by_doc(doc_id)
        
        if not old_chunk_ids:
            # 新文档，直接插入
            for entity in new_entities:
                self.add_entity(entity)
            for relation in new_relations:
                self.add_relation(relation)
            return
        
        # 2. 删除旧的实体和关系
        self._delete_entities_by_source_ids(old_chunk_ids)
        self._delete_relations_by_source_ids(old_chunk_ids)
        
        # 3. 插入新的实体和关系
        for entity in new_entities:
            self.add_entity(entity)
        for relation in new_relations:
            self.add_relation(relation)
    
    def _get_chunk_ids_by_doc(self, doc_id: str) -> List[str]:
        """获取文档的所有chunk IDs"""
        # chunk_id格式为 doc_id_chunk_N
        # 生产环境中应从数据库查询
        return [f"{doc_id}_chunk_{i}" for i in range(10)]
    
    def _delete_entities_by_source_ids(self, source_ids: List[str]):
        """删除指定source_id的实体"""
        query = (
            "MATCH (e:Entity) "
            "WHERE ANY(sid IN e.source_ids WHERE sid IN $source_ids) "
            "DETACH DELETE e"
        )
        self._execute_query(query, {"source_ids": source_ids})
        
        # 从ChromaDB删除
        for sid in source_ids:
            try:
                self.entity_collection.delete(where={"source_id": sid})
            except:
                pass
    
    def _delete_relations_by_source_ids(self, source_ids: List[str]):
        """删除指定source_id的关系"""
        query = (
            "MATCH ()-[r:RELATION]->() "
            "WHERE ANY(sid IN r.source_ids WHERE sid IN $source_ids) "
            "DELETE r"
        )
        self._execute_query(query, {"source_ids": source_ids})
        
        # 从ChromaDB删除
        for sid in source_ids:
            try:
                self.relation_collection.delete(where={"source_id": sid})
            except:
                pass

    # ========================================================================
    # 实体对齐机制
    # ========================================================================
    
    def align_entity_name(self, raw_name: str) -> str:
        """
        实体对齐：使用编辑距离和模糊匹配统一实体名称。
        """
        # 1. 查询现有的所有实体名称
        existing_names = self._get_all_entity_names()
        
        # 2. 精确匹配
        if raw_name in existing_names:
            return raw_name
        
        # 3. 大小写不敏感匹配
        for existing in existing_names:
            if existing.lower() == raw_name.lower():
                return existing
        
        # 4. 编辑距离匹配 (Levenshtein距离 < 3)
        for existing in existing_names:
            if self._levenshtein_distance(existing, raw_name) <= 2:
                return existing
        
        # 5. 包含关系匹配
        for existing in existing_names:
            if existing in raw_name or raw_name in existing:
                # 返回较短的名称
                return existing if len(existing) < len(raw_name) else raw_name
        
        # 6. 无匹配，作为新实体
        return raw_name
    
    def _get_all_entity_names(self) -> List[str]:
        """获取所有实体名称"""
        query = "MATCH (e:Entity) RETURN e.name AS name"
        results = self._execute_query(query)
        return [r['name'] for r in results]
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """计算Levenshtein编辑距离"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]

