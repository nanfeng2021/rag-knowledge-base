# 🚀 RAG 知识库 - GitHub 推送指南

## 方法一：使用 GitHub CLI（最简单）

```bash
# 1. 登录 GitHub（会打开浏览器授权）
gh auth login

# 2. 选择以下选项：
#    - GitHub.com
#    - SSH (或者 HTTPS)
#    - 按提示完成授权

# 3. 创建并推送仓库
cd /root/.openclaw/workspace/rag-knowledge-base
gh repo create rag-knowledge-base --public \
  --description "RAG 知识库系统 - 支持飞书文档、本地文件的智能检索与问答" \
  --source=. --remote=origin --push
```

✅ **完成后访问**: https://github.com/nanfeng2021/rag-knowledge-base

---

## 方法二：手动创建仓库 + Git 推送

### 步骤 1: 创建 GitHub 仓库

1. 打开 https://github.com/new
2. Repository name: `rag-knowledge-base`
3. Description: `RAG 知识库系统 - 支持飞书文档、本地文件的智能检索与问答`
4. 选择 **Public**
5. ❌ **不要**勾选 "Add a README file"、".gitignore"、"license"
6. 点击 **Create repository**

### 步骤 2: 推送代码

在终端执行：

```bash
cd /root/.openclaw/workspace/rag-knowledge-base

# 设置远程仓库（HTTPS 方式）
git remote set-url origin https://github.com/nanfeng2021/rag-knowledge-base.git

# 推送（需要输入 GitHub username 和 token）
git push -u origin main
```

**注意**: 
- Username: `nanfeng2021`
- Password: 需要使用 **Personal Access Token**（不是账户密码）

### 步骤 3: 生成 Personal Access Token（如果还没有）

1. 访问：https://github.com/settings/tokens
2. 点击 **Generate new token (classic)**
3. Note: `RAG Knowledge Base Push`
4. Expiration: `No expiration` (或选择合适的时间)
5. Scopes: 勾选 **`repo`** (Full control of private repositories)
6. 点击 **Generate token**
7. **复制 token**（只会显示一次！）

然后在 git push 时：
- Username: `nanfeng2021`
- Password: 粘贴刚才复制的 token

---

## 方法三：使用自动化脚本

```bash
# 运行推送脚本
/root/.openclaw/workspace/rag-knowledge-base/push-to-github.sh
```

脚本会引导你完成操作。

---

## ✅ 验证推送成功

推送成功后，访问：
- https://github.com/nanfeng2021/rag-knowledge-base

应该能看到：
- ✅ README.md 文件
- ✅ 项目结构完整
- ✅ 提交历史

---

## 🔧 故障排查

### 问题：Permission denied (publickey)

**解决**: SSH key 未添加到 GitHub
```bash
# 查看公钥
cat ~/.ssh/id_ed25519.pub

# 复制到 GitHub: https://github.com/settings/keys
# 点击 New SSH Key，粘贴公钥
```

### 问题：Authentication failed

**解决**: 使用 Personal Access Token
1. 生成 token: https://github.com/settings/tokens
2. 使用 HTTPS URL: `git remote set-url origin https://github.com/nanfeng2021/rag-knowledge-base.git`
3. Push 时用 token 作为密码

### 问题：Repository not found

**解决**: 先创建仓库
1. 访问 https://github.com/new
2. 创建 `rag-knowledge-base` 仓库
3. 再执行推送命令

---

## 📊 当前状态

- ✅ 本地 Git 仓库已初始化
- ✅ README.md 已创建
- ✅ .gitignore 已配置
- ✅ 代码已提交到 main 分支
- ⏳ 等待推送到 GitHub

**本地提交记录:**
```
commit 1: Initial commit: RAG 知识库基础结构和配置
commit 2: feat: 添加 .gitignore 和完整的 README 文档
```

---

_创建时间：2026-04-18_
