package com.graphrag.api.domain;

import lombok.Data;
import lombok.experimental.Accessors;

/**
 * 关系持久化对象
 */
@Data
@Accessors(chain = true)
public class RelationPO {
    private String id;
    private String srcEntityName;
    private String dstEntityName;
    private String srcEntityId;
    private String dstEntityId;
    private String description;
    private Float weight;
    private String sourceId; // 来源chunk ID
    private Long createTime;
}
