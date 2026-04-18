#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG 知识库查询脚本
用于检索和回答问题
"""

import os
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

# 配置
CHUNKS_DIR = Path(__file__).parent.parent / "chunks"
CONFIG_PATH = Path(__file__).parent.parent / "config" / "config.json"


class RAGQueryEngine:
    """RAG 查询引擎"""
    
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
        
        # 选择最新的文件
        latest_file = max(chunk_files, key=lambda p: p.stat().st_mtime)
        print(f"📖 加载分块文件：{latest_file.name}")
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.chunks = data.get("chunks", [])
        
        print(f"✓ 已加载 {len(self.chunks)} 个文本块")
    
    def _simple_keyword_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        简单的关键词搜索（基线实现）
        
        TODO: 替换为向量检索（使用 embedding 模型）
        """
        # 中文分词简化处理：按字符匹配
        query_chars = set(query.lower())
        
        scored_chunks = []
        for chunk in self.chunks:
            text = chunk["text"].lower()
            
            # 计算重叠字符数
            text_chars = set(text)
            overlap = len(query_chars & text_chars)
            
            # 或者检查是否包含完整查询词
            contains_query = 1 if query.lower() in text else 0
            
            score = overlap + contains_query * 10
            
            if score > 0:
                scored_chunks.append({
                    **chunk,
                    "score": score,
                    "matched_terms": list(query_chars & text_chars)
                })
        
        # 按得分排序
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)
        
        return scored_chunks[:top_k]
    
    def query(self, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        执行查询
        
        Args:
            query: 查询文本
            top_k: 返回结果数量（默认使用配置值）
        
        Returns:
            相关文本块列表
        """
        if top_k is None:
            top_k = self.config["retrieval"]["top_k"]
        
        print(f"\n🔍 查询：{query}")
        print("-" * 60)
        
        results = self._simple_keyword_search(query, top_k)
        
        if not results:
            print("❌ 未找到相关结果")
            return []
        
        print(f"✓ 找到 {len(results)} 个相关结果\n")
        
        for i, result in enumerate(results, 1):
            print(f"[{i}] 得分：{result['score']} | 来源：{result['source']}")
            print(f"    内容：{result['text'][:200]}...")
            print()
        
        return results
    
    def generate_answer(self, query: str, context: List[Dict[str, Any]]) -> str:
        """
        基于检索结果生成答案
        
        TODO: 集成 LLM 生成自然语言答案
        """
        if not context:
            return "抱歉，我没有找到相关信息。"
        
        # 简单拼接（实际应该用 LLM 生成）
        answer = "根据知识库内容：\n\n"
        
        for i, ctx in enumerate(context, 1):
            answer += f"{i}. [{ctx['source']}]\n"
            answer += f"   {ctx['text']}\n\n"
        
        return answer
    
    def interactive_mode(self) -> None:
        """交互式查询模式"""
        print("\n" + "=" * 60)
        print("💬 RAG 知识库交互式查询")
        print("=" * 60)
        print("输入问题开始查询，输入 'quit' 退出\n")
        
        while True:
            try:
                query = input("你：").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("👋 再见！")
                    break
                
                if not query:
                    continue
                
                results = self.query(query)
                
                if results:
                    answer = self.generate_answer(query, results)
                    print("🤖 " + answer)
                    print("-" * 60)
            
            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
            except Exception as e:
                print(f"❌ 错误：{e}")


def main():
    parser = argparse.ArgumentParser(description="RAG 知识库查询工具")
    parser.add_argument("query", nargs="?", help="查询问题")
    parser.add_argument("-i", "--interactive", action="store_true", help="交互式模式")
    parser.add_argument("-k", "--top-k", type=int, default=5, help="返回结果数量")
    
    args = parser.parse_args()
    
    engine = RAGQueryEngine()
    
    if args.interactive or not args.query:
        engine.interactive_mode()
    else:
        results = engine.query(args.query, args.top_k)
        if results:
            answer = engine.generate_answer(args.query, results)
            print("\n" + answer)


if __name__ == "__main__":
    main()
