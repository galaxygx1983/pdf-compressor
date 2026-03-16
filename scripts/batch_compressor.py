#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量PDF压缩工具
支持批量处理多个PDF文件
"""

import os
import sys
import glob
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pdf_compressor import PDFCompressor


class BatchPDFCompressor:
    """批量PDF压缩器类"""
    
    def __init__(self, max_workers=4):
        """
        初始化批量压缩器
        
        Args:
            max_workers: 最大并发线程数
        """
        self.compressor = PDFCompressor()
        self.max_workers = max_workers
    
    def find_pdf_files(self, directory, recursive=True):
        """
        查找目录中的PDF文件
        
        Args:
            directory: 搜索目录
            recursive: 是否递归搜索子目录
            
        Returns:
            list: PDF文件路径列表
        """
        pdf_files = []
        
        if recursive:
            pattern = os.path.join(directory, "**", "*.pdf")
            pdf_files = glob.glob(pattern, recursive=True)
        else:
            pattern = os.path.join(directory, "*.pdf")
            pdf_files = glob.glob(pattern)
        
        return pdf_files
    
    def generate_output_path(self, input_path, output_dir=None, suffix="_compressed"):
        """
        生成输出文件路径
        
        Args:
            input_path: 输入文件路径
            output_dir: 输出目录（如果为None，则使用输入文件所在目录）
            suffix: 文件名后缀
            
        Returns:
            str: 输出文件路径
        """
        input_dir, input_filename = os.path.split(input_path)
        name, ext = os.path.splitext(input_filename)
        
        output_filename = f"{name}{suffix}{ext}"
        
        if output_dir:
            # 确保输出目录存在
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, output_filename)
        else:
            output_path = os.path.join(input_dir, output_filename)
        
        return output_path
    
    def compress_single_file(self, input_path, output_path, method="pymupdf", **kwargs):
        """
        压缩单个文件
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            method: 压缩方法
            **kwargs: 其他参数
            
        Returns:
            dict: 压缩结果信息
        """
        start_time = time.time()
        
        try:
            success, info = self.compressor.compress_pdf(input_path, output_path, method, **kwargs)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            result = {
                "input_path": input_path,
                "output_path": output_path,
                "success": success,
                "processing_time": processing_time,
                **info
            }
            
            return result
            
        except Exception as e:
            end_time = time.time()
            processing_time = end_time - start_time
            
            return {
                "input_path": input_path,
                "output_path": output_path,
                "success": False,
                "error": str(e),
                "processing_time": processing_time
            }
    
    def batch_compress(self, input_files, output_dir=None, method="pymupdf", 
                      progress_callback=None, **kwargs):
        """
        批量压缩PDF文件
        
        Args:
            input_files: 输入文件列表
            output_dir: 输出目录
            method: 压缩方法
            progress_callback: 进度回调函数
            **kwargs: 其他参数
            
        Returns:
            list: 压缩结果列表
        """
        results = []
        total_files = len(input_files)
        
        print(f"开始批量压缩 {total_files} 个PDF文件...")
        print(f"使用方法: {method}")
        print(f"并发线程数: {self.max_workers}")
        print("-" * 60)
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            future_to_file = {}
            for i, input_file in enumerate(input_files):
                output_file = self.generate_output_path(input_file, output_dir)
                future = executor.submit(self.compress_single_file, 
                                       input_file, output_file, method, **kwargs)
                future_to_file[future] = (i + 1, input_file)
            
            # 处理完成的任务
            for future in as_completed(future_to_file):
                file_index, input_file = future_to_file[future]
                result = future.result()
                results.append(result)
                
                # 显示进度
                if result["success"]:
                    print(f"[{file_index}/{total_files}] ✓ {os.path.basename(input_file)} "
                          f"({result.get('compression_ratio', 0):.1f}% 压缩)")
                else:
                    print(f"[{file_index}/{total_files}] ✗ {os.path.basename(input_file)} "
                          f"(失败: {result.get('error', '未知错误')})")
                
                # 调用进度回调
                if progress_callback:
                    progress_callback(file_index, total_files, result)
        
        return results
    
    def print_summary(self, results):
        """
        打印批量压缩结果摘要
        
        Args:
            results: 压缩结果列表
        """
        total_files = len(results)
        successful_files = sum(1 for r in results if r["success"])
        failed_files = total_files - successful_files
        
        total_original_size = sum(r.get("original_size", 0) for r in results if r["success"])
        total_compressed_size = sum(r.get("compressed_size", 0) for r in results if r["success"])
        total_saved = total_original_size - total_compressed_size
        
        overall_compression_ratio = (total_saved / total_original_size * 100) if total_original_size > 0 else 0
        
        total_processing_time = sum(r.get("processing_time", 0) for r in results)
        
        print("\n" + "=" * 60)
        print("批量压缩完成 - 结果摘要")
        print("=" * 60)
        print(f"总文件数: {total_files}")
        print(f"成功压缩: {successful_files}")
        print(f"压缩失败: {failed_files}")
        print(f"成功率: {successful_files/total_files*100:.1f}%")
        print("-" * 60)
        
        if successful_files > 0:
            print(f"原始总大小: {self.compressor.format_file_size(total_original_size)}")
            print(f"压缩后总大小: {self.compressor.format_file_size(total_compressed_size)}")
            print(f"节省空间: {self.compressor.format_file_size(total_saved)}")
            print(f"整体压缩比例: {overall_compression_ratio:.2f}%")
            print("-" * 60)
        
        print(f"总处理时间: {total_processing_time:.2f} 秒")
        print(f"平均每文件: {total_processing_time/total_files:.2f} 秒")
        
        # 显示失败的文件
        if failed_files > 0:
            print("\n失败的文件:")
            for result in results:
                if not result["success"]:
                    print(f"  - {os.path.basename(result['input_path'])}: {result.get('error', '未知错误')}")


def main():
    """主函数 - 命令行接口"""
    if len(sys.argv) < 2:
        print("批量PDF压缩工具")
        print("使用方法:")
        print("  python batch_compressor.py <输入目录> [选项]")
        print("  python batch_compressor.py <文件1> <文件2> ... [选项]")
        print("\n选项:")
        print("  --output-dir <目录>       输出目录")
        print("  --method <方法>           压缩方法 (pymupdf 或 pypdf2, 默认: pymupdf)")
        print("  --image-quality <1-100>   图像质量 (仅pymupdf方法, 默认: 50)")
        print("  --compression-level <1-9> 压缩级别 (仅pypdf2方法, 默认: 1)")
        print("  --workers <数量>          并发线程数 (默认: 4)")
        print("  --recursive               递归搜索子目录 (仅当输入为目录时)")
        sys.exit(1)
    
    # 解析命令行参数
    args = sys.argv[1:]
    input_paths = []
    output_dir = None
    method = "pymupdf"
    workers = 4
    recursive = False
    kwargs = {}
    
    i = 0
    while i < len(args):
        arg = args[i]
        
        if arg == "--output-dir" and i + 1 < len(args):
            output_dir = args[i + 1]
            i += 2
        elif arg == "--method" and i + 1 < len(args):
            method = args[i + 1]
            i += 2
        elif arg == "--image-quality" and i + 1 < len(args):
            kwargs['image_quality'] = int(args[i + 1])
            i += 2
        elif arg == "--compression-level" and i + 1 < len(args):
            kwargs['compression_level'] = int(args[i + 1])
            i += 2
        elif arg == "--workers" and i + 1 < len(args):
            workers = int(args[i + 1])
            i += 2
        elif arg == "--recursive":
            recursive = True
            i += 1
        else:
            input_paths.append(arg)
            i += 1
    
    if not input_paths:
        print("错误: 请指定输入文件或目录")
        sys.exit(1)
    
    # 收集所有PDF文件
    pdf_files = []
    batch_compressor = BatchPDFCompressor(max_workers=workers)
    
    for input_path in input_paths:
        if os.path.isdir(input_path):
            # 目录 - 查找PDF文件
            found_files = batch_compressor.find_pdf_files(input_path, recursive)
            pdf_files.extend(found_files)
        elif os.path.isfile(input_path) and input_path.lower().endswith('.pdf'):
            # 单个PDF文件
            pdf_files.append(input_path)
        else:
            print(f"警告: 跳过无效路径: {input_path}")
    
    if not pdf_files:
        print("错误: 未找到任何PDF文件")
        sys.exit(1)
    
    # 去重
    pdf_files = list(set(pdf_files))
    
    # 执行批量压缩
    results = batch_compressor.batch_compress(pdf_files, output_dir, method, **kwargs)
    
    # 显示结果摘要
    batch_compressor.print_summary(results)


if __name__ == "__main__":
    main()