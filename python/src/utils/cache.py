"""
缓存工具模块
"""

from typing import Any, Optional, Dict
from functools import lru_cache
import time


class SimpleCache:
    """
    内存缓存实现，基于LRU策略。
    """
    def __init__(self, max_size: int = 10000, ttl_seconds: int = 300):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self._cache: Dict[str, tuple[Any, float]] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if key not in self._cache:
            return None
        
        value, timestamp = self._cache[key]
        
        # 检查是否过期
        if time.time() - timestamp > self.ttl_seconds:
            del self._cache[key]
            return None
        
        return value
    
    def set(self, key: str, value: Any):
        """设置缓存值"""
        # 简单的LRU：如果超过最大容量，删除最旧的
        if len(self._cache) >= self.max_size:
            oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k][1])
            del self._cache[oldest_key]
        
        self._cache[key] = (value, time.time())
    
    def clear(self):
        """清空缓存"""
        self._cache.clear()


# 全局实体缓存实例
entity_cache = SimpleCache(max_size=10000, ttl_seconds=300)
