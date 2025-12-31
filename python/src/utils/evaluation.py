"""
评估脚本
"""

from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


class GraphRAGEvaluator:
    """
    GraphRAG系统评估器
    """
    def __init__(self, llm_model: str = "gpt-4-turbo"):
        self.llm = ChatOpenAI(model=llm_model, temperature=0.0)
    
    def evaluate_comprehensiveness(self, question: str, answer: str, context: str) -> int:
        """
        评估全面性 (Comprehensiveness)：答案是否覆盖了问题的所有关键方面
        返回：1-5分
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert evaluator for question-answering systems.

Evaluate the **Comprehensiveness** of the answer on a scale of 1-5:
- 5: The answer covers all key aspects of the question with rich details
- 4: The answer covers most key aspects with good details
- 3: The answer covers some key aspects but misses important information
- 2: The answer only partially addresses the question
- 1: The answer barely addresses the question

Output ONLY a single number (1-5)."""),
            ("human", """Question: {question}

Context (retrieved from knowledge graph):
{context}

Answer:
{answer}

Score:""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "question": question,
            "context": context,
            "answer": answer
        }).content
        
        try:
            return int(response.strip())
        except:
            return 3  # 默认中等分数
    
    def evaluate_diversity(self, question: str, answer: str, context: str) -> int:
        """
        评估多样性 (Diversity)：答案是否提供了多角度的信息
        返回：1-5分
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert evaluator for question-answering systems.

Evaluate the **Diversity** of the answer on a scale of 1-5:
- 5: The answer provides information from multiple distinct perspectives/sources
- 4: The answer provides information from several perspectives
- 3: The answer provides some variety but is somewhat one-sided
- 2: The answer is mostly from a single perspective
- 1: The answer lacks diversity entirely

Output ONLY a single number (1-5)."""),
            ("human", """Question: {question}

Context (retrieved from knowledge graph):
{context}

Answer:
{answer}

Score:""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "question": question,
            "context": context,
            "answer": answer
        }).content
        
        try:
            return int(response.strip())
        except:
            return 3
    
    def evaluate_groundedness(self, question: str, answer: str, context: str) -> int:
        """
        评估忠实度 (Groundedness)：答案是否基于检索到的上下文，没有幻觉
        返回：1-5分
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert evaluator for question-answering systems.

Evaluate the **Groundedness** of the answer on a scale of 1-5:
- 5: All claims in the answer are directly supported by the context
- 4: Most claims are supported, with minor unsupported details
- 3: Some claims are supported, but there are notable unsupported statements
- 2: Many claims are not supported by the context
- 1: The answer contains significant hallucinations

Output ONLY a single number (1-5)."""),
            ("human", """Question: {question}

Context (retrieved from knowledge graph):
{context}

Answer:
{answer}

Score:""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "question": question,
            "context": context,
            "answer": answer
        }).content
        
        try:
            return int(response.strip())
        except:
            return 4  # 默认较高分数
    
    def evaluate_multi_hop_success(self, question: str, answer: str, 
                                   expected_entities: List[str]) -> bool:
        """
        评估多跳问题回答成功率
        检查答案中是否包含预期的关键实体
        """
        answer_lower = answer.lower()
        matched_count = sum(1 for entity in expected_entities if entity.lower() in answer_lower)
        
        # 如果至少匹配了一半的预期实体，认为成功
        return matched_count >= len(expected_entities) / 2
    
    def evaluate_all(self, question: str, answer: str, context: str) -> Dict[str, Any]:
        """
        执行所有评估指标
        """
        return {
            "comprehensiveness": self.evaluate_comprehensiveness(question, answer, context),
            "diversity": self.evaluate_diversity(question, answer, context),
            "groundedness": self.evaluate_groundedness(question, answer, context)
        }


# 示例使用
if __name__ == "__main__":
    evaluator = GraphRAGEvaluator()
    
    # 评估案例
    test_question = "BERT模型和GPT模型的预训练方法有什么不同？"
    test_answer = "BERT使用掩码语言模型（MLM）进行预训练，而GPT使用自回归语言模型。BERT是双向的，GPT是单向的。"
    test_context = "Entity: BERT - 使用MLM和NSP任务\nEntity: GPT - 使用自回归语言模型"
    
    scores = evaluator.evaluate_all(test_question, test_answer, test_context)
    
    print("=== 评估结果 ===")
    print(f"全面性 (Comprehensiveness): {scores['comprehensiveness']}/5")
    print(f"多样性 (Diversity): {scores['diversity']}/5")
    print(f"忠实度 (Groundedness): {scores['groundedness']}/5")
