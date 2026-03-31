"""
知识库API客户端模块
用于调用本地知识库服务的查询API
"""

import httpx
from typing import Optional, Literal, List
from dataclasses import dataclass, field
import os


@dataclass
class KnowledgeDocument:
    """知识文档"""
    doc_path: str
    doc_summary: str
    knowledge_type: Optional[str] = None
    relevance_score: int = 0
    reason: str = ""


@dataclass
class KnowledgeQueryResult:
    """知识库查询结果"""
    file_path: str
    content: Optional[str] = None
    content_preview: Optional[str] = None
    metadata: Optional[dict] = None
    knowledge_type: Optional[str] = None
    relevance_score: int = 0
    matched_keywords: List[str] = field(default_factory=list)
    task_type: Optional[str] = None
    task_description: Optional[str] = None


class KnowledgeBaseClient:
    """本地知识库服务客户端"""

    def __init__(self, base_url: str = "http://localhost:8000", timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(timeout=self.timeout)
        return self._client

    def search_knowledge(
        self,
        queries: List[str],
        knowledge_type: Literal["sdk", "form_structure"]
    ) -> List[KnowledgeDocument]:
        """
        搜索知识库
        
        Args:
            queries: 查询文本列表
            knowledge_type: 知识类型，"sdk" 或 "form_structure"
        
        Returns:
            匹配的知识文档列表（包含doc_path和doc_summary）
        """
        api_knowledge_type = "sdk_doc" if knowledge_type == "sdk" else "form_structure"
        
        queries_str = " ".join(queries) if isinstance(queries, list) else queries
        
        form_data = {
            "queries": queries_str,
            "knowledge_type": api_knowledge_type
        }
        
        return self._execute_search(form_data)

    def _execute_search(self, form_data: dict) -> List[KnowledgeDocument]:
        """执行搜索请求"""
        try:
            response = self.client.post(
                f"{self.base_url}/api/knowledge/search",
                data=form_data
            )
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get("results", []):
                if isinstance(item, dict):
                    results.append(KnowledgeDocument(
                        doc_path=item.get("doc_path", ""),
                        doc_summary=item.get("doc_summary", ""),
                        knowledge_type=form_data.get("knowledge_type")
                    ))
                elif isinstance(item, str):
                    # 兼容旧格式
                    results.append(KnowledgeDocument(
                        doc_path=item,
                        doc_summary="",
                        knowledge_type=form_data.get("knowledge_type")
                    ))
            return results
        except httpx.HTTPError as e:
            raise ConnectionError(f"知识库服务调用失败: {e}")

    def health_check(self) -> bool:
        """检查服务健康状态"""
        try:
            response = self.client.get(f"{self.base_url}/")
            return response.status_code == 200
        except httpx.HTTPError:
            return False

    def close(self):
        """关闭客户端连接"""
        if self._client:
            self._client.close()
            self._client = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def read_file_content(file_path: str) -> Optional[str]:
    """
    读取知识文件内容
    
    Args:
        file_path: 文件路径
    
    Returns:
        文件内容字符串，如果文件不存在则返回None
    """
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception:
            return None
    return None


__all__ = [
    "KnowledgeBaseClient",
    "KnowledgeDocument",
    "KnowledgeQueryResult",
    "read_file_content"
]
