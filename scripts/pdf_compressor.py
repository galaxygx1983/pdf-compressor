#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF文件压缩工具
支持通过图像质量调整和内容优化来减小PDF文件大小
"""

import os
import sys
import io
from typing import Optional, Tuple
import PyPDF2
from PIL import Image
import fitz  # PyMuPDF


class PDFCompressor:
    """PDF压缩器类"""
    
    def __init__(self):
        """初始化PDF压缩器"""
        self.supported_formats = ['.pdf']
    
    def compress_pdf_pypdf2(self, input_path: str, output_path: str, 
                           compression_level: int = 1) -> bool:
        """
        使用PyPDF2压缩PDF文件
        
        Args:
            input_path: 输入PDF文件路径
            output_path: 输出PDF文件路径
            compression_level: 压缩级别 (1-9, 数字越大压缩越强)
            
        Returns:
            bool: 压缩是否成功
        """
        try:
            with open(input_path, 'rb') as input_file:
                pdf_reader = PyPDF2.PdfReader(input_file)
                pdf_writer = PyPDF2.PdfWriter()
                
                # 复制所有页面
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    
                    # 压缩页面内容
                    if hasattr(page, 'compress_content_streams'):
                        page.compress_content_streams()
                    
                    pdf_writer.add_page(page)
                
                # 写入压缩后的PDF
                with open(output_path, 'wb') as output_file:
                    pdf_writer.write(output_file)
                    
            return True
            
        except Exception as e:
            print(f"PyPDF2压缩失败: {str(e)}")
            return False
    
    def compress_pdf_pymupdf(self, input_path: str, output_path: str, 
                            image_quality: int = 50) -> bool:
        """
        使用PyMuPDF压缩PDF文件（更强的压缩能力）
        
        Args:
            input_path: 输入PDF文件路径
            output_path: 输出PDF文件路径
            image_quality: 图像质量 (1-100, 数字越小压缩越强)
            
        Returns:
            bool: 压缩是否成功
        """
        try:
            # 打开PDF文档
            doc = fitz.open(input_path)
            
            # 确保图像质量在合理范围内
            image_quality = max(10, min(100, image_quality))  # 限制在10-100之间
            
            # 处理每一页
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # 获取页面的图像列表
                image_list = page.get_images(full=True)
                
                # 如果页面没有图像，跳过
                if not image_list:
                    continue
                
                # 压缩页面中的图像
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        
                        # 提取图像数据
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]
                        
                        # 只处理常见的图像格式
                        if image_ext.lower() not in ["png", "jpg", "jpeg", "tiff", "bmp"]:
                            continue
                        
                        # 使用PIL处理图像
                        try:
                            image = Image.open(io.BytesIO(image_bytes))
                            
                            # 获取原始图像信息
                            original_width, original_height = image.size
                            
                            # 如果图像太小，不进行压缩
                            if original_width < 100 or original_height < 100:
                                continue
                            
                            # 转换颜色模式
                            if image.mode in ("RGBA", "LA"):
                                # 创建白色背景
                                background = Image.new("RGB", image.size, (255, 255, 255))
                                if image.mode == "RGBA":
                                    background.paste(image, mask=image.split()[-1])
                                else:
                                    background.paste(image, mask=image.split()[-1])
                                image = background
                            elif image.mode == "P":
                                image = image.convert("RGB")
                            elif image.mode not in ("RGB", "L"):
                                image = image.convert("RGB")
                            
                            # 压缩图像
                            output_buffer = io.BytesIO()
                            
                            # 根据质量调整保存参数
                            if image_quality < 30:
                                # 低质量：额外降低分辨率
                                new_width = int(original_width * 0.8)
                                new_height = int(original_height * 0.8)
                                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                            
                            # 保存压缩后的图像
                            save_quality = max(image_quality, 15)  # 最低质量不低于15
                            image.save(output_buffer, format="JPEG", 
                                     quality=save_quality, optimize=True, progressive=True)
                            
                            compressed_image_bytes = output_buffer.getvalue()
                            
                            # 检查压缩后的图像是否有效
                            if len(compressed_image_bytes) > 0:
                                # 替换原始图像
                                doc.update_stream(xref, compressed_image_bytes)
                            
                        except Exception as img_error:
                            print(f"处理图像时出错 (页面 {page_num + 1}, 图像 {img_index + 1}): {str(img_error)}")
                            continue
                            
                    except Exception as extract_error:
                        print(f"提取图像时出错 (页面 {page_num + 1}, 图像 {img_index + 1}): {str(extract_error)}")
                        continue
            
            # 保存压缩后的PDF，使用更保守的参数
            save_options = {
                "garbage": 4,      # 清理未使用的对象
                "deflate": True,   # 启用deflate压缩
                "clean": True,     # 清理和优化
                "ascii": False,    # 保持二进制格式
                "expand": 0,       # 不展开内容流
                "linear": False,   # 不线性化
                "pretty": False,   # 不美化输出
                "encryption": fitz.PDF_ENCRYPT_NONE  # 不加密
            }
            
            doc.save(output_path, **save_options)
            doc.close()
            
            return True
            
        except Exception as e:
            print(f"PyMuPDF压缩失败: {str(e)}")
            return False
    
    def compress_pdf_pymupdf_safe(self, input_path: str, output_path: str, 
                                 image_quality: int = 50) -> bool:
        """
        使用PyMuPDF的安全压缩方法（避免黑页问题）
        
        Args:
            input_path: 输入PDF文件路径
            output_path: 输出PDF文件路径
            image_quality: 图像质量 (1-100, 数字越小压缩越强)
            
        Returns:
            bool: 压缩是否成功
        """
        try:
            # 打开PDF文档
            doc = fitz.open(input_path)
            
            # 创建新的PDF文档
            new_doc = fitz.open()
            
            # 确保图像质量在合理范围内
            image_quality = max(10, min(100, image_quality))
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                rect = page.rect
                
                # 根据质量级别调整渲染参数
                if image_quality <= 30:
                    # 低质量：使用较低分辨率
                    matrix = fitz.Matrix(1.0, 1.0)
                    jpg_quality = max(image_quality, 15)
                elif image_quality <= 60:
                    # 中等质量：使用标准分辨率
                    matrix = fitz.Matrix(1.2, 1.2)
                    jpg_quality = image_quality
                else:
                    # 高质量：使用较高分辨率
                    matrix = fitz.Matrix(1.5, 1.5)
                    jpg_quality = image_quality
                
                # 渲染页面为图像
                pix = page.get_pixmap(matrix=matrix)
                
                # 转换为JPEG格式
                img_data = pix.tobytes("jpeg", jpg_quality=jpg_quality)
                
                # 创建新页面
                new_page = new_doc.new_page(width=rect.width, height=rect.height)
                
                # 插入压缩后的图像
                img_rect = fitz.Rect(0, 0, rect.width, rect.height)
                new_page.insert_image(img_rect, stream=img_data)
            
            # 保存文档
            new_doc.save(output_path, garbage=4, deflate=True, clean=True)
            new_doc.close()
            doc.close()
            
            return True
            
        except Exception as e:
            print(f"PyMuPDF安全压缩失败: {str(e)}")
            return False
    
    def get_file_size(self, file_path: str) -> int:
        """
        获取文件大小（字节）
        
        Args:
            file_path: 文件路径
            
        Returns:
            int: 文件大小
        """
        return os.path.getsize(file_path)
    
    def format_file_size(self, size_bytes: int) -> str:
        """
        格式化文件大小显示
        
        Args:
            size_bytes: 文件大小（字节）
            
        Returns:
            str: 格式化后的文件大小
        """
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.2f}{size_names[i]}"
    
    def compress_pdf(self, input_path: str, output_path: str, 
                    method: str = "pymupdf", **kwargs) -> Tuple[bool, dict]:
        """
        压缩PDF文件的主要方法
        
        Args:
            input_path: 输入PDF文件路径
            output_path: 输出PDF文件路径
            method: 压缩方法 ("pypdf2" 或 "pymupdf")
            **kwargs: 其他参数
            
        Returns:
            Tuple[bool, dict]: (是否成功, 压缩信息)
        """
        # 检查输入文件是否存在
        if not os.path.exists(input_path):
            return False, {"error": "输入文件不存在"}
        
        # 检查文件格式
        if not input_path.lower().endswith('.pdf'):
            return False, {"error": "不支持的文件格式，仅支持PDF文件"}
        
        # 获取原始文件大小
        original_size = self.get_file_size(input_path)
        
        # 根据方法选择压缩函数
        if method == "pypdf2":
            compression_level = kwargs.get('compression_level', 1)
            success = self.compress_pdf_pypdf2(input_path, output_path, compression_level)
        elif method == "pymupdf":
            image_quality = kwargs.get('image_quality', 50)
            # 暂时所有PyMuPDF压缩都使用安全模式，避免黑页问题
            print(f"使用安全压缩模式 (质量: {image_quality}%)...")
            success = self.compress_pdf_pymupdf_safe(input_path, output_path, image_quality)
        else:
            return False, {"error": "不支持的压缩方法"}
        
        if not success:
            return False, {"error": "压缩过程中发生错误"}
        
        # 获取压缩后文件大小
        compressed_size = self.get_file_size(output_path)
        
        # 计算压缩比例
        compression_ratio = (1 - compressed_size / original_size) * 100
        
        compression_info = {
            "original_size": original_size,
            "compressed_size": compressed_size,
            "original_size_formatted": self.format_file_size(original_size),
            "compressed_size_formatted": self.format_file_size(compressed_size),
            "compression_ratio": compression_ratio,
            "method": method
        }
        
        return True, compression_info


def main():
    """主函数 - 命令行接口"""
    if len(sys.argv) < 3:
        print("使用方法: python pdf_compressor.py <输入文件> <输出文件> [方法] [选项]")
        print("方法: pypdf2 或 pymupdf (默认: pymupdf)")
        print("选项:")
        print("  --image-quality <1-100>  图像质量 (仅pymupdf方法, 默认: 50)")
        print("  --compression-level <1-9>  压缩级别 (仅pypdf2方法, 默认: 1)")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    method = sys.argv[3] if len(sys.argv) > 3 else "pymupdf"
    
    # 解析选项
    kwargs = {}
    for i in range(4, len(sys.argv), 2):
        if i + 1 < len(sys.argv):
            option = sys.argv[i]
            value = sys.argv[i + 1]
            
            if option == "--image-quality":
                kwargs['image_quality'] = int(value)
            elif option == "--compression-level":
                kwargs['compression_level'] = int(value)
    
    # 创建压缩器实例
    compressor = PDFCompressor()
    
    print(f"开始压缩PDF文件: {input_file}")
    print(f"使用方法: {method}")
    
    # 执行压缩
    success, info = compressor.compress_pdf(input_file, output_file, method, **kwargs)
    
    if success:
        print(f"压缩成功!")
        print(f"原始大小: {info['original_size_formatted']}")
        print(f"压缩后大小: {info['compressed_size_formatted']}")
        print(f"压缩比例: {info['compression_ratio']:.2f}%")
        print(f"输出文件: {output_file}")
    else:
        print(f"压缩失败: {info.get('error', '未知错误')}")
        sys.exit(1)


if __name__ == "__main__":
    main()