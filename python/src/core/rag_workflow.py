import operator
from typing import TypedDict, Annotated, List, Dict, Any
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from .graph_store import GraphStore

# ----------------------------------------------------------------------
# 1. 定义LangGraph状态
# ----------------------------------------------------------------------

class GraphState(TypedDict):
    """
    LangGraph的状态定义，用于在节点间传递数据。
    """
    question: str
    high_level_keywords: List[str]
    low_level_keywords: List[str]
    local_context: str
    global_context: str
    final_answer: str
    
# ----------------------------------------------------------------------
# 2. 定义LangGraph节点
# ----------------------------------------------------------------------

class RAGWorkflow:
    """
    实现报告中描述的LangGraph编排的混合检索工作流。
    """
    def __init__(self, graph_store: GraphStore, llm_model: str = "gpt-4-turbo"):
        self.graph_store = graph_store
        self.llm = ChatOpenAI(model=llm_model, temperature=0.1)
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(GraphState)

        # 节点定义
        workflow.add_node("keyword_extraction", self.keyword_extraction)
        workflow.add_node("local_search", self.local_search)
        workflow.add_node("global_search", self.global_search)
        workflow.add_node("answer_generation", self.answer_generation)
        
        # 流程定义
        workflow.set_entry_point("keyword_extraction")
        
        # 关键词提取后，并行执行本地和全局搜索
        workflow.add_edge("keyword_extraction", "local_search")
        workflow.add_edge("keyword_extraction", "global_search")
        
        # 搜索完成后，进入答案生成
        workflow.add_edge("local_search", "answer_generation")
        workflow.add_edge("global_search", "answer_generation")
        
        # 答案生成后结束
        workflow.add_edge("answer_generation", END)

        return workflow.compile()

    # ----------------------------------------------------------------------
    # 节点实现
    # ----------------------------------------------------------------------

    def keyword_extraction(self, state: GraphState) -> Dict[str, Any]:
        """
        节点1: 关键词提取 (分离high-level和low-level关键词)
        """
        question = state["question"]
        
        # 使用报告中的Prompt模板
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert keyword extractor for a GraphRAG system.

Given a user query, extract two distinct types of keywords:
1. **high_level_keywords**: Overarching concepts or themes (e.g., "machine learning trends", "AI ethics")
2. **low_level_keywords**: Specific entities or details (e.g., "GPT-4", "Stanford University")

Output MUST be a valid JSON object with this format:
{{
  "high_level_keywords": ["keyword1", "keyword2"],
  "low_level_keywords": ["entity1", "entity2"]
}}

Only extract keywords explicitly mentioned in the query."""),
            ("human", "{question}")
        ])
        
        chain = prompt | self.llm
        
        try:
            response = chain.invoke({"question": question}).content
            # 解析JSON
            keywords_dict = json.loads(response)
            high_level = keywords_dict.get("high_level_keywords", [])
            low_level = keywords_dict.get("low_level_keywords", [])
        except Exception as e:
            # 降级方案：使用简单的关键词提取
            print(f"LLM keyword extraction failed: {e}, using fallback...")
            keywords = self._extract_keywords_fallback(question)
            high_level = keywords
            low_level = keywords
        
        print(f"--- Keyword Extraction: High={high_level}, Low={low_level}")
        return {"high_level_keywords": high_level, "low_level_keywords": low_level}
    
    def _extract_keywords_fallback(self, text: str) -> List[str]:
        """
        备用关键词提取方案：基于词频的关键词提取
        """
        # 提取长度>2的词作为候选关键词
        words = text.split()
        keywords = [w.strip('?.,!') for w in words if len(w) > 2]
        return keywords[:5]  # 返回前5个

    def local_search(self, state: GraphState) -> Dict[str, Any]:
        """
        节点2: 本地搜索 (基于low-level关键词和图遍历)
        """
        low_level_keywords = state.get("low_level_keywords", [])
        query_text = " ".join(low_level_keywords) if low_level_keywords else state["question"]
        
        # 使用问题本身作为查询文本
        local_results = self.graph_store.local_search(query_text, top_k=10)
        
        context = []
        for result in local_results:
            context.append(f"Entity: {result['source']} - {result['source_desc']}")
            for rel in result['relations']:
                if rel['target']:  # 确保有目标实体
                    context.append(f"  -> {rel['relation']} -> {rel['target']}")
        
        local_context = "\n".join(context)
        print(f"--- Local Search Context Length: {len(local_context)}")
        return {"local_context": local_context}

    def global_search(self, state: GraphState) -> Dict[str, Any]:
        """
        节点3: 全局搜索 (基于high-level关键词和关系向量)
        """
        high_level_keywords = state.get("high_level_keywords", [])
        query_text = " ".join(high_level_keywords) if high_level_keywords else state["question"]
        
        # 使用问题本身作为查询文本
        global_results = self.graph_store.global_search(query_text, top_k=15)
        
        context = []
        for meta in global_results:
            context.append(f"Relationship: {meta['source']} - {meta['description']} -> {meta['target']}")
            
        global_context = "\n".join(context)
        print(f"--- Global Search Context Length: {len(global_context)}")
        return {"global_context": global_context}

    def answer_generation(self, state: GraphState) -> Dict[str, Any]:
        """
        节点4: 答案生成 (基于混合检索的去重上下文)
        """
        question = state["question"]
        local_context = state.get("local_context", "")
        global_context = state.get("global_context", "")
        
        # 合并并去重上下文
        combined_context = self._merge_and_deduplicate_context(local_context, global_context)
        
        # 使用报告中的答案生成Prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful AI assistant that answers questions based on the provided context from a knowledge graph.

Instructions:
1. Answer the user's question based ONLY on the information in the context below.
2. If the context does not contain enough information to answer the question, explicitly state "I don't have enough information to answer this question."
3. Provide specific entity names and relationships when relevant.
4. If multiple pieces of evidence support your answer, synthesize them coherently."""),
            ("human", """Context:
{context}

User Question:
{question}

Answer:""")
        ])
        
        chain = prompt | self.llm
        
        answer = chain.invoke({"context": combined_context, "question": question}).content
        
        print(f"--- Final Answer Generated (Context Length: {len(combined_context)})")
        return {"final_answer": answer}
    
    def _merge_and_deduplicate_context(self, local_context: str, global_context: str) -> str:
        """
        合并并去重本地和全局上下文
        """
        # 先本地后全局，基于行去重
        local_lines = set(local_context.split('\n')) if local_context else set()
        global_lines = set(global_context.split('\n')) if global_context else set()
        
        # 优先保留本地上下文
        merged_lines = list(local_lines) + [line for line in global_lines if line not in local_lines]
        
        # 格式化输出
        result = "=== Local Context ===\n"
        result += "\n".join([line for line in merged_lines if line in local_lines])
        result += "\n\n=== Global Context ===\n"
        result += "\n".join([line for line in merged_lines if line in global_lines and line not in local_lines])
        
        return result

    def run(self, question: str) -> str:
        """
        运行整个工作流
        """
        initial_state = {"question": question}
        
        # LangGraph的run方法会自动处理并行和状态传递
        result = self.graph.invoke(initial_state)
        
        return result["final_answer"]
