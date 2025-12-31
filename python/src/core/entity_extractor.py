import json
from typing import List, Dict, Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

# 实体类型定义，与报告一致
ENTITY_TYPES = [
    "Person", "Organization", "Technology", "Algorithm", "Model", 
    "Dataset", "Conference", "Paper", "Concept", "Tool", "Other"
]

class EntityExtractor:
    """
    负责从文本块中抽取实体和关系。
    """
    def __init__(self, llm_model: str = "gpt-4-turbo", temperature: float = 0.1):
        self.llm = ChatOpenAI(model=llm_model, temperature=temperature)
        self.extraction_prompt = self._build_extraction_prompt()

    def _build_extraction_prompt(self) -> ChatPromptTemplate:
        """
        构建实体和关系抽取的Prompt模板，与报告中的Prompt一致。
        """
        prompt_template = """
---Role---
You are a Knowledge Graph Specialist responsible for extracting entities and relationships from the input text.

---Instructions---
1.  **Entity Extraction & Output:**
    *   **Identification:** Identify clearly defined and meaningful entities in the input text.
    *   **Entity Details:** For each identified entity, extract the following information:
        *   `entity_name`: The name of the entity. Ensure **consistent naming** across the entire extraction process.
        *   `entity_type`: Categorize the entity using one of the following types: {entity_types}. If none of the provided entity types apply, classify it as `Other`.
        *   `entity_description`: Provide a concise yet comprehensive description of the entity's attributes and activities, based *solely* on the information present in the input text.
    *   **Output Format - Entities:** Output a total of 4 fields for each entity, delimited by '|||', on a single line. The first field *must* be the literal string 'entity'.
    
    Format: entity|||<entity_name>|||<entity_type>|||<entity_description>

2.  **Relationship Extraction & Output:**
    *   **Identification:** Identify direct and meaningful relationships between the entities you just extracted.
    *   **Relationship Details:** For each relationship, extract:
        *   `source_entity_name`: The name of the source entity (must be one of the entities you extracted).
        *   `target_entity_name`: The name of the target entity (must be one of the entities you extracted).
        *   `relationship_description`: A concise description of the relationship, including the nature of the connection.
    *   **Output Format - Relationships:** Output a total of 4 fields for each relationship, delimited by '|||', on a single line. The first field *must* be the literal string 'relationship'.
    
    Format: relationship|||<source_entity_name>|||<target_entity_name>|||<relationship_description>

3.  **Constraints:**
    *   Only extract entities and relationships that are explicitly mentioned in the input text.
    *   Do not infer or add information that is not present in the text.
    *   Ensure entity names are consistent.

---Entity Types---
{entity_types}

---Input Text---
{input_text}

---Output---
"""
        return ChatPromptTemplate.from_template(prompt_template)

    def extract(self, text: str, chunk_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        执行实体和关系抽取。
        """
        formatted_prompt = self.extraction_prompt.format(
            entity_types=", ".join(ENTITY_TYPES),
            input_text=text
        )
        
        # 调用LLM
        response = self.llm.invoke(formatted_prompt).content
        
        entities = []
        relations = []
        
        for line in response.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            parts = line.split('|||')
            if len(parts) != 4:
                continue
            
            type_ = parts[0].strip()
            
            if type_ == 'entity':
                entities.append({
                    "name": parts[1].strip(),
                    "type": parts[2].strip(),
                    "description": parts[3].strip(),
                    "source_id": chunk_id
                })
            elif type_ == 'relationship':
                relations.append({
                    "source": parts[1].strip(),
                    "target": parts[2].strip(),
                    "description": parts[3].strip(),
                    "source_id": chunk_id
                })
                
        return {"entities": entities, "relations": relations}

# ----------------------------------------------------------------------
# 辅助工具：文本分块器 (与报告中的Java逻辑一致)
# ----------------------------------------------------------------------

class TextSplitter:
    """
    文本分块器
    """
    def __init__(self, chunk_size: int = 512, overlap: int = 128):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split_text(self, text: str, doc_id: str) -> List[Dict[str, str]]:
        """
        将文本分块，使用字符长度估算token长度。
        """
        chunks = []
        start = 0
        chunk_counter = 0
        
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk_content = text[start:end]
            
            chunks.append({
                "id": f"{doc_id}_chunk_{chunk_counter}",
                "content": chunk_content
            })
            
            start += self.chunk_size - self.overlap
            chunk_counter += 1
            
        return chunks
