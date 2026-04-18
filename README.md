# RAG 知识库 - 数控加工与 CAD/CAM

## 📚 知识库说明

这是一个本地 RAG（Retrieval-Augmented Generation）知识库，专门用于存储和检索：
- 数控机床基础知识
- CAD 图纸识别与处理
- G 代码生成规则
- 工艺规划与刀具选择
- 二轴车床加工流程

## 📁 目录结构

```
rag-knowledge-base/
├── README.md           # 本说明文件
├── config/             # 配置文件
│   └── config.json     # RAG 配置
├── sources/            # 原始文档来源
│   ├── feishu_docs/    # 飞书文档导出
│   ├── manuals/        # 技术手册
│   └── examples/       # 示例代码/G 代码
├── chunks/             # 分块后的文本
│   └── chunks_*.json   # 按主题分块
├── embeddings/         # 向量嵌入
│   └── embeddings_*.npy # NumPy 格式向量
└── indexes/            # 索引文件
    └── index_*.json    # FAISS 或相似索引
```

## 🚀 使用方法

### 1. 添加文档到知识库

将文档放入 `sources/` 对应目录：
- 飞书文档导出 → `sources/feishu_docs/`
- PDF 手册 → `sources/manuals/`
- G 代码示例 → `sources/examples/`

### 2. 构建知识库

```bash
cd /root/.openclaw/workspace/rag-knowledge-base
python scripts/build_index.py
```

### 3. 查询知识

```bash
python scripts/query.py "你的问题"
```

## 📋 当前收录内容

| 主题 | 来源 | 状态 |
|------|------|------|
| 数控机床基本概念 | 飞书文档 | ✅ 已收录 |
| 二轴机床生产流程 | 飞书文档 | ✅ 已收录 |
| CAD 到 G 代码平台方案 | 飞书文档 | ✅ 已收录 |
| 典型零件加工工艺 | 文档整理 | ✅ 已收录 |
| 切削参数参考表 | 公开资料 | ✅ 已收录 |
| 刀具库数据 | 厂商样本 | 🔄 收集中 |

## 🔧 技术栈

- **向量模型**: BGE-M3 / m3e-base (中文优化)
- **索引引擎**: FAISS / ChromaDB
- **分块策略**: 按语义段落 + 固定长度混合
- **检索方式**: 稠密检索 + 关键词混合

## 📝 更新日志

- 2026-04-09: 初始创建，收录数控加工基础知识

---

**维护者**: 旺财 🐕
**最后更新**: 2026-04-09
