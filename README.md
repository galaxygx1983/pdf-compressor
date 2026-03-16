# PDF 压缩 Skill

一个功能强大的 PDF 文件压缩技能，支持单文件压缩、批量压缩和对话式交互。

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 基本使用

```bash
# 单文件压缩
python pdf_skill.py document.pdf

# 指定压缩参数
python pdf_skill.py document.pdf --quality 30 --method pymupdf

# 批量压缩目录
python pdf_skill.py --batch /path/to/pdf/folder
```

## 功能特点

- 两种压缩引擎（PyMuPDF / PyPDF2）
- 对话式交互界面
- 批量并发处理
- 结构化 JSON 输出
- 错误降级处理

## 文档

详细使用说明请参阅 [SKILL.md](./SKILL.md)
