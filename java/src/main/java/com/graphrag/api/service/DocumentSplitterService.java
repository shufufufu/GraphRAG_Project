package com.graphrag.api.service;

import com.graphrag.api.domain.ChunkDO;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

/**
 * 文档分块服务
 */
@Service
public class DocumentSplitterService {
    
    private static final int CHUNK_SIZE = 512; // tokens
    private static final int OVERLAP = 128; // tokens
    
    /**
     * 将文档分块
     * 实际项目中应使用HanLP进行更精细的分句
     */
    public List<ChunkDO> splitDocument(String documentId, String content) {
        List<ChunkDO> chunks = new ArrayList<>();
        
        // 按字符数分块（生产环境应按token数）
        int charSize = CHUNK_SIZE * 2; // 1 token ≈ 2个中文字符
        int overlapChars = OVERLAP * 2;
        
        int start = 0;
        int chunkIndex = 0;
        
        while (start < content.length()) {
            int end = Math.min(start + charSize, content.length());
            
            // 尝试在句子边界切分
            if (end < content.length()) {
                int lastPeriod = content.lastIndexOf('。', end);
                int lastQuestion = content.lastIndexOf('？', end);
                int lastExclamation = content.lastIndexOf('！', end);
                
                int boundary = Math.max(lastPeriod, Math.max(lastQuestion, lastExclamation));
                if (boundary > start) {
                    end = boundary + 1;
                }
            }
            
            String chunkContent = content.substring(start, end);
            
            ChunkDO chunk = new ChunkDO()
                    .setId(documentId + "_chunk_" + chunkIndex)
                    .setDocumentId(documentId)
                    .setContent(chunkContent)
                    .setTokenCount(countTokens(chunkContent))
                    .setChunkIndex(chunkIndex)
                    .setCreateTime(System.currentTimeMillis());
            
            chunks.add(chunk);
            
            // 下一个chunk从overlap位置开始
            start = end - overlapChars;
            if (start < 0) start = end;
            chunkIndex++;
        }
        
        return chunks;
    }
    
    /**
     * Token计数（生产环境应使用tiktoken或类似工具）
     */
    private int countTokens(String text) {
        // 粗略估算：中文1字符≈0.5token，英文1词≈1token
        return text.length() / 2;
    }
}
