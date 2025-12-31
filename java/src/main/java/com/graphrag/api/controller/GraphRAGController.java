package com.graphrag.api.controller;

import com.graphrag.api.service.GraphRAGService;
import com.graphrag.api.model.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

/**
 * RESTful API接口设计
 */
@RestController
@RequestMapping("/api/graphrag")
public class GraphRAGController {

    private final GraphRAGService graphRAGService;

    @Autowired
    public GraphRAGController(GraphRAGService graphRAGService) {
        this.graphRAGService = graphRAGService;
    }

    /**
     * 文档上传接口
     */
    @PostMapping("/documents")
    public ResponseEntity<DocumentUploadResponse> uploadDocument(
            @RequestBody DocumentUploadRequest request) {
        // 实际逻辑：调用Python服务进行实体抽取和图谱构建
        String documentId = graphRAGService.processDocument(request.getContent());
        return ResponseEntity.ok(new DocumentUploadResponse(documentId));
    }

    /**
     * 增量更新接口
     */
    @PutMapping("/documents/{documentId}")
    public ResponseEntity<Void> updateDocument(
            @PathVariable String documentId,
            @RequestBody DocumentUpdateRequest request) {
        // 实际逻辑：调用Python服务进行增量更新
        graphRAGService.updateDocument(documentId, request.getNewContent());
        return ResponseEntity.ok().build();
    }

    /**
     * 查询接口
     */
    @PostMapping("/query")
    public ResponseEntity<QueryResponse> query(@RequestBody QueryRequest request) {
        // 实际逻辑：调用Python服务执行混合检索和答案生成
        QueryResponse response = graphRAGService.query(request.getQuery());
        return ResponseEntity.ok(response);
    }
}
