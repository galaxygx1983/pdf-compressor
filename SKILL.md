# PDF 压缩 Skill (pdf-compressor)

## 触发条件

**命令触发：**
- `/pdf-compressor`
- `pdf-compressor`
- `/pdf-compress`
- `pdf-compress`

**语义触发（当用户提到以下任意关键词时自动触发）：**
- "压缩 PDF" / "compress PDF"
- "减小 PDF 大小" / "reduce PDF size"
- "PDF 优化" / "PDF optimization"
- "PDF 太大了" / "PDF is too large"
- "让 PDF 文件变小"
- "batch compress PDF"
- "批量压缩 PDF"
- "compress pdf files"
- "PDF 文件太大"
- "优化 PDF 图像质量"

## 功能范围

### 1. 单文件压缩
压缩单个 PDF 文件，支持两种压缩引擎：
- **PyMuPDF**: 图像优化效果好，适合含大量图像的 PDF
- **PyPDF2**: 轻量级，兼容性好，适合纯文本 PDF

### 2. 批量压缩
批量处理多个 PDF 文件或整个目录：
- 支持递归搜索子目录
- 并发处理（可调整线程数）
- 自动统计压缩结果

## 交互模式

对话式引导用户提供参数：

1. **询问输入文件/目录路径** - 确认要压缩的文件
2. **询问输出路径** - 可选，默认同目录加 `_compressed` 后缀
3. **询问压缩方法** - PyMuPDF（推荐）或 PyPDF2
4. **询问图像质量** - 1-100，默认 50%（平衡模式）
5. **批量处理时询问并发数** - 默认 4 线程
6. **执行压缩并显示结果** - 展示压缩统计

## 默认参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| 图像质量 | 50% | 平衡模式（10-30% 高压缩，31-60% 平衡，61-100% 高质量） |
| 压缩方法 | PyMuPDF | 推荐，压缩效果好 |
| 并发线程数 | 4 | 平衡并发数 |
| 错误处理 | 降级策略 | PyMuPDF 失败→尝试 PyPDF2 |
| 递归搜索 | true | 批量处理时递归搜索子目录 |

## 使用方法

### 命令行方式

```bash
# 单文件压缩（默认参数）
python pdf_skill.py /path/to/input.pdf

# 指定压缩参数
python pdf_skill.py /path/to/input.pdf --quality 30 --method pymupdf

# 批量压缩目录中的所有 PDF
python pdf_skill.py --batch /path/to/directory

# 指定输出目录
python pdf_skill.py --batch /path/to/input --output /path/to/output

# 调整并发数
python pdf_skill.py --batch /path/to/input --workers 8
```

### Python API 方式

```python
from pdf_skill import PDFCompressSkill

skill = PDFCompressSkill()

# 单文件压缩
result = skill.compress_single(
    input_path="input.pdf",
    method="pymupdf",
    image_quality=50
)
print(skill.to_json(result))

# 批量压缩
result = skill.compress_batch(
    input_paths=["/path/to/dir1", "/path/to/dir2"],
    method="pymupdf",
    image_quality=40,
    workers=4
)
print(skill.to_json(result))
```

### 对话式交互

```
用户：请帮我压缩这个 PDF 文件：document.pdf

Skill: 好的，我将使用 PyMuPDF 引擎压缩 document.pdf，图像质量设置为 50%（平衡模式）。
      压缩后的文件将保存为 document_compressed.pdf。
      是否需要调整压缩参数？

用户：用更高的压缩率

Skill: 好的，我将使用 30% 的图像质量进行高压缩。开始压缩...
      压缩成功：5.2MB -> 1.8MB (65.4% 压缩)
```

## 压缩方法对比

| 方法 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **PyMuPDF** | 压缩效果好，支持图像优化 | 依赖较大 | 包含大量图像的 PDF |
| **PyPDF2** | 轻量级，兼容性好 | 压缩效果有限 | 纯文本 PDF |

## 图像质量参考

| 质量范围 | 压缩强度 | 适用场景 |
|----------|----------|----------|
| 1-30 | 高压缩 | 网络传输、邮件附件 |
| 31-60 | 平衡压缩 | 日常使用、推荐默认 |
| 61-100 | 低压缩 | 打印、高质量需求 |

## 输出格式

### 控制台输出
```
开始压缩 PDF 文件：document.pdf
使用方法：pymupdf
压缩成功!
原始大小：5.20MB
压缩后大小：1.80MB
压缩比例：65.38%
输出文件：document_compressed.pdf
```

### 结构化 JSON 返回
```json
{
  "success": true,
  "input_path": "/absolute/path/to/input.pdf",
  "output_path": "/absolute/path/to/output_compressed.pdf",
  "method": "pymupdf",
  "image_quality": 50,
  "original_size": 5452595,
  "compressed_size": 1889034,
  "original_size_formatted": "5.20MB",
  "compressed_size_formatted": "1.80MB",
  "compression_ratio": 65.38,
  "message": "压缩成功：5.20MB -> 1.80MB (65.4% 压缩)"
}
```

## 依赖

安装依赖：
```bash
pip install -r requirements.txt
```

requirements.txt 内容：
```
PyPDF2==3.0.1
PyMuPDF==1.23.14
Pillow==10.1.0
```

## 文件结构

```
pdf-compressor/
├── SKILL.md              # 技能定义文档
├── README.md             # 快速开始指南
├── requirements.txt      # 依赖
├── scripts/              # 核心模块
│   ├── pdf_skill.py      # Skill 入口和主类
│   ├── pdf_compressor.py # 单文件压缩引擎
│   └── batch_compressor.py  # 批量处理工具
└── examples/             # 示例配置
    └── config.example.json
```

## 错误处理策略

1. **静默降级** - PyMuPDF 失败时自动尝试 PyPDF2
2. **详细报错** - 降级也失败时报告详细错误信息
3. **文件验证** - 压缩前检查文件是否存在和格式
4. **路径兼容** - 支持中文路径和特殊字符

## 测试要求

1. **单文件压缩测试** - 验证基本压缩功能
2. **批量压缩测试** - 验证并发处理和进度显示
3. **错误处理测试** - 验证降级策略和错误报告
4. **压缩比例验证** - 验证不同质量参数的压缩效果
5. **边界情况测试** - 空文件、损坏文件、超大文件

## 注意事项

1. **备份原文件** - 压缩前请备份重要的原始 PDF 文件
2. **质量平衡** - 根据用途选择合适的压缩参数
3. **文件权限** - 确保对输入和输出目录有读写权限
4. **内存使用** - 处理大文件时可能需要较多内存
5. **编码支持** - 文件路径支持中文和特殊字符

## 故障排除

**Q: 压缩后文件反而变大了**
A: 可能是原文件已经高度压缩，尝试调整压缩参数或使用不同方法

**Q: 压缩后 PDF 页面变成黑色**
A: 已修复 - 所有 PyMuPDF 压缩都使用安全模式，使用不同的渲染参数

**Q: 批量处理中断**
A: 检查文件权限和磁盘空间，可以减少并发线程数重试
