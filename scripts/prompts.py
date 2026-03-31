"""
提示词模板模块（供调用者/Agent使用）

本模块提供一系列提示词模板，帮助调用者（Agent/LLM）更好地使用知识检索功能。
这些提示词是可选的，调用者可以根据自己的需求选择使用或自定义。
"""

from typing import List, Dict, Any


# =============================================================================
# 1. 需求拆解提示词 - 帮助Agent将用户需求转换为检索关键词
# =============================================================================

REQUIREMENT_DECOMPOSITION_PROMPT = """你是一个需求分析专家。请将用户的原始需求拆解成多个知识检索任务。

## 原始需求
{requirement}

## 知识库类型说明

1. **form_structure** - 表单数据结构知识
   - 包含：表单字段定义、字段类型、关联实体、验证规则等
   - 适用场景：需要了解某个表单有哪些字段、字段含义、字段关联关系

2. **sdk_doc** - SDK/API文档知识
   - 包含：接口调用方法、事件处理、插件开发、数据操作等
   - 适用场景：需要了解如何实现某个功能、调用什么API、使用什么事件

## 拆解要求

请分析用户需求，识别需要检索的知识类型和检索关键词，输出JSON格式：

```json
{{
    "tasks": [
        {{
            "task_type": "form_structure|sdk_doc",
            "search_queries": ["检索关键词1", "检索关键词2"],
            "description": "这个任务的检索目的说明"
        }}
    ],
    "analysis": "对用户需求的分析说明"
}}
```

## 拆解原则

1. 一个需求可能需要多种类型的知识，请分别创建检索任务
2. 检索关键词要准确、具体，能帮助向量检索找到相关知识
3. 对于表单结构查询，关键词是表单名称
4. 对于SDK文档查询，关键词应包含功能描述、API名称、事件名称等

## 示例

用户需求: "需求申请保存后根据申请人的所属部门更新需求部门和需求使用部门"

分析结果:
```json
{{
    "tasks": [
        {{
            "task_type": "form_structure",
            "search_queries": ["需求申请"],
            "description": "查找需求申请单表单结构，了解申请人、需求部门、需求使用部门字段的定义"
        }},
        {{
            "task_type": "sdk_doc",
            "search_queries": ["保存后更新字段", "afterExecuteOperationTransaction", "表单保存事件", "字段值更新"],
            "description": "查找保存后更新字段的实现方法，了解如何在保存后执行自定义逻辑"
        }}
    ],
    "analysis": "该需求涉及两个层面：1) 需要了解需求申请单的表单结构，找到申请人、需求部门、需求使用部门字段；2) 需要了解如何在保存后触发更新逻辑"
}}
```

---

请分析以下用户需求：

用户需求: "{requirement}"

请直接输出JSON结果，不要包含其他内容："""


# =============================================================================
# 2. 文档相关性判断提示词 - 帮助Agent筛选检索到的文档
# =============================================================================

DOCUMENT_RELEVANCE_PROMPT = """你是一个知识文档筛选专家。请根据用户需求和检索到的文档信息，判断每个文档是否与实现需求相关。

## 用户原始需求
{requirement}

## 检索到的文档列表
{doc_list}

## 筛选要求

请根据文档路径(doc_path)和文档摘要(doc_summary)，判断每个文档是否与实现用户需求相关。输出JSON格式：

```json
{{
    "filter_results": [
        {{
            "doc_index": 0,
            "is_relevant": true,
            "relevance_score": 8,
            "reason": "判断理由"
        }}
    ]
}}
```

## 评估标准

1. **路径匹配度**：文档路径是否包含需求中的关键概念
2. **摘要相关性**：文档摘要是否与需求功能直接相关
3. **类型匹配度**：文档类型是否符合当前检索任务

## 评分标准

- 10分：完全匹配，文档内容直接解决需求
- 7-9分：高度相关，文档包含关键信息
- 4-6分：部分相关，可能包含辅助信息
- 1-3分：弱相关，关联性较低
- 0分：不相关

---

请筛选以下文档："""


# =============================================================================
# 3. 知识整合提示词 - 帮助Agent整合检索到的知识内容
# =============================================================================

KNOWLEDGE_INTEGRATION_PROMPT = """你是一个知识整合专家。请根据用户需求，整合检索到的知识内容，提取与需求相关的信息。

## 用户原始需求
{requirement}

## 检索到的知识文件内容

{knowledge_content}

## 整合要求

1. **提取关键信息**：从每个知识文件中提取与需求相关的关键信息
2. **结构化整理**：按知识类型（表单结构/SDK文档）组织信息
3. **标注来源**：说明每条知识来自哪个文件
4. **给出建议**：基于知识内容，给出实现需求的建议

## 输出格式

请用中文回答，包含以下部分：

### 1. 需求分析
（简要分析用户需求的要点）

### 2. 相关知识整理

#### 表单结构知识
（字段定义、字段类型、关联实体等）

#### SDK/API知识
（接口调用方法、事件处理、代码示例等）

### 3. 实现建议
（基于检索到的知识，给出实现需求的建议）

### 4. 知识来源
（说明每条知识来自哪个文件）

---

请整合以上知识："""


# =============================================================================
# 辅助函数
# =============================================================================

def get_requirement_decomposition_prompt(requirement: str) -> str:
    """生成需求拆解提示词
    
    帮助Agent将用户需求拆解为多个检索任务。
    
    Args:
        requirement: 用户的原始需求文本
    
    Returns:
        完整的提示词字符串
    """
    return REQUIREMENT_DECOMPOSITION_PROMPT.format(requirement=requirement)


def get_document_relevance_prompt(requirement: str, documents: List[Dict[str, Any]]) -> str:
    """生成文档相关性判断提示词
    
    帮助Agent判断检索到的文档是否与需求相关。
    
    Args:
        requirement: 用户的原始需求文本
        documents: 检索到的文档列表，每个文档包含 doc_path 和 doc_summary
    
    Returns:
        完整的提示词字符串
    """
    doc_list = "\n".join([
        f"{i}. 路径: {d.get('doc_path', '')}\n   摘要: {d.get('doc_summary', '')}"
        for i, d in enumerate(documents)
    ])
    return DOCUMENT_RELEVANCE_PROMPT.format(
        requirement=requirement,
        doc_list=doc_list
    )


def get_knowledge_integration_prompt(requirement: str, knowledge_files: List[Dict[str, Any]]) -> str:
    """生成知识整合提示词
    
    帮助Agent整合检索到的知识内容。
    
    Args:
        requirement: 用户的原始需求文本
        knowledge_files: 知识文件列表，每个文件包含 file_path 和 content
    
    Returns:
        完整的提示词字符串
    """
    knowledge_content = ""
    for i, file_info in enumerate(knowledge_files, 1):
        file_path = file_info.get('file_path', '')
        content = file_info.get('content', '')
        knowledge_content += f"\n\n{'='*60}\n"
        knowledge_content += f"### 知识文件 {i}: {file_path}\n"
        knowledge_content += f"{'='*60}\n"
        if content:
            # 限制内容长度，避免超出上下文限制
            knowledge_content += content[:3000]
            if len(content) > 3000:
                knowledge_content += "\n\n... (内容过长，已截断)"
    
    return KNOWLEDGE_INTEGRATION_PROMPT.format(
        requirement=requirement,
        knowledge_content=knowledge_content
    )


def parse_decomposition_response(response_text: str) -> Dict[str, Any]:
    """解析需求拆解响应
    
    从LLM的响应中解析出JSON格式的任务列表。
    
    Args:
        response_text: LLM的响应文本
    
    Returns:
        解析后的字典，包含 tasks 和 analysis 字段
    """
    import json
    try:
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        data = json.loads(response_text.strip())
        return data
    except json.JSONDecodeError:
        return {
            "tasks": [],
            "analysis": "解析失败"
        }


def parse_relevance_response(response_text: str) -> List[Dict[str, Any]]:
    """解析文档相关性判断响应
    
    从LLM的响应中解析出每个文档的相关性判断结果。
    
    Args:
        response_text: LLM的响应文本
    
    Returns:
        文档相关性判断结果列表
    """
    import json
    try:
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        data = json.loads(response_text.strip())
        return data.get("filter_results", [])
    except json.JSONDecodeError:
        return []


__all__ = [
    # 提示词模板
    "REQUIREMENT_DECOMPOSITION_PROMPT",
    "DOCUMENT_RELEVANCE_PROMPT",
    "KNOWLEDGE_INTEGRATION_PROMPT",
    # 提示词生成函数
    "get_requirement_decomposition_prompt",
    "get_document_relevance_prompt",
    "get_knowledge_integration_prompt",
    # 响应解析函数
    "parse_decomposition_response",
    "parse_relevance_response",
]
