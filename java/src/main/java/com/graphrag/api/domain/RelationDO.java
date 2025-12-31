package com.graphrag.api.domain;

import lombok.Data;

/**
 * 关系业务对象 (用于检索返回)
 */
@Data
public class RelationDO {
    private String id;
    private String srcEntityId;
    private String dstEntityId;
    private String srcEntityName;
    private String dstEntityName;
    private String description;
    private Float weight;
}
