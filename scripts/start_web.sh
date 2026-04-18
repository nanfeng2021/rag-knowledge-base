#!/bin/bash
# RAG 知识库 Web 界面启动脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/../venv"

echo "============================================================"
echo "🚀 RAG 知识库 Web 界面"
echo "============================================================"

# 检查虚拟环境
if [ ! -d "$VENV_DIR" ]; then
    echo "❌ 虚拟环境不存在，正在创建..."
    cd "$SCRIPT_DIR/.."
    python3 -m venv venv
    
    echo "📦 安装依赖..."
    source "$VENV_DIR/bin/activate"
    pip install gradio sentence-transformers faiss-cpu -q
fi

# 激活虚拟环境
source "$VENV_DIR/bin/activate"

# 检查分块文件
CHUNKS_COUNT=$(ls -1 "$SCRIPT_DIR/../chunks/"chunks_*.json 2>/dev/null | wc -l)
if [ "$CHUNKS_COUNT" -eq 0 ]; then
    echo "⚠️  未找到分块文件，正在构建索引..."
    python3 "$SCRIPT_DIR/build_index.py"
fi

# 启动 Web 界面（简化版，无需向量模型）
echo "🌐 启动 Web 服务..."
echo "   访问地址：http://localhost:7860"
IP_ADDR=$(hostname -I 2>/dev/null | awk '{print $1}')
if [ -n "$IP_ADDR" ]; then
    echo "   局域网访问：http://${IP_ADDR}:7860"
fi
echo "============================================================"
echo ""

python3 "$SCRIPT_DIR/web_ui_simple.py"
