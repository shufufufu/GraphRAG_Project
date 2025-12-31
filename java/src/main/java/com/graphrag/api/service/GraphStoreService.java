package com.graphrag.api.service;

import com.graphrag.api.client.KGraphClient;
import com.graphrag.api.domain.EntityPO;
import com.graphrag.api.domain.RelationPO;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;

/**
 * 图谱存储服务
 */
@Service
public class GraphStoreService {
    
    @Autowired
    private KGraphClient kGraphClient;
    
    
    /**
     * 批量插入实体到KGraph
     */
    public void batchInsertEntities(List<EntityPO> entities) {
        if (entities == null || entities.isEmpty()) {
            return;
        }
        
        StringBuilder cypherBuilder = new StringBuilder("CREATE ");
        
        for (int i = 0; i < entities.size(); i++) {
            EntityPO entity = entities.get(i);
            cypherBuilder.append(String.format(
                    "(e%d:entity {id: '%s', name: '%s', type: '%s', description: '%s', source_id: '%s'})",
                    i, entity.getId(), escapeCypher(entity.getEntityName()),
                    entity.getEntityType(), escapeCypher(entity.getDescription()),
                    entity.getSourceId()
            ));
            
            if (i < entities.size() - 1) {
                cypherBuilder.append(", ");
            }
        }
        
        kGraphClient.executeCypher(cypherBuilder.toString());
        
        // 同时插入到Elasticsearch进行向量索引
        // indexEntitiesToES(entities);
    }
    
    /**
     * 批量插入关系到KGraph
     */
    public void batchInsertRelations(List<RelationPO> relations) {
        if (relations == null || relations.isEmpty()) {
            return;
        }
        
        for (RelationPO relation : relations) {
            String cypher = String.format(
                    "MATCH (src:entity {name: '%s'}), (dst:entity {name: '%s'}) " +
                            "CREATE (src)-[r:relation {description: '%s', weight: %f, source_id: '%s'}]->(dst)",
                    escapeCypher(relation.getSrcEntityName()),
                    escapeCypher(relation.getDstEntityName()),
                    escapeCypher(relation.getDescription()),
                    relation.getWeight(),
                    relation.getSourceId()
            );
            
            kGraphClient.executeCypher(cypher);
        }
        
        // 同时插入到Elasticsearch进行向量索引
        // indexRelationsToES(relations);
    }
    
    /**
     * 删除指定sourceId的实体
     */
    public void deleteEntitiesBySourceIds(List<String> sourceIds) {
        if (sourceIds == null || sourceIds.isEmpty()) {
            return;
        }
        
        String sourceIdList = String.join("','", sourceIds);
        String cypher = String.format(
                "MATCH (e:entity) WHERE e.source_id IN ['%s'] DETACH DELETE e",
                sourceIdList
        );
        
        kGraphClient.executeCypher(cypher);
        
        // 同时从Elasticsearch删除
        // deleteEntitiesFromES(sourceIds);
    }
    
    /**
     * 删除指定sourceId的关系
     */
    public void deleteRelationsBySourceIds(List<String> sourceIds) {
        if (sourceIds == null || sourceIds.isEmpty()) {
            return;
        }
        
        String sourceIdList = String.join("','", sourceIds);
        String cypher = String.format(
                "MATCH ()-[r:relation]->() WHERE r.source_id IN ['%s'] DELETE r",
                sourceIdList
        );
        
        kGraphClient.executeCypher(cypher);
        
        // 同时从Elasticsearch删除
        // deleteRelationsFromES(sourceIds);
    }
    
    /**
     * Cypher字符串转义
     */
    private String escapeCypher(String str) {
        if (str == null) return "";
        return str.replace("'", "\\'").replace("\"", "\\\"");
    }
}
