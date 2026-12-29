#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GeoGebra 文件静态校验工具
在打包交付前对 .ggb / .xml 做自动检查，拦截几类高频建模错误。

检查项:
  [ERROR] 钉死的动点: Point(路径, 数值参数) 会把点固定在参数位置，不可拖动。
          可拖动用 Point(路径) 单输入 + element 里给 <coords> 定初始位置；
          滑块驱动用 Point(路径, 滑块变量)。
  [ERROR] 引用了未定义的标签。
  [ERROR] 标签重复定义。
  [WARN]  Intersect 只声明 1 个输出: 与圆/线求交常产生 2 个交点，
          GeoGebra 会自动改名为 F_1/F_2 并让你声明的标签失效。
          要么显式声明全部输出，要么改用 Dilate 等确定性构造。
  [WARN]  可拖动的自由点: 带 <coords> 且不由命令生成的点可被用户拖动，
          若它是题目给定的基形顶点，请加 <fixed val="true"/>。
  [WARN]  前向引用: 输入引用了后面才定义的标签。
  [INFO]  动点清单与固定点清单，供人工核对是否符合题目意图。
  [WARN]  五色线型规范不符: 实线须黑(原题)/蓝(补全)，虚线须绿(辅助,0,150,0,type=15)/黄(轨迹,230,170,0,type=15)，动点须红(220,20,20)，禁止省略 objColor。

用法:
    python validate_ggb.py file.ggb
    python validate_ggb.py file.xml
退出码: 有 ERROR 为 1, 否则 0。
"""

import re
import sys
import zipfile
import xml.etree.ElementTree as ET

IDENT_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')


def load_xml(path):
    if path.lower().endswith('.ggb'):
        with zipfile.ZipFile(path) as zf:
            if 'geogebra.xml' not in zf.namelist():
                raise ValueError('%s 不是合法的 .ggb（缺少 geogebra.xml）' % path)
            return zf.read('geogebra.xml').decode('utf-8')
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def is_literal(token):
    """判断 input 值是否为字面量/表达式而非标签引用。"""
    t = token.strip()
    if not t:
        return True
    if t[0] in '"&(-0123456789.':   # 字符串、转义串、括号坐标、数字、负数
        return True
    if not IDENT_RE.match(t):       # 含运算符/空格的表达式
        return True
    return False


def main():
    if len(sys.argv) != 2:
        print('用法: python validate_ggb.py <file.ggb|file.xml>')
        sys.exit(2)
    path = sys.argv[1]

    try:
        xml_text = load_xml(path)
    except Exception as e:
        print('[ERROR] 读取失败: %s' % e)
        sys.exit(1)

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        print('[ERROR] XML 解析失败: %s' % e)
        sys.exit(1)

    construction = root.find('construction')
    if construction is None:
        print('[ERROR] 缺少 <construction> 节点')
        sys.exit(1)

    errors, warnings, infos = [], [], []
    defined = set()          # 已定义标签（按文档顺序）
    all_labels = set()       # 全文档出现过的输出/元素标签（用于区分"未定义"与"前向引用"）
    movers = []              # 路径约束动点
    mover_set = set()        # movers 集合（供颜色检查用）
    sliders = []             # 滑块
    fixed_free_points = []   # 固定的自由点
    free_points = []         # 未固定的自由点
    style_issues = []        # 五色线型规范问题
    seg_endpoints = {}       # label -> [输入端点标签]（判断试误连线）

    # 先收集全文档标签
    for node in construction.iter():
        if node.tag in ('command', 'expression'):
            for ch in node.iter('output'):
                for k, v in ch.attrib.items():
                    if k.startswith('a'):
                        all_labels.add(v)
            if node.tag == 'expression' and node.get('label'):
                all_labels.add(node.get('label'))
        elif node.tag == 'element' and node.get('label'):
            all_labels.add(node.get('label'))

    # 再按文档顺序校验
    for node in construction:
        if node.tag == 'command':
            name = node.get('name', '')
            # input/output 可能是单元素多属性，也可能是多个元素，全部合并
            in_attrs, out_attrs = {}, {}
            for ch in node:
                if ch.tag == 'input':
                    in_attrs.update(ch.attrib)
                elif ch.tag == 'output':
                    out_attrs.update(ch.attrib)
            inputs = [v for k, v in sorted(in_attrs.items())]
            outputs = [v for k, v in sorted(out_attrs.items())]

            # 引用检查
            for tok in inputs:
                if is_literal(tok):
                    continue
                if tok not in defined:
                    if tok in all_labels:
                        warnings.append('命令 %s 的输入 "%s" 是前向引用（后面才定义）' % (name, tok))
                    else:
                        errors.append('命令 %s 引用了未定义的标签 "%s"' % (name, tok))

            # Point 命令专项检查
            if name == 'Point':
                if len(inputs) >= 2:
                    second = inputs[1]
                    if re.match(r'^-?\d+(\.\d+)?$', second.strip()):
                        errors.append(
                            'Point(%s, %s) 会把点钉死在参数位置，不可拖动！'
                            '可拖动动点用 Point(%s) 单输入 + element 里写 <coords> 定初始位置'
                            % (inputs[0], second, inputs[0]))
                    elif second in defined or second in all_labels:
                        infos.append('点 %s 由滑块/数值 %s 驱动（不可手拖，拖滑块）'
                                     % (outputs[0] if outputs else '?', second))
                elif outputs:
                    movers.append(outputs[0])
                    mover_set.add(outputs[0])

            # Intersect 单输出检查
            if name == 'Intersect' and len(outputs) < 2:
                warnings.append(
                    'Intersect(%s) 只声明了 1 个输出 %s：若产生多个交点，GeoGebra 会自动改名'
                    '（如 F_1/F_2）导致后续引用失效。请显式声明全部输出，或改用 Dilate 等确定性构造'
                    % (', '.join(inputs), outputs))

            if name in ('Segment', 'Line', 'Ray') and len(inputs) >= 2 and outputs:
                seg_endpoints[outputs[0]] = [i for i in inputs[:2] if not is_literal(i)]

            for o in outputs:
                if o in defined:
                    errors.append('标签 "%s" 重复定义' % o)
                defined.add(o)

        elif node.tag == 'expression':
            label = node.get('label')
            if label:
                if label in defined:
                    errors.append('标签 "%s" 重复定义' % label)
                defined.add(label)

        elif node.tag == 'element':
            label = node.get('label')
            etype = node.get('type', '')
            if etype == 'point' and node.find('coords') is not None:
                if label not in defined:
                    # 无命令来源、自带坐标 → 自由点
                    if node.find('fixed') is not None and node.find('fixed').get('val') == 'true':
                        fixed_free_points.append(label)
                    else:
                        free_points.append(label)
                    defined.add(label)
            if etype == 'numeric' and node.find('slider') is not None:
                sliders.append(label)

            # ── 五色线型规范检查（只查可见对象；隐藏辅助路径不查） ──
            show = node.find('show')
            if show is not None and show.get('object') == 'false':
                continue
            col = node.find('objColor')
            ls = node.find('lineStyle')
            rgb = (int(col.get('r', -1)), int(col.get('g', -1)), int(col.get('b', -1))) if col is not None else None
            ltype = ls.get('type', '0') if ls is not None else None
            if ltype is not None and ltype not in ('0', '10', '15', '20', '30'):
                errors.append('%s: <lineStyle type="%s"> 是非法 XML 编码，会被当实线！长虚线请写 type="15"（实线=0, 短虚线=10, 长虚线=15, 点线=20, 点划线=30）' % (label, ltype))

            if etype in ('segment', 'line', 'ray', 'vector'):
                if rgb is None or ltype is None:
                    style_issues.append('%s(缺 objColor 或 lineStyle，禁止用默认色)' % label)
                elif ltype == '0' and rgb not in ((0, 0, 0), (0, 0, 255)):
                    if not (rgb == (220, 20, 20) and any(ep in mover_set for ep in seg_endpoints.get(label, []))):
                        style_issues.append('%s(实线须原题黑(0,0,0)或补全蓝(0,0,255)；仅连接动点的试误连线可用红(220,20,20)，当前%r)' % (label, rgb))
                elif ltype != '0':
                    if rgb not in ((0, 150, 0), (230, 170, 0)):
                        style_issues.append('%s(虚线须辅助绿(0,150,0)或轨迹黄(230,170,0)，当前%r)' % (label, rgb))
                    elif ltype != '15':
                        style_issues.append('%s(虚线须统一长虚线 type="15")' % label)
            elif etype in ('conic', 'conicPart'):
                if rgb is None or ltype is None:
                    style_issues.append('%s(圆/圆锥曲线缺 objColor 或 lineStyle)' % label)
                elif not ((ltype == '0' and rgb == (0, 0, 0)) or (ltype != '0' and rgb == (230, 170, 0))):
                    style_issues.append('%s(圆须原题黑实线或轨迹黄虚线，当前%r/type=%s)' % (label, rgb, ltype))
            elif etype == 'point':
                if rgb is None:
                    style_issues.append('%s(点缺 objColor)' % label)
                elif label in mover_set and rgb != (220, 20, 20):
                    style_issues.append('%s(动点必须为红色(220,20,20)，当前%r)' % (label, rgb))
                elif label not in mover_set and rgb not in ((0, 0, 0), (0, 150, 0), (0, 0, 255), (220, 20, 20)):
                    style_issues.append('%s(点颜色须黑/绿/蓝/红规范色，当前%r)' % (label, rgb))

    # 动点交叉核对：Point(path) 的 path 必须是有界路径
    print('===== 校验结果: %s =====' % path)
    if movers:
        infos.append('可拖动动点: %s（确认它们正是题目要求的动点）' % ', '.join(movers))
    if sliders:
        infos.append('滑块: %s' % ', '.join(sliders))
    if free_points:
        warnings.append(
            '自由点 %s 可被用户拖动。若它们是题目给定的基形顶点，'
            '请在 element 中加 <fixed val="true"/>' % ', '.join(free_points))
    if fixed_free_points:
        infos.append('已固定的基点: %s' % ', '.join(fixed_free_points))
    if not movers and not sliders:
        warnings.append('全文没有可拖动动点也没有滑块——若题目是动态探究题，这通常意味着建模有误')
    if style_issues:
        warnings.append(
            '五色线型规范（原题黑实线/补全蓝实线/辅助绿虚线(0,150,0)/轨迹黄虚线(230,170,0)/动点滑块红(220,20,20)）不符合：\n      '
            + '\n      '.join(style_issues))

    for m in infos:
        print('[INFO] %s' % m)
    for m in warnings:
        print('[WARN] %s' % m)
    for m in errors:
        print('[ERROR] %s' % m)
    print('汇总: %d 错误, %d 警告, %d 提示' % (len(errors), len(warnings), len(infos)))
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
