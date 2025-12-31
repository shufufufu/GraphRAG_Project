package com.graphrag.api.domain;

import lombok.Data;

import java.util.Collection;

/**
 * 实体业务对象 (用于检索返回)
 */
@Data
public class EntityDO {
    private String id;
    private String entityName;
    private String entityType;
    private String description;
}
