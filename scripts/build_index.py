#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG 知识库构建脚本
用于将文档分块、生成向量嵌入、构建索引
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

# 配置
CONFIG_PATH = Path(__file__).parent.parent / "config" / "config.json"
SOURCES_DIR = Path(__file__).parent.parent / "sources"
CHUNKS_DIR = Path(__file__).parent.parent / "chunks"
INDEXES_DIR = Path(__file__).parent.parent / "indexes"

class RAGKnowledgeBase:
    """RAG 知识库构建器"""
    
    def __init__(self):
        self.config = self._load_config()
        self.chunks = []
        self.metadata = {
            "created_at": datetime.now().isoformat(),
            "total_documents": 0,
            "total_chunks": 0,
            "documents": []
        }
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _chunk_text(self, text: str, doc_id: str, source: str) -> List[Dict[str, Any]]:
        """
        将文本分块
        
        策略：
        1. 按段落分割（\n\n）
        2. 合并小段落，直到达到 chunk_size
        3. 保持语义完整性
        """
        chunk_size = self.config["chunking"]["chunk_size"]
        chunk_overlap = self.config["chunking"]["chunk_overlap"]
        
        # 简单实现：按固定长度分块（可优化为语义分块）
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # 尝试在句子边界处切分
            if end < len(text):
                for sep in ['。', '；', '\n', ',']:
                    last_sep = text[start:end].rfind(sep)
                    if last_sep > chunk_size // 2:
                        end = start + last_sep + 1
                        break
            
            chunk_text = text[start:end].strip()
            
            if len(chunk_text) >= self.config["chunking"]["min_chunk_size"]:
                chunk_id = f"{doc_id}_{len(chunks)}"
                chunks.append({
                    "chunk_id": chunk_id,
                    "doc_id": doc_id,
                    "source": source,
                    "text": chunk_text,
                    "start_pos": start,
                    "end_pos": end,
                    "chunk_index": len(chunks)
                })
            
            start = end - chunk_overlap if end < len(text) else len(text)
        
        return chunks
    
    def _generate_doc_id(self, file_path: Path) -> str:
        """生成文档 ID"""
        content = file_path.read_bytes()
        return hashlib.md5(content).hexdigest()[:12]
    
    def _extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        """提取文档元数据"""
        stat = file_path.stat()
        return {
            "filename": file_path.name,
            "filepath": str(file_path.relative_to(SOURCES_DIR)),
            "size_bytes": stat.st_size,
            "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "category": file_path.parent.name
        }
    
    def process_document(self, file_path: Path) -> None:
        """处理单个文档"""
        print(f"📄 处理文档：{file_path}")
        
        doc_id = self._generate_doc_id(file_path)
        metadata = self._extract_metadata(file_path)
        
        # 读取文档内容
        try:
            content = file_path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            print(f"  ⚠️  跳过二进制文件：{file_path}")
            return
        
        # 分块
        chunks = self._chunk_text(content, doc_id, metadata["filepath"])
        print(f"  ✓ 生成 {len(chunks)} 个文本块")
        
        # 添加到总列表
        self.chunks.extend(chunks)
        
        # 更新元数据
        self.metadata["documents"].append({
            "doc_id": doc_id,
            **metadata,
            "chunk_count": len(chunks)
        })
        self.metadata["total_documents"] += 1
        self.metadata["total_chunks"] += len(chunks)
    
    def process_all_documents(self) -> None:
        """处理所有文档"""
        print("🔍 扫描文档源...")
        
        for category in ["feishu_docs", "manuals", "examples"]:
            category_dir = SOURCES_DIR / category
            if not category_dir.exists():
                continue
            
            print(f"\n📁 类别：{category}")
            for file_path in category_dir.rglob("*"):
                if file_path.is_file() and file_path.suffix in [".md", ".txt", ".nc", ".pdf"]:
                    self.process_document(file_path)
    
    def save_chunks(self) -> None:
        """保存分块结果"""
        CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
        
        output_file = CHUNKS_DIR / f"chunks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                "config": self.config,
                "metadata": self.metadata,
                "chunks": self.chunks
            }, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 已保存分块文件：{output_file}")
    
    def save_metadata(self) -> None:
        """保存元数据"""
        INDEXES_DIR.mkdir(parents=True, exist_ok=True)
        
        # 更新配置文件中的元数据
        self.config["metadata"]["updated_at"] = datetime.now().isoformat()
        self.config["metadata"]["total_documents"] = self.metadata["total_documents"]
        self.config["metadata"]["total_chunks"] = self.metadata["total_chunks"]
        
        config_file = Path(__file__).parent.parent / "config" / "config.json"
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
        
        # 保存详细元数据
        metadata_file = INDEXES_DIR / f"metadata_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
        
        print(f"📊 已保存元数据：{metadata_file}")
    
    def build(self) -> None:
        """构建完整知识库"""
        print("=" * 60)
        print("🚀 开始构建 RAG 知识库")
        print("=" * 60)
        
        # 处理所有文档
        self.process_all_documents()
        
        # 保存结果
        self.save_chunks()
        self.save_metadata()
        
        print("\n" + "=" * 60)
        print("✅ 知识库构建完成！")
        print("=" * 60)
        print(f"📚 文档总数：{self.metadata['total_documents']}")
        print(f"📝 文本块总数：{self.metadata['total_chunks']}")
        print(f"⏰ 完成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    kb = RAGKnowledgeBase()
    kb.build()
