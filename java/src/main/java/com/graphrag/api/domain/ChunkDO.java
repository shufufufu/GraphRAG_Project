package com.graphrag.api.domain;

import lombok.Data;
import lombok.experimental.Accessors;

/**
 * 文档分块对象
 */
@Data
@Accessors(chain = true)
public class ChunkDO {
    private String id;
    private String documentId;
    private String content;
    private Integer tokenCount;
    private Integer chunkIndex; // 在文档中的序号
    private Long createTime;
}
