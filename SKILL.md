---
name: "knowledge-retrieval"
description: "检索本地知识库信息包括表单数据结构和SDK文档。当用户询问表单结构、SDK用法、API参考或需要查询本地知识文件时调用。"
---

# 本地知识检索技能

本技能提供本地知识库的检索能力，可检索表单数据结构、SDK知识及其他文档信息。

**设计理念**：本技能只负责检索知识并返回原始数据，不涉及LLM调用。调用者（Agent/LLM）根据返回结果自行决定如何处理和整合知识。

## 调用流程

```
Agent分析需求 → 生成检索关键词 → 调用skill检索 → 获取文档列表 → Agent决定如何处理
                                    ↓
                              可选：获取文档内容
```

### 详细流程

1. **Agent分析需求**：Agent分析用户需求，识别需要检索的知识类型（表单结构/SDK文档），生成检索关键词
2. **调用Skill检索**：调用 `retrieve_knowledge()` 进行检索，获取候选文档列表（包含路径和摘要）
3. **Agent处理结果**：Agent根据返回的文档路径和摘要，决定：
   - 哪些文档可能与需求相关
   - 是否需要获取某些文档的完整内容
   - 如何整合和应用这些知识

## 使用方式

### 基础用法

```python
from skill import retrieve_knowledge, get_document_content

# 1. 检索知识 - 返回文档列表（包含路径和摘要）
result = retrieve_knowledge(
    queries=["需求申请", "保存后更新字段"],
    knowledge_type="sdk"
)

# result 包含：
# - success: 是否成功
# - queries: 查询关键词
# - knowledge_type: 知识类型
# - documents: 文档列表（每个文档包含 doc_path 和 doc_summary）

# 2. 获取感兴趣的文档内容
for doc in result["documents"]:
    content_result = get_document_content(doc["doc_path"])
    if content_result["success"]:
        # Agent自己决定如何使用这些内容
        content = content_result["content"]
```

### 参数说明

#### retrieve_knowledge

| 参数 | 类型 | 说明 |
|-----|------|-----|
| queries | list[str] | 检索关键词列表 |
| knowledge_type | str | 知识类型，"sdk" 或 "form_structure" |
| api_base_url | str | 知识库服务API地址，默认 http://localhost:8000 |
| max_results | int | 返回的最大结果数，默认10 |

#### get_document_content

| 参数 | 类型 | 说明 |
|-----|------|-----|
| file_path | str | 文档路径（从 retrieve_knowledge 返回的 doc_path） |

### 返回格式

#### retrieve_knowledge 返回

```python
{
    "success": True,
    "queries": ["需求申请", "保存后更新字段"],
    "knowledge_type": "sdk",
    "documents": [
        {
            "doc_path": "/path/to/file.md",
            "doc_summary": "文档摘要...",
            "knowledge_type": "sdk"
        }
    ]
}
```

#### get_document_content 返回

```python
{
    "success": True,
    "file_path": "/path/to/file.md",
    "content": "文档完整内容..."
}
```

## 知识类型

### form_structure（表单数据结构）
- 包含：表单字段定义、字段类型、关联实体、验证规则
- 适用场景：需要了解某个表单有哪些字段、字段含义、字段关联关系

### sdk_doc（SDK/API文档）
- 包含：接口调用方法、事件处理、插件开发、数据操作
- 适用场景：需要了解如何实现某个功能、调用什么API、使用什么事件

## 文档筛选策略

检索返回的文档列表可能包含与需求不相关的文档，Agent需要根据 `doc_path`（文件路径）和 `doc_summary`（文档摘要）进行筛选。

### 筛选原则

1. **路径关键词匹配**：检查文件路径是否包含需求中的关键概念
   - 例如：需求涉及"需求申请单"，路径中包含 `pm_requirapplybill` 或 `需求申请` 的文档更相关

2. **摘要内容匹配**：检查文档摘要是否与需求功能直接相关
   - 例如：需求涉及"保存后更新字段"，摘要中提到"保存事件"、"字段更新"的文档更相关

3. **类型匹配**：确保文档类型与检索目标一致
   - 表单结构查询：优先选择表单定义类文档
   - SDK查询：优先选择API文档、事件说明类文档

### 筛选示例

```python
from skill import retrieve_knowledge, get_document_content

# 检索知识
result = retrieve_knowledge(
    queries=["需求申请", "保存后更新"],
    knowledge_type="sdk"
)

# 根据路径和摘要筛选相关文档
relevant_docs = []
for doc in result["documents"]:
    doc_path = doc["doc_path"].lower()
    doc_summary = doc["doc_summary"].lower()
    
    # 检查是否包含关键概念
    is_relevant = (
        "需求申请" in doc_path or "需求申请" in doc_summary or
        "保存" in doc_path or "保存" in doc_summary or
        "更新" in doc_path or "更新" in doc_summary
    )
    
    # 排除明显不相关的文档
    is_irrelevant = (
        "出差申请" in doc_path or  # 不同表单
        "报销" in doc_path        # 不同业务
    )
    
    if is_relevant and not is_irrelevant:
        relevant_docs.append(doc)

# 只获取相关文档的内容
for doc in relevant_docs:
    content_result = get_document_content(doc["doc_path"])
    # 处理内容...
```

## 辅助工具（可选）

本技能提供提示词模板帮助Agent更好地使用检索功能，但这些是**可选的**，Agent可以自行决定如何处理检索结果。

```python
from prompts import (
    get_requirement_decomposition_prompt,  # 帮助拆解需求生成检索关键词
    get_document_relevance_prompt,          # 帮助判断文档相关性
    get_knowledge_integration_prompt        # 帮助整合知识内容
)

# 示例1：使用提示词帮助生成检索关键词
prompt = get_requirement_decomposition_prompt("需求申请保存后更新部门字段")
# 将 prompt 发送给LLM，获取拆解后的检索任务

# 示例2：使用提示词帮助筛选文档
from prompts import get_document_relevance_prompt

prompt = get_document_relevance_prompt(
    requirement="需求申请保存后更新部门字段",
    documents=result["documents"]
)
# 将 prompt 发送给LLM，获取每个文档的相关性评分
```

## 完整示例

```python
from skill import retrieve_knowledge, get_document_content
from prompts import (
    get_requirement_decomposition_prompt,
    parse_decomposition_response
)

# 用户需求
requirement = "需求申请保存后根据申请人的所属部门更新需求部门"

# Step 1: Agent使用提示词（可选）帮助拆解需求
prompt = get_requirement_decomposition_prompt(requirement)
# response = llm_call(prompt)  # Agent自己调用LLM
tasks = parse_decomposition_response(response)

# Step 2: 根据拆解结果调用skill检索
for task in tasks["tasks"]:
    result = retrieve_knowledge(
        queries=task["search_queries"],
        knowledge_type=task["task_type"]
    )
    
    if result["success"]:
        # Step 3: Agent自己决定如何处理结果
        for doc in result["documents"]:
            # 判断是否需要获取内容
            if agent_thinks_relevant(doc):  # Agent自己的判断逻辑
                content_result = get_document_content(doc["doc_path"])
                # 使用内容...

# Step 4: Agent自己整合所有知识，生成最终回答
```

## 注意事项

- 确保本地知识库服务已启动（默认 http://localhost:8000）
- 本技能**不包含LLM调用**，所有LLM相关逻辑由调用者（Agent）自行处理
- 提示词工具是可选的，Agent可以使用自己的逻辑处理检索结果
