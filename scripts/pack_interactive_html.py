#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
互动网页打包工具
将 .ggb 文件 + 原题图片 + 元数据(答案/提问/难度)打包为单文件互动 HTML 课件。

网页特性:
  - GeoGebra 引擎通过官方 CDN (deployggb.js) 在线加载, 带进度提示
  - .ggb 以 base64 内嵌, 双击 HTML 即可使用
  - 原题图片内嵌, 方便对照 OCR 是否有出入
  - 答案默认隐藏, 点击显示
  - 苏格拉底式引导提问, 逐问展开
  - 三维度五星难度评分
  - 明/暗双主题, 一键切换
  - 最多支持 MAX_PROBLEMS 道题, 标签按钮切换

使用方法:
    # 单题
    python pack_interactive_html.py output.html \
        --problem problem.ggb meta.json photo.jpg

    # 多题(最多3道)
    python pack_interactive_html.py output.html \
        --problem p1.ggb m1.json photo1.jpg \
        --problem p2.ggb m2.json photo2.jpg \
        --problem p3.ggb m3.json

    # 不带原图(图片参数可省略)
    python pack_interactive_html.py output.html --problem p1.ggb m1.json

    # 自定义页面标题
    python pack_interactive_html.py output.html --title "第12周错题集" \
        --problem p1.ggb m1.json photo1.jpg

元数据 meta.json 格式(所有字段可选):
    {
      "tab_title": "第1题",                  // 标签按钮文字(多题时建议提供)
      "title": "菱形最短路径问题",           // 页面大标题
      "problem_text": "OCR 识别的题目原文…",
      "difficulty": {
        "knowledge":    {"stars": 4, "reason": "涉及菱形性质与轴对称"},
        "comprehension":{"stars": 3, "reason": "动点表述需转化"},
        "synthesis":    {"stars": 5, "reason": "将军饮马模型综合运用"}
      },
      "answer": "解：……\n最小值为 8。",
      "socratic": [
        {"question": "BM 的长度会随着 M 的移动怎么变？", "hint": "B 和 D 关于 AC 什么关系？"},
        {"question": "能不能把 BM 转化成另一条线段？"}
      ]
    }

依赖: Python 3.6+ 标准库; 若安装了 Pillow 则自动压缩大图。
"""

import argparse
import base64
import json
import os
import sys

MAX_PROBLEMS = 3

# 模板与本脚本的相对位置: ../templates/interactive.html
TEMPLATE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, 'templates', 'interactive.html'
)


def read_ggb_base64(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode('ascii')


def load_meta(path):
    with open(path, 'r', encoding='utf-8') as f:
        meta = json.load(f)
    if not isinstance(meta, dict):
        raise ValueError('元数据必须是 JSON 对象: %s' % path)
    return meta


def process_image(path):
    """返回 {"data": base64, "mime": str}; 优先用 Pillow 压缩, 否则原样嵌入。"""
    try:
        import image_utils  # 同目录脚本
        return image_utils.image_to_base64(path)
    except Exception:
        pass
    # 兜底: 原样嵌入
    mime = 'image/jpeg'
    lower = path.lower()
    if lower.endswith('.png'):
        mime = 'image/png'
    elif lower.endswith('.gif'):
        mime = 'image/gif'
    elif lower.endswith('.webp'):
        mime = 'image/webp'
    with open(path, 'rb') as f:
        data = base64.b64encode(f.read()).decode('ascii')
    size_kb = len(data) * 3 // 4 // 1024
    if size_kb > 800:
        print('[WARN] 图片较大 (~%dKB), 网页体积会偏大; 安装 Pillow 可自动压缩: %s'
              % (size_kb, path), file=sys.stderr)
    return {'data': data, 'mime': mime}


def build_problem(spec):
    """spec = (ggb_path, meta_path) 或 (ggb_path, meta_path, image_path)"""
    ggb_path, meta_path = spec[0], spec[1]
    image_path = spec[2] if len(spec) > 2 else None

    for p in [ggb_path, meta_path] + ([image_path] if image_path else []):
        if not os.path.isfile(p):
            raise FileNotFoundError('文件不存在: %s' % p)

    meta = load_meta(meta_path)
    problem = {
        'tab_title': meta.get('tab_title') or '',
        'title': meta.get('title') or '',
        'problem_text': meta.get('problem_text') or '',
        'difficulty': meta.get('difficulty'),
        'answer': meta.get('answer') or '',
        'socratic': meta.get('socratic') or [],
        'ggbBase64': read_ggb_base64(ggb_path),
    }
    # 校验 socratic 结构
    for i, q in enumerate(problem['socratic']):
        if not isinstance(q, dict) or not q.get('question'):
            raise ValueError('socratic 第 %d 项缺少 question 字段: %s' % (i + 1, meta_path))
    if image_path:
        problem['image'] = process_image(image_path)
    return problem


def render_html(problems, page_title):
    with open(TEMPLATE_PATH, 'r', encoding='utf-8') as f:
        template = f.read()

    payload = json.dumps(problems, ensure_ascii=False)
    # 防止 JSON 中的 "</script>" 提前闭合脚本标签
    payload = payload.replace('</', '<\\/')

    html = template.replace('__PROBLEMS_JSON__', payload)
    html = html.replace('__PAGE_TITLE__', page_title)
    if '__PROBLEMS_JSON__' in html:
        raise RuntimeError('模板占位符替换失败')
    return html


def main():
    parser = argparse.ArgumentParser(
        description='将 .ggb + 原图 + 元数据打包为单文件互动 HTML 课件',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s output.html --problem p1.ggb m1.json photo1.jpg
  %(prog)s output.html --problem p1.ggb m1.json --problem p2.ggb m2.json p2.jpg
  %(prog)s output.html --title "错题集" --problem p1.ggb m1.json
        """
    )
    parser.add_argument('output', help='输出 HTML 文件路径')
    parser.add_argument(
        '--problem', action='append', nargs='+', required=True,
        metavar=('GGB', 'META'),
        help='一组题目: ggb文件 meta.json [原题图片]; 可重复多次(最多 %d 题)' % MAX_PROBLEMS
    )
    parser.add_argument('--title', default='数学互动课件', help='页面标题')

    args = parser.parse_args()

    if len(args.problem) > MAX_PROBLEMS:
        print('[ERROR] 单个网页最多 %d 道题(收到 %d 道), 请分批生成。'
              % (MAX_PROBLEMS, len(args.problem)), file=sys.stderr)
        sys.exit(1)

    problems = []
    for spec in args.problem:
        if len(spec) not in (2, 3):
            print('[ERROR] --problem 需要 2~3 个参数: ggb meta.json [图片], 收到: %s'
                  % spec, file=sys.stderr)
            sys.exit(1)
        problems.append(build_problem(spec))
        print('[OK] 已载入题目: %s' % spec[0])

    page_title = args.title
    if len(problems) == 1 and problems[0].get('title'):
        page_title = problems[0]['title']

    html = render_html(problems, page_title)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(html)

    size_kb = os.path.getsize(args.output) // 1024
    print('[OK] 已生成互动网页: %s (%dKB, %d 道题)' % (args.output, size_kb, len(problems)))


if __name__ == '__main__':
    main()
