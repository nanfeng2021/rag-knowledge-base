#!/bin/bash

echo "🚀 RAG 知识库推送到 GitHub"
echo ""
echo "请按以下步骤操作："
echo ""
echo "1️⃣ 在浏览器打开：https://github.com/new"
echo "2️⃣  Repository name: rag-knowledge-base"
echo "3️⃣  Description: RAG 知识库系统 - 支持飞书文档、本地文件的智能检索与问答"
echo "4️⃣  选择 Public"
echo "5️⃣  ❌ 不要勾选 'Add a README file'"
echo "6️⃣  点击 'Create repository'"
echo ""
read -p "✅ 创建完成后按回车继续..."

# 设置远程仓库
echo ""
echo "📡 设置远程仓库..."
git remote set-url origin git@github.com:nanfeng2021/rag-knowledge-base.git

# 推送
echo "🚀 推送到 GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 推送成功！"
    echo ""
    echo "🌐 访问你的仓库："
    echo "   https://github.com/nanfeng2021/rag-knowledge-base"
    echo ""
else
    echo ""
    echo "❌ 推送失败，请检查："
    echo "   1. SSH key 是否已添加到 GitHub: https://github.com/settings/keys"
    echo "   2. 仓库是否已创建：https://github.com/nanfeng2021/rag-knowledge-base"
    echo ""
    echo "或者使用 HTTPS 方式（需要输入 GitHub token）："
    echo "   git remote set-url origin https://github.com/nanfeng2021/rag-knowledge-base.git"
    echo "   git push -u origin main"
fi
