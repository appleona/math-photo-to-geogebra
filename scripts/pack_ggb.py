#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
极简 GeoGebra 打包工具
将 XML 内容打包为 .ggb 文件

使用方法:
    # 方式1: 从文件读取
    python pack_ggb.py output.ggb < input.xml
    
    # 方式2: 通过管道
    echo '<xml...>' | python pack_ggb.py output.ggb
    
    # 方式3: 使用 -i 参数
    python pack_ggb.py output.ggb -i input.xml
"""

import argparse
import re
import sys
import zipfile

# XML <lineStyle type="..."> 存储的是内部编码，不是 SetLineStyle 的菜单编号！
# 内部编码：0=实线, 10=短虚线, 15=长虚线, 20=点线, 30=点划线
# 菜单编号 1/2/3/4 若原样写进 XML 会被当成实线！这里自动换算兜底。
LEGACY_MENU_TO_XML = {'1': '15', '2': '10', '3': '20', '4': '30'}
VALID_XML_TYPES = {'0', '10', '15', '20', '30'}


def normalize_line_styles(xml_text: str) -> str:
    """把误写为菜单编号(1/2/3/4)的 lineStyle type 自动换算为 XML 内部编码。"""
    fixed_count = [0]

    def repl(m):
        tag = m.group(0)
        tm = re.search(r'\btype="([^"]+)"', tag)
        if tm and tm.group(1) in LEGACY_MENU_TO_XML:
            fixed_count[0] += 1
            new_type = LEGACY_MENU_TO_XML[tm.group(1)]
            return tag[:tm.start(1)] + new_type + tag[tm.end(1):]
        return tag

    out = re.sub(r'<lineStyle\b[^>]*>', repl, xml_text)
    if fixed_count[0]:
        print(f'[INFO] 已自动换算 {fixed_count[0]} 处误用的线型菜单编号（1->15 长虚线等）')
    return out


def pack_ggb(xml_content: str, output_path: str):
    """将 XML 内容打包为 .ggb 文件（自动修正线型编码）"""
    xml_content = normalize_line_styles(xml_content)
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('geogebra.xml', xml_content.encode('utf-8'))
    print(f"[OK] 已生成: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='将 GeoGebra XML 打包为 .ggb 文件',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s output.ggb < input.xml
  echo '<xml...>' | %(prog)s output.ggb
  %(prog)s output.ggb -i input.xml
        """
    )
    parser.add_argument('output', help='输出 .ggb 文件路径')
    parser.add_argument('-i', '--input', help='输入 XML 文件路径（默认从 stdin 读取）')
    
    args = parser.parse_args()
    
    # 读取 XML 内容
    if args.input:
        with open(args.input, 'r', encoding='utf-8') as f:
            xml_content = f.read()
    else:
        xml_content = sys.stdin.read()
    
    # 打包
    pack_ggb(xml_content, args.output)


if __name__ == '__main__':
    main()
