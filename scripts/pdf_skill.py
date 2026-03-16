#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF 压缩 Skill - 核心模块
支持单文件压缩和批量压缩，提供对话式交互接口
"""

import os
import json
from typing import Optional, Tuple, Dict, List
from pdf_compressor import PDFCompressor
from batch_compressor import BatchPDFCompressor


class PDFCompressSkill:
    """PDF 压缩 Skill 主类"""

    def __init__(self):
        """初始化 Skill"""
        self.compressor = PDFCompressor()
        self.batch_compressor = BatchPDFCompressor(max_workers=4)

        # 默认参数
        self.default_image_quality = 50  # 平衡模式
        self.default_method = "pymupdf"  # 推荐方法
        self.default_workers = 4  # 平衡并发数

    def compress_single(self, input_path: str, output_path: Optional[str] = None,
                       method: Optional[str] = None, image_quality: Optional[int] = None) -> Dict:
        """
        压缩单个 PDF 文件

        Args:
            input_path: 输入文件路径
            output_path: 输出路径（可选，默认同目录加_compressed 后缀）
            method: 压缩方法（可选，默认 pymupdf）
            image_quality: 图像质量 1-100（可选，默认 50）

        Returns:
            dict: 压缩结果信息
        """
        # 使用默认参数
        if method is None:
            method = self.default_method
        if image_quality is None:
            image_quality = self.default_image_quality

        # 生成输出路径
        if output_path is None:
            dir_name, base_name = os.path.split(input_path)
            name, ext = os.path.splitext(base_name)
            output_path = os.path.join(dir_name, f"{name}_compressed{ext}")

        # 执行压缩
        success, info = self.compressor.compress_pdf(
            input_path, output_path, method, image_quality=image_quality
        )

        # 构建结果
        result = {
            "success": success,
            "input_path": os.path.abspath(input_path),
            "output_path": os.path.abspath(output_path),
            "method": method,
            "image_quality": image_quality,
        }

        if success:
            result.update(info)
            result["message"] = f"压缩成功：{info['original_size_formatted']} -> {info['compressed_size_formatted']} ({info['compression_ratio']:.1f}% 压缩)"
        else:
            result["error"] = info.get("error", "未知错误")
            result["message"] = f"压缩失败：{result['error']}"

        return result

    def compress_batch(self, input_paths: List[str], output_dir: Optional[str] = None,
                      method: Optional[str] = None, image_quality: Optional[int] = None,
                      workers: Optional[int] = None, recursive: bool = True) -> Dict:
        """
        批量压缩 PDF 文件（使用并发处理）

        Args:
            input_paths: 输入路径列表（可以是文件或目录）
            output_dir: 输出目录（可选，默认同目录）
            method: 压缩方法（可选，默认 pymupdf）
            image_quality: 图像质量 1-100（可选，默认 50）
            workers: 并发线程数（可选，默认 4）
            recursive: 是否递归搜索子目录

        Returns:
            dict: 批量压缩结果
        """
        # 使用默认参数
        if method is None:
            method = self.default_method
        if image_quality is None:
            image_quality = self.default_image_quality
        if workers is None:
            workers = self.default_workers

        # 收集所有 PDF 文件
        pdf_files = []
        batch = BatchPDFCompressor(max_workers=workers)

        for input_path in input_paths:
            if os.path.isdir(input_path):
                found = batch.find_pdf_files(input_path, recursive=recursive)
                pdf_files.extend(found)
            elif os.path.isfile(input_path) and input_path.lower().endswith('.pdf'):
                pdf_files.append(input_path)

        # 去重
        pdf_files = list(set(pdf_files))

        if not pdf_files:
            return {
                "success": False,
                "error": "未找到任何 PDF 文件",
                "results": []
            }

        # 使用批量压缩器进行并发处理
        results = batch.batch_compress(
            pdf_files, output_dir, method,
            image_quality=image_quality
        )

        # 统计摘要
        successful = sum(1 for r in results if r.get("success"))
        failed = len(results) - successful
        total_original = sum(r.get("original_size", 0) for r in results if r.get("success"))
        total_compressed = sum(r.get("compressed_size", 0) for r in results if r.get("success"))

        return {
            "success": True,
            "total_files": len(results),
            "successful": successful,
            "failed": failed,
            "total_original_size": total_original,
            "total_compressed_size": total_compressed,
            "overall_ratio": (1 - total_compressed / total_original * 100) if total_original > 0 else 0,
            "results": results
        }

    def interactive_compress(self, user_input: str) -> str:
        """
        交互式压缩入口 - 解析用户自然语言输入

        Args:
            user_input: 用户输入

        Returns:
            str: 压缩结果消息
        """
        # 简单的意图解析
        if any(kw in user_input.lower() for kw in ["batch", "批量", "multiple", "多个"]):
            return self._handle_batch_request(user_input)
        else:
            return self._handle_single_request(user_input)

    def _handle_single_request(self, user_input: str) -> str:
        """处理单文件压缩请求"""
        # 尝试从输入中提取文件路径
        # 这里可以扩展更复杂的 NLP 解析
        parts = user_input.split()
        pdf_files = [p for p in parts if p.lower().endswith('.pdf')]

        if not pdf_files:
            return "请提供 PDF 文件路径，例如：pdf-compress /path/to/file.pdf"

        input_path = pdf_files[0]

        if not os.path.exists(input_path):
            return f"文件不存在：{input_path}"

        result = self.compress_single(input_path)
        return result.get("message", "压缩完成")

    def _handle_batch_request(self, user_input: str) -> str:
        """处理批量压缩请求"""
        # 尝试从输入中提取目录或文件路径
        parts = user_input.split()
        paths = [p for p in parts if os.path.exists(p)]

        if not paths:
            return "请提供包含 PDF 文件的目录路径或文件列表"

        result = self.compress_batch(paths)

        if result.get("success"):
            msg = f"批量压缩完成：{result['successful']}/{result['total_files']} 成功\n"
            msg += f"原始总大小：{self._format_size(result['total_original_size'])}\n"
            msg += f"压缩后大小：{self._format_size(result['total_compressed_size'])}\n"
            msg += f"整体压缩比例：{result['overall_ratio']:.1f}%"
            return msg
        else:
            return result.get("error", "批量压缩失败")

    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f}{unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f}TB"

    def to_json(self, result: Dict) -> str:
        """将结果转换为 JSON 字符串"""
        return json.dumps(result, ensure_ascii=False, indent=2)


# Skill 入口函数
def skill_entry(user_input: str = "", action: str = "compress", **kwargs) -> str:
    """
    Skill 入口函数

    Args:
        user_input: 用户自然语言输入
        action: 动作类型 ("compress", "batch", "help")
        **kwargs: 其他参数

    Returns:
        str: 结果消息
    """
    skill = PDFCompressSkill()

    if action == "help":
        return """
PDF 压缩 Skill 使用方法:

1. 单文件压缩:
   pdf-compress /path/to/file.pdf

2. 批量压缩:
   pdf-compress --batch /path/to/directory

3. 指定参数:
   pdf-compress /path/to/file.pdf --quality 30 --method pymupdf

参数说明:
- --quality: 图像质量 1-100 (默认 50)
- --method: 压缩方法 pymupdf/pypdf2 (默认 pymupdf)
- --workers: 并发数 1-8 (默认 4)
- --output: 输出目录
"""

    if action in ["batch", "compress"]:
        return skill.interactive_compress(user_input)

    return "未知动作，使用 --help 查看使用方法"


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2 or "--help" in sys.argv or "-h" in sys.argv:
        print(skill_entry(action="help"))
        sys.exit(0)

    # 解析命令行参数
    user_input = " ".join(sys.argv[1:])
    result = skill_entry(user_input=user_input)
    print(result)
