# RAG 知识库系统

> 基于检索增强生成（RAG）的智能问答系统，支持飞书文档、本地文件的知识库构建与查询

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)

---

## 🌟 功能特性

- ✅ **多源数据接入**: 支持飞书文档、Markdown、TXT、PDF 等多种格式
- ✅ **智能分块**: 自动文本分段，支持自定义分块策略
- ✅ **向量嵌入**: 使用 Embedding 模型生成向量表示
- ✅ **高效检索**: 基于向量相似度的快速检索
- ✅ **Web 界面**: 简洁易用的查询界面
- ✅ **API 接口**: RESTful API，易于集成

---

## 🚀 快速开始

### 环境要求

- Python 3.12+
- pip package manager

### 安装依赖

```bash
cd rag-knowledge-base
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

### 构建索引

```bash
# 构建知识库索引
python scripts/build_index.py
```

### 启动 Web 界面

```bash
# 简单版 Web UI
python scripts/web_ui_simple.py

# 完整版 Web UI（推荐）
python scripts/web_ui.py
```

访问 `http://localhost:8501` 查看界面。

### 命令行查询

```bash
# 查询知识库
python scripts/query.py "你的问题"
```

---

## 📁 项目结构

```
rag-knowledge-base/
├── config/
│   └── config.json          # 配置文件
├── sources/                 # 原始数据源
│   ├── feishu_docs/         # 飞书文档
│   └── examples/            # 示例文件
├── chunks/                  # 分块后的文本（自动生成）
├── embeddings/              # 向量嵌入（自动生成）
├── indexes/                 # 索引文件（自动生成）
├── scripts/
│   ├── build_index.py       # 构建索引脚本
│   ├── query.py             # 查询脚本
│   ├── web_ui.py            # Web 界面（完整版）
│   └── web_ui_simple.py     # Web 界面（简化版）
├── QUICKSTART.md            # 快速入门指南
├── WEB_UI_GUIDE.md          # Web 界面使用指南
├── README.md                # 本文件
└── requirements.txt         # Python 依赖
```

---

## 🔧 配置说明

编辑 `config/config.json` 进行配置：

```json
{
  "embedding_model": "text-embedding-ada-002",
  "chunk_size": 500,
  "chunk_overlap": 50,
  "similarity_threshold": 0.7,
  "top_k_results": 5
}
```

### 配置项说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `embedding_model` | Embedding 模型名称 | text-embedding-ada-002 |
| `chunk_size` | 文本分块大小 | 500 |
| `chunk_overlap` | 分块重叠大小 | 50 |
| `similarity_threshold` | 相似度阈值 | 0.7 |
| `top_k_results` | 返回结果数量 | 5 |

---

## 📖 使用指南

### 1. 准备数据

将文档放入 `sources/` 目录：

- **飞书文档**: 放在 `sources/feishu_docs/`（Markdown 格式）
- **本地文件**: 放在 `sources/examples/` 或其他子目录

### 2. 构建索引

```bash
python scripts/build_index.py
```

脚本会自动：
1. 读取 `sources/` 下的所有文档
2. 按配置的 `chunk_size` 分块
3. 生成 Embedding 向量
4. 保存到 `indexes/` 目录

### 3. 查询知识

**命令行查询：**
```bash
python scripts/query.py "什么是 RAG？"
```

**Web 界面查询：**
1. 启动 Web UI: `python scripts/web_ui.py`
2. 访问 `http://localhost:8501`
3. 在搜索框输入问题

---

## 🛠️ 高级用法

### 自定义 Embedding 模型

支持多种 Embedding 模型：

- OpenAI: `text-embedding-ada-002`
- Sentence Transformers: `all-MiniLM-L6-v2`
- 本地模型：修改 `build_index.py` 中的加载逻辑

### 批量查询

```python
from scripts.query import query_knowledge_base

questions = [
    "RAG 的工作原理是什么？",
    "如何处理长文档？",
    "相似度阈值如何设置？"
]

for q in questions:
    results = query_knowledge_base(q, top_k=3)
    print(f"问题：{q}")
    print(f"答案：{results[0]['content']}\n")
```

### 集成到其他应用

```python
from rag_query import RAGQueryEngine

engine = RAGQueryEngine(
    index_path="indexes/",
    embedding_model="text-embedding-ada-002"
)

result = engine.query("你的问题", top_k=5)
print(result)
```

---

## 📊 性能优化

### 1. 缓存 Embedding

首次构建索引后，Embedding 会保存到 `embeddings/` 目录，后续增量更新时不会重新计算。

### 2. 使用 FAISS 加速检索

对于大规模知识库（>10k 文档），建议使用 FAISS：

```bash
pip install faiss-cpu
```

修改 `config.json`:
```json
{
  "use_faiss": true,
  "faiss_index_type": "IVF"
}
```

### 3. 异步查询

对于高并发场景，使用异步查询：

```python
import asyncio
from scripts.query_async import async_query

async def main():
    results = await async_query("你的问题")
    print(results)

asyncio.run(main())
```

---

## 🔍 故障排查

### 问题 1: 索引构建失败

**症状**: `build_index.py` 报错退出

**解决**:
1. 检查 `sources/` 目录下是否有有效文档
2. 确认 Python 版本 >= 3.12
3. 查看错误日志定位具体问题

### 问题 2: 查询结果为空

**症状**: 查询返回空列表或相似度很低

**解决**:
1. 降低 `similarity_threshold`（如改为 0.5）
2. 增加 `top_k_results` 数量
3. 检查索引是否正确构建：`ls indexes/`

### 问题 3: Web UI 无法访问

**症状**: 浏览器显示连接拒绝

**解决**:
1. 确认服务已启动：`ps aux | grep web_ui`
2. 检查端口占用：`netstat -tlnp | grep 8501`
3. 防火墙设置：`sudo ufw allow 8501`

---

## 📚 相关资源

- [RAG 技术原理](https://ai.baidu.com/tech/kg/rag)
- [LangChain RAG 教程](https://python.langchain.com/docs/use_cases/question_answering/)
- [Facebook FAISS 库](https://github.com/facebookresearch/faiss)
- [HuggingFace Embedding 模型](https://huggingface.co/models?pipeline_tag=sentence-similarity)

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

MIT License © 2026

---

## 👥 维护者

- **作者**: 南风
- **GitHub**: [@nanfeng2021](https://github.com/nanfeng2021)

---

_最后更新：2026-04-18_  
_RAG 知识库版本：v1.0.0_
