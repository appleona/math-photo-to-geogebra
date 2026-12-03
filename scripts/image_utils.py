#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片处理工具 —— 为互动网页准备原题图片

用途:
  将原题照片压缩到适合嵌入 HTML 的体积(长边 <= MAX_EDGE, JPEG 质量 QUALITY),
  输出 base64, 供 pack_interactive_html.py 嵌入网页。

  注意: 本工具用于嵌入【HTML 网页】, 不是嵌入 .ggb 内部。
        (ggb 内嵌 base64 图片 >10KB 不稳定的老限制不适用于网页。)

依赖:
  - 首选 Pillow (pip install Pillow): 自动缩放 + 转 JPEG, 体积最小
  - 无 Pillow 时: 原样读取转 base64, 仅做大体积警告

命令行用法(调试用):
    python image_utils.py photo.jpg          # 打印压缩后大小和 base64 前缀
"""

import base64
import io
import os
import sys

MAX_EDGE = 1200   # 长边像素上限
QUALITY = 80      # JPEG 质量
MIME_BY_EXT = {
    '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
    '.png': 'image/png', '.gif': 'image/gif', '.webp': 'image/webp',
    '.bmp': 'image/bmp',
}


def _mime_of(path):
    return MIME_BY_EXT.get(os.path.splitext(path.lower())[1], 'image/jpeg')


def image_to_base64(path, max_edge=MAX_EDGE, quality=QUALITY):
    """读取图片, 尽量压缩, 返回 {"data": base64, "mime": str}。"""
    try:
        from PIL import Image
    except ImportError:
        with open(path, 'rb') as f:
            raw = f.read()
        size_kb = len(raw) // 1024
        if size_kb > 800:
            print('[WARN] 未安装 Pillow, 原图 %dKB 将原样嵌入, 网页体积偏大: %s'
                  % (size_kb, path), file=sys.stderr)
        return {'data': base64.b64encode(raw).decode('ascii'), 'mime': _mime_of(path)}

    img = Image.open(path)
    # 手机照片可能带 EXIF 旋转, 转正后再缩放
    try:
        from PIL import ImageOps
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass

    w, h = img.size
    longest = max(w, h)
    if longest > max_edge:
        scale = max_edge / float(longest)
        img = img.resize((max(1, round(w * scale)), max(1, round(h * scale))),
                         Image.LANCZOS)

    # 统一转 JPEG(去透明通道), 体积最小
    if img.mode not in ('RGB', 'L'):
        img = img.convert('RGB')
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=quality, optimize=True)
    data = base64.b64encode(buf.getvalue()).decode('ascii')
    return {'data': data, 'mime': 'image/jpeg'}


def main():
    if len(sys.argv) != 2:
        print('用法: python image_utils.py <图片路径>')
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.isfile(path):
        print('[ERROR] 文件不存在: %s' % path)
        sys.exit(1)
    orig_kb = os.path.getsize(path) // 1024
    result = image_to_base64(path)
    out_kb = len(result['data']) * 3 // 4 // 1024
    print('[OK] %s: %dKB -> ~%dKB (%s), base64 长度 %d'
          % (path, orig_kb, out_kb, result['mime'], len(result['data'])))


if __name__ == '__main__':
    main()
