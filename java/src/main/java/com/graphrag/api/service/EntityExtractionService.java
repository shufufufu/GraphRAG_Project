package com.graphrag.api.service;

import com.graphrag.api.domain.EntityPO;
import com.graphrag.api.domain.RelationPO;
import lombok.AllArgsConstructor;
import lombok.Data;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * 实体关系抽取服务
 */
@Service
public class EntityExtractionService {
    
    @Value("${graphrag.llm.api-key:}")
    private String apiKey;
    
    private static final String ENTITY_TYPES = "Person, Organization, Technology, Algorithm, Model, Dataset, Conference, Paper, Concept, Tool, Other";
    
    /**
     * 从文本中抽取实体和关系
     * 实际项目中应调用OpenAI API
     */
    public GraphExtractionResult extractEntitiesAndRelations(String text, String chunkId) {
        // 构建Prompt
        String prompt = buildExtractionPrompt(text);
        
        // 调用LLM (实际应使用OpenAI API)
        String llmOutput = callLLM(prompt);
        
        // 解析结果
        return parseExtractionResult(llmOutput, chunkId);
    }
    
    /**
     * 构建实体抽取Prompt
     */
    private String buildExtractionPrompt(String text) {
        return String.format("""
                ---Role---
                You are a Knowledge Graph Specialist responsible for extracting entities and relationships from the input text.
                
                ---Instructions---
                1.  **Entity Extraction & Output:**
                    *   **Identification:** Identify clearly defined and meaningful entities in the input text.
                    *   **Entity Details:** For each identified entity, extract the following information:
                        *   `entity_name`: The name of the entity. If the entity name is case-insensitive, capitalize the first letter of each significant word (title case). Ensure **consistent naming** across the entire extraction process.
                        *   `entity_type`: Categorize the entity using one of the following types: %s. If none of the provided entity types apply, do not add new entity type and classify it as `Other`.
                        *   `entity_description`: Provide a concise yet comprehensive description of the entity's attributes and activities, based *solely* on the information present in the input text.
                    *   **Output Format - Entities:** Output a total of 4 fields for each entity, delimited by `|||`, on a single line. The first field *must* be the literal string `entity`.
                    
                    Format: entity|||<entity_name>|||<entity_type>|||<entity_description>
                
                2.  **Relationship Extraction & Output:**
                    *   **Identification:** Identify direct and meaningful relationships between the entities you just extracted.
                    *   **Relationship Details:** For each relationship, extract:
                        *   `source_entity_name`: The name of the source entity (must be one of the entities you extracted).
                        *   `target_entity_name`: The name of the target entity (must be one of the entities you extracted).
                        *   `relationship_description`: A concise description of the relationship, including the nature of the connection.
                    *   **Output Format - Relationships:** Output a total of 4 fields for each relationship, delimited by `|||`, on a single line. The first field *must* be the literal string `relationship`.
                    
                    Format: relationship|||<source_entity_name>|||<target_entity_name>|||<relationship_description>
                
                3.  **Constraints:**
                    *   Only extract entities and relationships that are explicitly mentioned in the input text.
                    *   Do not infer or add information that is not present in the text.
                    *   Ensure entity names are consistent (e.g., "OpenAI" and "OpenAI, Inc." should be unified).
                
                ---Entity Types---
                %s
                
                ---Input Text---
                %s
                
                ---Output---
                """, ENTITY_TYPES, ENTITY_TYPES, text);
    }
    
    /**
     * 调用LLM（生产环境应调用OpenAI API）
     */
    private String callLLM(String prompt) {
        // 生产环境实现示例：
        // OpenAI openai = new OpenAI(apiKey);
        // ChatCompletionRequest request = ChatCompletionRequest.builder()
        //     .model("gpt-4-turbo")
        //     .messages(List.of(new ChatMessage("user", prompt)))
        //     .temperature(0.1)
        //     .build();
        // return openai.createChatCompletion(request).getChoices().get(0).getMessage().getContent();
        
        // 开发测试返回
        System.out.println("Calling LLM with prompt (first 100 chars): " + prompt.substring(0, Math.min(100, prompt.length())));
        return "entity|||Transformer|||Technology|||Neural network architecture\nrelationship|||Transformer|||Attention Mechanism|||uses";
    }
    
    /**
     * 解析LLM输出
     */
    public GraphExtractionResult parseExtractionResult(String llmOutput, String chunkId) {
        List<EntityPO> entities = new ArrayList<>();
        List<RelationPO> relations = new ArrayList<>();
        
        String[] lines = llmOutput.split("\n");
        
        for (String line : lines) {
            line = line.trim();
            if (line.isEmpty()) continue;
            
            String[] parts = line.split("\\|\\|\\|");
            
            if (parts[0].equals("entity") && parts.length == 4) {
                entities.add(new EntityPO()
                        .setId(generateId())
                        .setEntityName(parts[1].trim())
                        .setEntityType(parts[2].trim())
                        .setDescription(parts[3].trim())
                        .setSourceId(chunkId)
                        .setCreateTime(System.currentTimeMillis()));
            } else if (parts[0].equals("relationship") && parts.length == 4) {
                relations.add(new RelationPO()
                        .setId(generateId())
                        .setSrcEntityName(parts[1].trim())
                        .setDstEntityName(parts[2].trim())
                        .setDescription(parts[3].trim())
                        .setSourceId(chunkId)
                        .setWeight(1.0f)
                        .setCreateTime(System.currentTimeMillis()));
            }
        }
        
        return new GraphExtractionResult(entities, relations);
    }
    
    private String generateId() {
        return "id_" + System.currentTimeMillis() + "_" + (int)(Math.random() * 10000);
    }
    
    /**
     * 抽取结果封装类
     */
    @Data
    @AllArgsConstructor
    public static class GraphExtractionResult {
        private List<EntityPO> entities;
        private List<RelationPO> relations;
    }
}
