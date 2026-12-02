---
title: 安装
date: 2026-10-16
---

## Termux 安装

pip 安装相应的库，chroma，milvus 失败，选用 pocketvectdb
```bash
pip install --upgrade langchain langchain-ollama
pip install pocketvectdb
```

ollama 拉取镜像
```bash
ollama pull qwen3.5:0.8b
ollama pull nomic-embed-text
```
