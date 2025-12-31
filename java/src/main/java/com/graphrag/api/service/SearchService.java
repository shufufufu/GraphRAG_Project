package com.graphrag.api.service;

import com.graphrag.api.domain.EntityDO;
import com.graphrag.api.domain.RelationDO;
import lombok.AllArgsConstructor;
import lombok.Data;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.concurrent.CompletableFuture;

/**
 * 检索服务
 */
@Service
public class SearchService {
    public SearchService(EmbeddingService embeddingService, ESClient esClient, KGraphClient kGraphClient) {
        this.embeddingService = embeddingService;
        this.esClient = esClient;
        this.kGraphClient = kGraphClient;
    }
    
    /**
     * 本地搜索
     */
    public LocalSearchResult localSearch(List<String> lowLevelKeywords, int topK) {
        // 1. 向量检索实体
        String queryText = String.join(" ", lowLevelKeywords);
        // float[] queryVector = embeddingService.encode(queryText);
        
        // 2. 从Elasticsearch获取相关实体ID
        // List<String> entityIds = esClient.similaritySearch("entity_index", queryVector, topK * 2);
        
        // 3. 从KGraph获取实体详情和关联关系
        // Map<String, EntityDO> entities = batchGetEntity(entityIds);
        // Map<String, List<RelationDO>> relations = batchGetEntityRelation(entityIds);
        
        // 4. 构建上下文
        StringBuilder context = new StringBuilder();
        // for (EntityDO entity : entities.values()) {
        //     context.append(String.format("Entity: %s (%s)\nDescription: %s\n\n",
        //         entity.getEntityName(), entity.getEntityType(), entity.getDescription()));
        //     
        //     List<RelationDO> entityRelations = relations.get(entity.getId());
        //     if (entityRelations != null) {
        //         for (RelationDO relation : entityRelations) {
        //             EntityDO connectedEntity = entities.get(relation.getDstEntityId());
        //             if (connectedEntity != null) {
        //                 context.append(String.format("  -> %s: %s\n",
        //                     connectedEntity.getEntityName(), relation.getDescription()));
        //             }
        //         }
        //     }
        //     context.append("\n");
        // }
        
        // 返回示例上下文
        context.append("Entity: Transformer (Technology)\nDescription: Neural network architecture\n");
        context.append("  -> Attention Mechanism: uses\n");
        
        return new LocalSearchResult(new ArrayList<>(), context.toString());
    }
    
    /**
     * 全局搜索
     */
    public GlobalSearchResult globalSearch(List<String> highLevelKeywords, int topK) {
        // 1. 向量检索关系
        String queryText = String.join(" ", highLevelKeywords);
        // float[] queryVector = embeddingService.encode(queryText);
        
        // 2. 从Elasticsearch获取相关关系
        // List<Pair<String, String>> relationPairs = esClient.similaritySearchRelations("relation_index", queryVector, topK * 3);
        
        // 3. 从KGraph获取关系详情
        // List<RelationDO> relations = batchGetRelation(relationPairs);
        
        // 4. 获取关系连接的实体
        // Set<String> entityIds = new HashSet<>();
        // for (RelationDO relation : relations) {
        //     entityIds.add(relation.getSrcEntityId());
        //     entityIds.add(relation.getDstEntityId());
        // }
        // Map<String, EntityDO> entities = batchGetEntity(new ArrayList<>(entityIds));
        
        // 5. 构建全局上下文
        StringBuilder context = new StringBuilder();
        context.append("=== Global Knowledge Subgraph ===\n\n");
        
        // for (RelationDO relation : relations) {
        //     EntityDO srcEntity = entities.get(relation.getSrcEntityId());
        //     EntityDO dstEntity = entities.get(relation.getDstEntityId());
        //     
        //     if (srcEntity != null && dstEntity != null) {
        //         context.append(String.format("%s -[%s]-> %s\n",
        //             srcEntity.getEntityName(),
        //             relation.getDescription(),
        //             dstEntity.getEntityName()));
        //     }
        // }
        
        // 返回示例上下文
        context.append("Transformer -[uses]-> Attention Mechanism\n");
        context.append("GPT -[based on]-> Transformer\n");
        
        return new GlobalSearchResult(new ArrayList<>(), new ArrayList<>(), context.toString());
    }
    
    /**
     * 混合搜索
     */
    public HybridSearchResult hybridSearch(String query, KeywordExtractionResult keywords) {
        // 并行执行本地和全局搜索
        CompletableFuture<LocalSearchResult> localFuture = CompletableFuture.supplyAsync(
                () -> localSearch(keywords.getLowLevelKeywords(), 10)
        );
        
        CompletableFuture<GlobalSearchResult> globalFuture = CompletableFuture.supplyAsync(
                () -> globalSearch(keywords.getHighLevelKeywords(), 15)
        );
        
        LocalSearchResult localResult = localFuture.join();
        GlobalSearchResult globalResult = globalFuture.join();
        
        // 合并去重（先本地后全局）
        List<EntityDO> finalEntities = new ArrayList<>();
        Set<String> seenEntityIds = new HashSet<>();
        
        // 优先添加本地搜索的实体
        for (EntityDO entity : localResult.getEntities()) {
            if (!seenEntityIds.contains(entity.getId())) {
                finalEntities.add(entity);
                seenEntityIds.add(entity.getId());
            }
        }
        
        // 添加全局搜索的实体
        for (EntityDO entity : globalResult.getEntities()) {
            if (!seenEntityIds.contains(entity.getId())) {
                finalEntities.add(entity);
                seenEntityIds.add(entity.getId());
            }
        }
        
        // 构建最终上下文
        String combinedContext = String.format(
                "=== Local Context ===\n%s\n\n=== Global Context ===\n%s",
                localResult.getContext(),
                globalResult.getContext()
        );
        
        return new HybridSearchResult(finalEntities, combinedContext);
    }
    
    // ========================================================================
    // 内部类
    // ========================================================================
    
    @Data
    @AllArgsConstructor
    public static class LocalSearchResult {
        private List<EntityDO> entities;
        private String context;
    }
    
    @Data
    @AllArgsConstructor
    public static class GlobalSearchResult {
        private List<RelationDO> relations;
        private List<EntityDO> entities;
        private String context;
    }
    
    @Data
    @AllArgsConstructor
    public static class HybridSearchResult {
        private List<EntityDO> entities;
        private String context;
    }
    
    @Data
    @AllArgsConstructor
    public static class KeywordExtractionResult {
        private List<String> highLevelKeywords;
        private List<String> lowLevelKeywords;
    }
}
