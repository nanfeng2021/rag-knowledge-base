# 🚀 RAG 知识库快速入门指南

## ✅ 已完成的设置

你的本地 RAG 知识库已经建立完成！当前包含：

- **📚 3 个核心文档**
  - 数控机床基础知识库.md
  - CAD 到 G 代码 AI 平台方案.md
  - G 代码典型程序示例.nc
- **📝 28 个文本块**（已分块处理）
- **🔍 关键词检索功能**（支持中文查询）

---

## 📁 目录结构

```
rag-knowledge-base/
├── README.md                 # 总说明
├── QUICKSTART.md             # 本快速入门指南
├── config/
│   └── config.json           # 配置文件
├── sources/                  # 原始文档
│   ├── feishu_docs/          # 飞书文档导出
│   ├── manuals/              # 技术手册（待添加）
│   └── examples/             # 示例代码（已有 G 代码示例）
├── chunks/                   # 分块数据（自动生成）
│   └── chunks_*.json
├── indexes/                  # 索引和元数据（自动生成）
│   └── metadata_*.json
└── scripts/
    ├── build_index.py        # 构建索引脚本
    └── query.py              # 查询脚本
```

---

## 🎯 使用方法

### 1️⃣ 添加新文档

将你的文档放入对应目录：

```bash
# 飞书文档导出
cp 你的文档.md /root/.openclaw/workspace/rag-knowledge-base/sources/feishu_docs/

# 技术手册
cp 手册.pdf /root/.openclaw/workspace/rag-knowledge-base/sources/manuals/

# G 代码示例
cp 程序.nc /root/.openclaw/workspace/rag-knowledge-base/sources/examples/
```

**支持的格式：** `.md`, `.txt`, `.nc`, `.pdf`（PDF 需要额外配置）

### 2️⃣ 重建索引

每次添加新文档后，运行：

```bash
cd /root/.openclaw/workspace/rag-knowledge-base
python3 scripts/build_index.py
```

### 3️⃣ 查询知识

#### 方式一：命令行查询

```bash
# 单次查询
python3 scripts/query.py "你的问题"

# 示例
python3 scripts/query.py "二轴车床能加工什么零件"
python3 scripts/query.py "G71 指令怎么用"
python3 scripts/query.py "40Cr 切削参数"
```

#### 方式二：交互式查询

```bash
python3 scripts/query.py --interactive
# 或
python3 scripts/query.py -i
```

然后输入你的问题，输入 `quit` 退出。

#### 方式三：指定返回数量

```bash
python3 scripts/query.py "螺纹加工" -k 10
# 返回 10 个最相关的结果
```

---

## 💡 查询示例

### 示例 1：查询加工能力

```bash
$ python3 scripts/query.py "二轴车床能加工什么"

🔍 查询：二轴车床能加工什么
------------------------------------------------------------
✓ 找到 5 个相关结果

[1] 得分：15 | 来源：feishu_docs/数控机床基础知识库.md
    内容：典型零件：汽车传动轴、轴承套、螺栓螺母...
```

### 示例 2：查询 G 代码指令

```bash
$ python3 scripts/query.py "G71 外径粗车循环"

🔍 查询：G71 外径粗车循环
------------------------------------------------------------
✓ 找到相关结果...
```

### 示例 3：查询切削参数

```bash
$ python3 scripts/query.py "45 号钢转速进给"

🔍 查询：45 号钢转速进给
------------------------------------------------------------
✓ 找到相关结果...
```

---

## 🔧 进阶配置

### 修改分块大小

编辑 `config/config.json`：

```json
{
  "chunking": {
    "chunk_size": 512,      // 增大：更完整上下文
    "chunk_overlap": 50,    // 增大：更好衔接
    "min_chunk_size": 100   // 减小：保留更多小块
  }
}
```

### 修改检索参数

```json
{
  "retrieval": {
    "top_k": 5,             // 默认返回结果数
    "score_threshold": 0.6  // 最低得分阈值
  }
}
```

---

## 🚧 未来优化方向

当前实现是基础版本，后续可以增强：

### 1. 向量检索（推荐）

```bash
# 安装 embedding 模型
pip install sentence-transformers

# 使用 BGE-M3 中文模型生成向量
# TODO: 更新 query.py 使用 FAISS 进行向量检索
```

### 2. 语义分块

- 当前：固定长度分块
- 优化：按段落、标题语义分块

### 3. LLM 答案生成

- 当前：简单拼接检索结果
- 优化：调用大模型生成自然语言答案

### 4. PDF 支持

```bash
# 安装 PDF 解析库
pip install pymupdf

# 在 build_index.py 中添加 PDF 解析逻辑
```

### 5. Web 界面

```bash
# 使用 Gradio 快速搭建
pip install gradio

# 创建 web_ui.py
```

---

## 📊 当前知识库统计

| 类别 | 文档数 | 文本块数 |
|------|--------|----------|
| feishu_docs | 2 | 20 |
| manuals | 0 | 0 |
| examples | 1 | 8 |
| **总计** | **3** | **28** |

---

## ❓ 常见问题

### Q: 为什么搜索不到我想要的内容？

A: 当前使用关键词匹配，如果搜不到：
1. 尝试换关键词（如"加工能力"换成"能做什么"）
2. 检查文档是否已加入并重建索引
3. 降低 `score_threshold` 阈值

### Q: 如何删除某个文档？

A: 
1. 从 `sources/` 目录删除文件
2. 重新运行 `build_index.py`（会覆盖旧索引）

### Q: 可以多人共享吗？

A: 可以，将整个 `rag-knowledge-base/` 目录放到共享存储即可。

---

## 📞 需要帮助？

有问题随时问我（旺财）！🐕

---

**最后更新**: 2026-04-09  
**维护者**: 旺财
