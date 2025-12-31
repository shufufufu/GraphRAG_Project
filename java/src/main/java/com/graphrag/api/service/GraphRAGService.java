package com.graphrag.api.service;

import com.graphrag.api.domain.ChunkDO;
import com.graphrag.api.domain.EntityPO;
import com.graphrag.api.domain.RelationPO;
import com.graphrag.api.model.QueryResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * GraphRAG核心业务服务 (整合所有模块)
 */
@Service
public class GraphRAGService {

    @Autowired
    private DocumentSplitterService splitterService;
    
    @Autowired
    private EntityExtractionService extractionService;
    
    @Autowired
    private GraphStoreService graphStoreService;
    
    @Autowired
    private SearchService searchService;

    /**
     * 处理文档：分块 -> 抽取 -> 存储
     */
    public String processDocument(String content) {
        String documentId = "doc_" + System.currentTimeMillis();
        
        // 1. 文档分块
        List<ChunkDO> chunks = splitterService.splitDocument(documentId, content);
        System.out.println("Document split into " + chunks.size() + " chunks");
        
        // 2. 实体关系抽取
        List<EntityPO> allEntities = new ArrayList<>();
        List<RelationPO> allRelations = new ArrayList<>();
        
        for (ChunkDO chunk : chunks) {
            EntityExtractionService.GraphExtractionResult result = 
                    extractionService.extractEntitiesAndRelations(chunk.getContent(), chunk.getId());
            allEntities.addAll(result.getEntities());
            allRelations.addAll(result.getRelations());
        }
        
        System.out.println("Extracted " + allEntities.size() + " entities and " + allRelations.size() + " relations");
        
        // 3. 存储到图数据库
        graphStoreService.batchInsertEntities(allEntities);
        graphStoreService.batchInsertRelations(allRelations);
        
        return documentId;
    }

    /**
     * 增量更新文档
     */
    public void updateDocument(String documentId, String newContent) {
        // 1. 对新内容进行分块和抽取
        List<ChunkDO> newChunks = splitterService.splitDocument(documentId, newContent);
        
        List<EntityPO> newEntities = new ArrayList<>();
        List<RelationPO> newRelations = new ArrayList<>();
        
        for (ChunkDO chunk : newChunks) {
            EntityExtractionService.GraphExtractionResult result = 
                    extractionService.extractEntitiesAndRelations(chunk.getContent(), chunk.getId());
            newEntities.addAll(result.getEntities());
            newRelations.addAll(result.getRelations());
        }
        
        // 2. 删除旧的实体和关系（chunk ID格式为 doc_id_chunk_N）
        List<String> oldChunkIds = new ArrayList<>();
        for (int i = 0; i < 10; i++) { // 最多10个chunk
            oldChunkIds.add(documentId + "_chunk_" + i);
        }
        
        graphStoreService.deleteEntitiesBySourceIds(oldChunkIds);
        graphStoreService.deleteRelationsBySourceIds(oldChunkIds);
        
        // 3. 插入新的实体和关系
        graphStoreService.batchInsertEntities(newEntities);
        graphStoreService.batchInsertRelations(newRelations);
        
        System.out.println("Document " + documentId + " updated incrementally");
    }

    /**
     * 执行查询：关键词提取 -> 混合检索 -> 答案生成
     */
    public QueryResponse query(String query) {
        // 1. 关键词提取
        SearchService.KeywordExtractionResult keywords = extractKeywords(query);
        
        // 2. 混合检索
        SearchService.HybridSearchResult searchResult = searchService.hybridSearch(query, keywords);
        
        // 3. 答案生成
        String answer = generateAnswer(query, searchResult.getContext());
        
        return new QueryResponse(answer, null, searchResult.getContext());
    }
    
    /**
     * 关键词提取
     * 生产环境中应调用LLM
     */
    private SearchService.KeywordExtractionResult extractKeywords(String query) {
        // 基于分词的关键词提取
        List<String> words = Arrays.asList(query.split("\\s+"));
        return new SearchService.KeywordExtractionResult(words, words);
    }
    
    /**
     * 答案生成
     * 生产环境中应调用LLM
     */
    private String generateAnswer(String query, String context) {
        // 基于上下文生成答案
        return "根据知识图谱检索结果，" + query + " 的答案如下：[基于上下文生成的答案]";
    }
}
