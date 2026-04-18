#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG 知识库 Web 界面 - 简化版（仅关键词检索）
使用 Gradio 构建的交互式查询界面
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple

try:
    import gradio as gr
except ImportError:
    print("❌ 未安装 gradio，请先运行：pip install gradio")
    sys.exit(1)

# 配置
CONFIG_PATH = Path(__file__).parent.parent / "config" / "config.json"
CHUNKS_DIR = Path(__file__).parent.parent / "chunks"


class RAGWebEngine:
    """RAG Web 引擎（简化版）"""
    
    def __init__(self):
        self.config = self._load_config()
        self.chunks = []
        self.load_latest_chunks()
    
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
    
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """关键词搜索"""
        query_lower = query.lower()
        query_words = query_lower.split()
        
        scored_chunks = []
        for chunk in self.chunks:
            text = chunk["text"].lower()
            
            # 计算得分
            score = 0
            
            # 完整查询匹配（最高优先级）
            if query_lower in text:
                score += 100
            
            # 单词匹配
            for word in query_words:
                if len(word) >= 2:  # 忽略太短的词
                    if word in text:
                        score += 10
            
            # 字符级别重叠
            query_chars = set(query_lower)
            text_chars = set(text)
            overlap = len(query_chars & text_chars)
            score += overlap * 0.5
            
            if score > 0:
                chunk_copy = chunk.copy()
                chunk_copy["score"] = score
                chunk_copy["similarity"] = min(score / 50, 1.0)  # 归一化到 0-1
                scored_chunks.append(chunk_copy)
        
        # 按得分排序
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)
        
        return scored_chunks[:top_k]
    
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
#### 📄 结果 {i} - {source}
**相似度**: {score:.2%}

{text}

---
""")
        
        return "\n".join(formatted)
    
    def generate_answer(self, query: str, results: List[Dict[str, Any]]) -> str:
        """生成答案"""
        if not results:
            return "抱歉，我没有在知识库中找到相关信息。\n\n💡 **建议**:\n- 尝试换一种问法\n- 使用更专业的术语\n- 添加更多文档到知识库"
        
        # 提取来源
        sources = set(r.get("source", "").split("/")[0] for r in results)
        
        answer = f"""## 💡 根据知识库内容

我找到了 **{len(results)}** 条相关信息。

**来源**: {', '.join(sources)}

---

### 📋 关键信息：

"""
        
        for i, result in enumerate(results[:3], 1):
            text = result.get("text", "").strip()
            # 智能摘要：取前 200 字或到第一个句号
            if len(text) > 200:
                summary = text[:200].rsplit('。', 1)[0] + "..."
            else:
                summary = text
            answer += f"**{i}.** {summary}\n\n"
        
        answer += """
---
> ⚠️ **提示**: 以上信息来自本地知识库，仅供参考。实际加工前请进行首件试切验证。
"""
        
        return answer
    
    def get_stats(self) -> str:
        """获取统计信息"""
        total_chunks = len(self.chunks)
        total_docs = len(set(c.get("doc_id", "") for c in self.chunks))
        
        # 按来源分组
        sources_count = {}
        for chunk in self.chunks:
            source = chunk.get("source", "unknown")
            category = source.split("/")[0] if "/" in source else source
            sources_count[category] = sources_count.get(category, 0) + 1
        
        stats = f"""
### 📊 知识库统计

| 项目 | 数量 |
|------|------|
| 文档总数 | {total_docs} |
| 文本块数 | {total_chunks} |
| 检索模式 | 关键词检索 |

#### 按类别分布：

"""
        
        for source, count in sorted(sources_count.items(), key=lambda x: x[1], reverse=True):
            stats += f"- **{source}**: {count} 块\n"
        
        return stats


# 创建引擎实例
engine = RAGWebEngine()


def query_knowledge(query: str, top_k: int) -> Tuple[str, str, str]:
    """查询知识库"""
    if not query or not query.strip():
        return "请输入查询内容", "", engine.get_stats()
    
    # 搜索
    results = engine.search(query, top_k)
    
    # 生成答案
    answer = engine.generate_answer(query, results)
    
    # 格式化详细结果
    detailed = engine.format_results(results)
    
    # 更新统计
    stats = engine.get_stats()
    
    return answer, detailed, stats


def add_example_queries() -> List[List[str]]:
    """示例查询列表"""
    return [
        ["二轴车床能加工什么零件？"],
        ["G71 外径粗车循环怎么用？"],
        ["45 号钢的切削参数是多少？"],
        ["数控车床常见刀具类型有哪些？"],
        ["如何选择合适的刀片材质？"],
        ["螺纹加工的注意事项？"],
        ["CAD 转 G 代码的 AI 方案？"],
        ["五轴机床相比三轴的优势？"]
    ]


def create_ui() -> gr.Blocks:
    """创建 Gradio 界面"""
    
    custom_css = """
    .gradio-container {
        max-width: 1200px !important;
    }
    #query-input {
        font-size: 16px;
    }
    .result-box {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
    }
    """
    
    with gr.Blocks(
        title="RAG 知识库查询系统",
        theme=gr.themes.Soft(primary_hue="blue"),
        css=custom_css
    ) as demo:
        
        # 标题
        gr.Markdown("""
        # 🤖 RAG 知识库查询系统
        
        基于本地知识库的智能问答系统 - 专注于数控加工与 CAD/CAM 领域
        
        **支持主题**: 数控机床 | CAD/CAM | G 代码 | 工艺规划 | 刀具选择 | 切削参数
        """)
        
        # 主界面
        with gr.Row():
            # 左侧：输入区
            with gr.Column(scale=3):
                query_input = gr.Textbox(
                    label="🔍 输入问题",
                    placeholder="例如：二轴车床能加工什么零件？",
                    lines=3,
                    elem_id="query-input"
                )
                
                with gr.Row():
                    top_k_slider = gr.Slider(
                        minimum=1,
                        maximum=20,
                        value=5,
                        step=1,
                        label="📊 返回结果数量",
                        info="控制显示多少个相关结果"
                    )
                
                query_btn = gr.Button(
                    "🚀 开始查询",
                    variant="primary",
                    size="lg"
                )
                
                # 示例问题
                gr.Examples(
                    examples=add_example_queries(),
                    inputs=[query_input],
                    label="💡 示例问题（点击试试）"
                )
            
            # 右侧：统计信息
            with gr.Column(scale=2):
                stats_output = gr.Markdown(engine.get_stats())
                
                gr.Markdown("""
                ### 📖 使用技巧
                
                1. **提问要具体**: 包含关键词如"G71"、"切削参数"等
                2. **使用专业术语**: "进给率"、"转速"、"刀尖半径"等
                3. **可以追问**: 基于结果继续深入提问
                4. **调整结果数**: 找不到时增加返回数量
                
                ### 🆕 添加文档
                
                将新文档放入 `sources/` 目录后运行：
                ```bash
                python3 scripts/build_index.py
                ```
                """)
        
        gr.Markdown("---")
        
        # 结果展示区
        with gr.Row():
            with gr.Column(scale=2):
                answer_output = gr.Markdown(
                    label="🤖 AI 答案",
                    elem_classes=["result-box"]
                )
            
            with gr.Column(scale=1):
                detailed_output = gr.Markdown(
                    label="📑 详细结果",
                    elem_classes=["result-box"]
                )
        
        # 页脚
        gr.Markdown("""
        ---
        
        <div style="text-align: center; color: #666;">
        
        **维护者**: 旺财 🐕 | 
        **最后更新**: 2026-04-09 |
        **版本**: v1.0.0
        
        </div>
        """)
        
        # 绑定事件
        query_btn.click(
            fn=query_knowledge,
            inputs=[query_input, top_k_slider],
            outputs=[answer_output, detailed_output, stats_output]
        )
        
        # 支持回车键查询
        query_input.submit(
            fn=query_knowledge,
            inputs=[query_input, top_k_slider],
            outputs=[answer_output, detailed_output, stats_output]
        )
    
    return demo


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动 RAG 知识库 Web 界面")
    print("=" * 60)
    print(f"📊 已加载 {len(engine.chunks)} 个文本块")
    print(f"🧠 检索模式：关键词检索")
    print("=" * 60)
    print()
    print("🌐 访问地址:")
    print("   本地：http://localhost:7860")
    print("   局域网：http://$(hostname -I | awk '{print $1}'):7860")
    print()
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    
    demo = create_ui()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
        prevent_thread_lock=False
    )
