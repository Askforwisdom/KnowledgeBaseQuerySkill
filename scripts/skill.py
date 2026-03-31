"""
知识检索技能入口文件
提供知识检索功能，返回原始检索结果，由调用者（Agent/LLM）进行后续处理
"""

from typing import List, Optional
from api_client import (
    KnowledgeBaseClient,
    KnowledgeDocument,
    KnowledgeQueryResult,
    read_file_content
)


class KnowledgeRetrievalSkill:
    """本地知识检索技能 - 纯数据检索，不包含 LLM 逻辑"""
    
    def __init__(self, api_client: Optional[KnowledgeBaseClient] = None):
        self.api_client = api_client or KnowledgeBaseClient()

    def search(
        self,
        queries: List[str],
        knowledge_type: str = "sdk",
        max_results: int = 10
    ) -> dict:
        """
        搜索知识库
        
        根据查询关键词检索知识库，返回检索到的文档列表（包含路径和摘要）。
        调用者（Agent/LLM）可以根据返回结果决定如何进一步处理。
        
        Args:
            queries: 检索关键词列表
            knowledge_type: 知识类型，"sdk" 或 "form_structure"
            max_results: 返回的最大结果数
        
        Returns:
            dict: 包含以下字段：
                - success: 是否成功
                - queries: 原始查询关键词
                - knowledge_type: 知识类型
                - documents: 检索到的文档列表（包含 doc_path 和 doc_summary）
                - error: 错误信息（如果失败）
        """
        try:
            docs = self.api_client.search_knowledge(
                queries=queries,
                knowledge_type=knowledge_type
            )
            
            # 限制返回数量
            docs = docs[:max_results]
            
            return {
                "success": True,
                "queries": queries,
                "knowledge_type": knowledge_type,
                "documents": [
                    {
                        "doc_path": d.doc_path,
                        "doc_summary": d.doc_summary,
                        "knowledge_type": d.knowledge_type
                    }
                    for d in docs
                ]
            }
        except Exception as e:
            return {
                "success": False,
                "queries": queries,
                "knowledge_type": knowledge_type,
                "documents": [],
                "error": str(e)
            }

    def get_document_content(self, file_path: str) -> dict:
        """
        获取知识文档的完整内容
        
        Args:
            file_path: 文档路径
        
        Returns:
            dict: 包含以下字段：
                - success: 是否成功
                - file_path: 文件路径
                - content: 文件内容
                - error: 错误信息（如果失败）
        """
        content = read_file_content(file_path)
        if content is not None:
            return {
                "success": True,
                "file_path": file_path,
                "content": content
            }
        else:
            return {
                "success": False,
                "file_path": file_path,
                "error": "文件不存在或无法读取"
            }

    def check_service_health(self) -> bool:
        """检查知识库服务健康状态"""
        return self.api_client.health_check()


def create_skill(
    api_base_url: str = "http://localhost:8000"
) -> KnowledgeRetrievalSkill:
    """
    创建知识检索技能实例
    
    Args:
        api_base_url: 知识库服务API地址
    
    Returns:
        KnowledgeRetrievalSkill实例
    """
    api_client = KnowledgeBaseClient(base_url=api_base_url)
    return KnowledgeRetrievalSkill(api_client=api_client)


def retrieve_knowledge(
    queries: list[str],
    knowledge_type: str = "sdk",
    api_base_url: str = "http://localhost:8000",
    max_results: int = 10
) -> dict:
    """
    知识检索主接口
    
    根据查询关键词检索知识库，返回检索到的文档列表（包含路径和摘要）。
    调用者（Agent/LLM）可以根据返回结果决定如何进一步处理。
    
    Args:
        queries: 检索关键词列表
        knowledge_type: 知识类型，"sdk" 或 "form_structure"
        api_base_url: 知识库服务API地址
        max_results: 返回的最大结果数
    
    Returns:
        dict: 包含以下字段：
            - success: 是否成功
            - queries: 原始查询关键词
            - knowledge_type: 知识类型
            - documents: 检索到的文档列表（包含 doc_path 和 doc_summary）
            - error: 错误信息（如果失败）
    """
    skill = create_skill(api_base_url=api_base_url)
    return skill.search(
        queries=queries,
        knowledge_type=knowledge_type,
        max_results=max_results
    )


def get_document_content(file_path: str) -> dict:
    """
    获取知识文档的完整内容
    
    Args:
        file_path: 文档路径
    
    Returns:
        dict: 包含以下字段：
            - success: 是否成功
            - file_path: 文件路径
            - content: 文件内容
            - error: 错误信息（如果失败）
    """
    content = read_file_content(file_path)
    if content is not None:
        return {
            "success": True,
            "file_path": file_path,
            "content": content
        }
    else:
        return {
            "success": False,
            "file_path": file_path,
            "error": "文件不存在或无法读取"
        }


def check_knowledge_service(api_base_url: str = "http://localhost:8000") -> bool:
    """
    检查知识库服务是否可用
    
    Args:
        api_base_url: 知识库服务API地址
    
    Returns:
        bool: 服务是否健康
    """
    client = KnowledgeBaseClient(base_url=api_base_url)
    return client.health_check()


__all__ = [
    "retrieve_knowledge",
    "get_document_content",
    "check_knowledge_service",
    "KnowledgeRetrievalSkill",
    "KnowledgeBaseClient",
    "KnowledgeDocument",
    "KnowledgeQueryResult",
    "create_skill",
    "read_file_content"
]
