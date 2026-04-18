#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG 知识库 Web 界面
使用 Gradio 构建的交互式查询界面
"""

import os
import sys
import json
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import gradio as gr
except ImportError:
    print("❌ 未安装 gradio，请先运行：pip install gradio")
    sys.exit(1)

try:
    from sentence_transformers import SentenceTransformer
    import faiss
    USE_VECTOR_SEARCH = True
except ImportError:
    USE_VECTOR_SEARCH = False
    print("⚠️  未安装向量检索依赖，将使用关键词搜索模式")

# 配置
CONFIG_PATH = Path(__file__).parent.parent / "config" / "config.json"
CHUNKS_DIR = Path(__file__).parent.parent / "chunks"


class RAGWebEngine:
    """RAG Web 引擎"""
    
    def __init__(self):
        self.config = self._load_config()
        self.chunks = []
        self.model = None
        self.embeddings = None
        self.index = None
        
        # 加载最新分块
        self.load_latest_chunks()
        
        # 初始化向量模型（如果可用）
        if USE_VECTOR_SEARCH:
            self._init_vector_model()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def load_latest_chunks(self) -> None:
        """加载最新的分块文件"""
        chunk_files = list(CHUNKS_DIR.glob("chunks_*.json"))
        
        if not chunk_files:
            print("⚠️  未找到分块文件，请先运行 build_index.py")
            return
        
        latest_file = max(chunk_files, key=lambda p: p.stat().st_mtime)
        print(f"📖 加载分块文件：{latest_file.name}")
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.chunks = data.get("chunks", [])
        
        print(f"✓ 已加载 {len(self.chunks)} 个文本块")
    
    def _init_vector_model(self) -> None:
        """初始化向量检索模型"""
        try:
            print("🚀 加载向量模型...")
            self.model = SentenceTransformer('BAAI/bge-m3', trust_remote_code=True)
            
            # 生成嵌入
            texts = [chunk["text"] for chunk in self.chunks]
            self.embeddings = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=True)
            
            # 构建 FAISS 索引
            dimension = self.embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # 内积相似度
            self.index.add(self.embeddings.astype('float32'))
            
            print("✓ 向量模型加载完成")
        except Exception as e:
            print(f"⚠️  向量模型加载失败：{e}")
            USE_VECTOR_SEARCH = False
    
    def _keyword_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """关键词搜索"""
        query_chars = set(query.lower())
        
        scored_chunks = []
        for chunk in self.chunks:
            text = chunk["text"].lower()
            text_chars = set(text)
            
            overlap = len(query_chars & text_chars)
            contains_query = 1 if query.lower() in text else 0
            
            score = overlap + contains_query * 10
            
            if score > 0:
                scored_chunks.append({
                    **chunk,
                    "score": float(score),
                    "similarity": score / (len(query_chars) + 1)
                })
        
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)
        return scored_chunks[:top_k]
    
    def _vector_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """向量检索"""
        if self.model is None or self.index is None:
            return self._keyword_search(query, top_k)
        
        try:
            # 生成查询向量
            query_embedding = self.model.encode([query], normalize_embeddings=True)
            
            # 搜索
            similarities, indices = self.index.search(query_embedding.astype('float32'), top_k)
            
            results = []
            for i, idx in enumerate(indices[0]):
                if idx < len(self.chunks):
                    chunk = self.chunks[idx].copy()
                    chunk["score"] = float(similarities[0][i])
                    chunk["similarity"] = float(similarities[0][i])
                    results.append(chunk)
            
            return results
        except Exception as e:
            print(f"向量检索错误：{e}")
            return self._keyword_search(query, top_k)
    
    def search(self, query: str, top_k: int = 5, use_vector: bool = True) -> List[Dict[str, Any]]:
        """执行搜索"""
        if use_vector and USE_VECTOR_SEARCH and self.index is not None:
            return self._vector_search(query, top_k)
        else:
            return self._keyword_search(query, top_k)
    
    def format_results(self, results: List[Dict[str, Any]]) -> str:
        """格式化搜索结果"""
        if not results:
            return "❌ 未找到相关结果"
        
        formatted = []
        for i, result in enumerate(results, 1):
            source = result.get("source", "未知")
            score = result.get("similarity", 0)
            text = result.get("text", "")
            
            formatted.append(f"""
### 📄 结果 {i} - {source}
**相似度**: {score:.4f}

{text}

---
""")
        
        return "\n".join(formatted)
    
    def generate_answer(self, query: str, results: List[Dict[str, Any]]) -> str:
        """生成答案（简单版本）"""
        if not results:
            return "抱歉，我没有在知识库中找到相关信息。请尝试换一种问法或添加更多文档。"
        
        # 提取关键信息
        sources = set(r.get("source", "") for r in results)
        
        answer = f"""## 💡 根据知识库内容

我找到了 **{len(results)}** 条相关信息，来源：{', '.join(sources)}

### 关键信息：

"""
        
        for i, result in enumerate(results[:3], 1):
            text = result.get("text", "").strip()
            # 提取前 300 字
            summary = text[:300] + "..." if len(text) > 300 else text
            answer += f"{i}. {summary}\n\n"
        
        answer += """
---
**提示**: 以上信息来自本地知识库，仅供参考。实际加工前请进行首件试切验证。
"""
        
        return answer


# 创建引擎实例
engine = RAGWebEngine()


def query_knowledge(query: str, top_k: int, use_vector: bool) -> Tuple[str, str]:
    """查询知识库"""
    if not query.strip():
        return "请输入查询内容", ""
    
    # 搜索
    results = engine.search(query, top_k, use_vector)
    
    # 生成答案
    answer = engine.generate_answer(query, results)
    
    # 格式化详细结果
    detailed = engine.format_results(results)
    
    return answer, detailed


def get_stats() -> str:
    """获取统计信息"""
    total_chunks = len(engine.chunks)
    total_docs = len(set(c.get("doc_id", "") for c in engine.chunks))
    
    # 按来源分组
    sources_count = {}
    for chunk in engine.chunks:
        source = chunk.get("source", "unknown").split("/")[0]
        sources_count[source] = sources_count.get(source, 0) + 1
    
    stats = f"""
### 📊 知识库统计

- **文档总数**: {total_docs}
- **文本块数**: {total_chunks}
- **检索模式**: {'向量检索' if USE_VECTOR_SEARCH else '关键词检索'}

#### 按类别分布：
"""
    
    for source, count in sorted(sources_count.items(), key=lambda x: x[1], reverse=True):
        stats += f"- {source}: {count} 块\n"
    
    return stats


def create_ui() -> gr.Blocks:
    """创建 Gradio 界面"""
    
    with gr.Blocks(title="RAG 知识库查询系统", theme=gr.themes.Soft()) as demo:
        
        gr.Markdown("""
        # 🤖 RAG 知识库查询系统
        
        基于本地知识库的智能问答系统
        
        **支持主题**: 数控机床 | CAD/CAM | G 代码 | 工艺规划 | 刀具选择
        """)
        
        with gr.Row():
            with gr.Column(scale=3):
                query_input = gr.Textbox(
                    label="输入问题",
                    placeholder="例如：二轴车床能加工什么零件？",
                    lines=3
                )
                
                with gr.Row():
                    top_k_slider = gr.Slider(
                        minimum=1,
                        maximum=20,
                        value=5,
                        step=1,
                        label="返回结果数量"
                    )
                    
                    vector_checkbox = gr.Checkbox(
                        label="使用向量检索",
                        value=USE_VECTOR_SEARCH,
                        interactive=USE_VECTOR_SEARCH
                    )
                
                query_btn = gr.Button("🔍 开始查询", variant="primary")
            
            with gr.Column(scale=2):
                stats_output = gr.Markdown(get_stats())
        
        gr.Markdown("---")
        
        with gr.Row():
            with gr.Column(scale=2):
                answer_output = gr.Markdown(label="AI 答案")
            
            with gr.Column(scale=1):
                detailed_output = gr.Markdown(label="详细结果")
        
        gr.Markdown("---")
        
        gr.Markdown("""
        ### 💡 使用提示
        
        1. **提问要具体**: "G71 指令怎么用" 比 "G71" 更好
        2. **使用专业术语**: "切削参数"、"进给率"、"转速" 等
        3. **可以追问**: 基于之前的结果继续提问
        
        ### 📝 示例问题
        
        - 二轴车床能加工什么零件？
        - G71 外径粗车循环怎么用？
        - 45 号钢的切削参数是多少？
        - 数控车床常见报警有哪些？
        - 如何选择合适的刀片材质？
        """)
        
        # 绑定事件
        query_btn.click(
            fn=query_knowledge,
            inputs=[query_input, top_k_slider, vector_checkbox],
            outputs=[answer_output, detailed_output]
        )
        
        # 支持回车键查询
        query_input.submit(
            fn=query_knowledge,
            inputs=[query_input, top_k_slider, vector_checkbox],
            outputs=[answer_output, detailed_output]
        )
        
        # 刷新统计
        demo.load(fn=get_stats, outputs=[stats_output])
    
    return demo


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动 RAG 知识库 Web 界面")
    print("=" * 60)
    print(f"📊 已加载 {len(engine.chunks)} 个文本块")
    print(f"🧠 检索模式：{'向量检索' if USE_VECTOR_SEARCH else '关键词检索'}")
    print("=" * 60)
    
    demo = create_ui()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
