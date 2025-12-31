package com.graphrag.api.domain;

import lombok.Data;
import lombok.experimental.Accessors;

/**
 * 实体持久化对象
 */
@Data
@Accessors(chain = true)
public class EntityPO {
    private String id;
    private String entityName;
    private String entityType;
    private String description;
    private String sourceId; // 来源chunk ID，支持逗号分隔的多个sourceId
    private Long createTime;
    
    /**
     * 移除指定的sourceIds
     */
    public void removeSourceIds(java.util.Set<String> idsToRemove) {
        if (sourceId == null) return;
        
        String[] ids = sourceId.split(",");
        java.util.List<String> remainingIds = new java.util.ArrayList<>();
        
        for (String id : ids) {
            if (!idsToRemove.contains(id.trim())) {
                remainingIds.add(id.trim());
            }
        }
        
        this.sourceId = String.join(",", remainingIds);
    }
}
