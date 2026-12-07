---
name: math-photo-to-geogebra
slug: math-photo-to-geogebra
version: "1.4.0"
displayName: 数学错题变互动课件
summary: 拍一道初中数学题，生成可拖动的互动动图课件：引导提问、隐藏答案、难度评分、新课标考点，家长辅导、学生错题重练、老师备课演示都能用
description: 把初中数学题（拍照上传或输入文字）变成可交互的 GeoGebra 动图和单文件互动课件网页：动点可拖动、辅助线虚线显隐、原图对照、答案默认隐藏、苏格拉底式引导提问、三维度五星难度评分、新课标考察点、明暗双主题、最多 3 题一键切换、手机平板自适应。面向初中生错题重练、家长辅导孩子数学作业、老师把题目做成课堂动态演示。当用户上传数学题图片要求转 GeoGebra 图形、做动图/动态演示、生成互动课件或微课、把错题变成可视化讲解时使用。
tags: [数学, 初中数学, 错题, 动图, 互动课件, 几何, 中考数学, 家长辅导, 老师备课, GeoGebra]
homepage: https://github.com/appleona/math-photo-to-geogebra
---

# 数学拍照转 GeoGebra

将数学题图片转换为可交互的 GeoGebra 图形文件(.ggb)，支持题目文本显示和动态演示。

---

## 核心功能

1. **结构化理解** - 从题目文本/图像中提取几何对象、约束条件、已知/未知信息
2. **约束建模** - 使用GeoGebra原生工具构建几何约束关系
3. **OCR文本** - 显示题目文字与关键标注
4. **动态演示** - 滑块控制参数、约束点移动
5. **质量验证** - 多项检查确保约束正确、图形合理

---

## 核心原则

### 原则1：先理解，后建模

生成XML之前，必须先完成**题目结构化理解**。禁止直接凭直觉写坐标！

### 原则2：文本框间距规范

所有文本框之间必须保持足够间距，避免重叠：

| 规范 | 要求 | 示例 |
|------|------|------|
| **行间距** | 相邻文本框y坐标差 >= 1.5个单位 | `y=8` 和 `y=6` 差2单位 |
| **分组间距** | 题目/答案/分析之间 >= 2个单位 | 题目在y=8，答案在y=5 |
| **与图形间距** | 文本与最近图形 >= 1个单位 | 文本y=5，图形顶点y<=4 |
| **边距** | 文本不超出坐标系边界 | 检查xZero/yZero和scale |

### 原则3：图形方向与原图一致

生成图形的方向、顶点顺序必须与原题图片一致，方便对照：
- 原图底边水平 => 生成图形底边也必须水平
- 顶点标签顺序（顺时针/逆时针）与原图一致
- 对称轴方向与原图一致

### 原则4：使用GeoGebra原生工具

**必须**使用GeoGebra提供的工具命令实现约束：

| 约束类型 | 正确工具 | 错误做法 |
|----------|----------|----------|
| 点在线段上 | `Point`工具（输入线段） | 直接写坐标 |
| 中点 | `Midpoint`工具 | 坐标计算 |
| 交点 | `Intersect`工具 | 手动计算 |
| 垂线 | `PerpendicularLine` | 斜率计算 |
| 平行线 | `Line`工具（输入点+平行线） | 斜率相同 |
| 角平分线 | `AngleBisector`工具 | 手动画线 |
| 圆+半径 | `Circle`工具（圆心+半径/点） | 手动画圆 |
| 垂足 | `PerpendicularLine`+`Intersect` | 投影计算 |
| 线段等长 | `Segment`+长度标注 | 目测坐标 |
| 角度标注 | `Angle`工具 | 文本标注冒充 |

---

## 工作流程（强制）

```
用户图片 → [步骤1] 题目结构化理解
              ↓
         [步骤2] 约束关系建模
              ↓
         [步骤3] 生成XML
              ↓
         [步骤4] 打包ggb + 质量验证
              ↓
         [步骤5] 双产物交付：.ggb 文件 + 互动网页 HTML
```

### 步骤1：题目结构化理解（必须先完成）

对每道题，在生成XML前必须先明确以下信息：

#### 1.1 题目类型分类

| 类型 | 识别关键词 | 典型特征 |
|------|-----------|----------|
| **静态几何** | 求长度、面积、角度 | 固定图形，所有点位置确定 |
| **动态几何** | 动点、移动、范围、最值 | 存在可拖动点，探究变化规律 |
| **函数图像** | 抛物线、直线、交点 | 坐标系背景，有函数表达式 |
| **尺规作图** | 作图、作一条线、构造 | 需要保留作图痕迹 |
| **证明题** | 求证、证明 | 需要标注已知条件和辅助线 |

#### 1.2 几何对象提取清单

```
□ 点：顶点（A,B,C...）、特殊点（中点、垂足、交点、动点）
□ 线：边、对角线、中线、高线、角平分线、中位线、延长线、辅助线
□ 圆：圆心、半径、直径、切线、弦
□ 角：直角、等角、特殊角（30°、45°、60°）
□ 形：三角形、四边形（平行四边形/矩形/菱形/正方形/梯形）、圆
```

#### 1.3 约束条件提取（关键！）

从题目文本中识别以下约束类型：

**位置约束：**
- "点E在BC上" → `Point`约束到线段
- "延长BA到F" → 在BA延长线上创建点
- "P在CD上移动" → 动点约束

**度量约束：**
- "AB=10, AC=6" → 线段长度（用坐标实现比例，或用`Distance`标注）
- "∠B=90°" → 直角约束（可用PerpendicularLine或角度标注）
- "半径为5" → 圆约束

**关系约束：**
- "中点" → `Midpoint`工具
- "平行" → `Line`工具（输入点+平行线）
- "垂直" → `PerpendicularLine`工具
- "角平分线" → `AngleBisector`工具
- "相切" → `Tangent`工具
- "等腰/等边" → 边长相等（通过坐标对称性实现）

**动态约束：**
- "动点P从C运动到D" → 点在线段上可拖动
- "求MN的最大值" → 轨迹或测量工具

#### 1.4 已知 vs 未知标记

| 元素类型 | 标记方式 | 说明 |
|----------|----------|------|
| 已知条件 | 黑色实线、正常粗细 | 题目给定的边、角 |
| 所求目标 | **红色粗线**、加粗显示 | 需要求解的线段/角 |
| 辅助线 | **虚线**、灰色或绿色 | 为解题添加的线 |
| 隐藏条件 | 标注文本说明 | 如"AB=AC（等腰）" |

---

### 步骤2：约束关系建模

根据步骤1提取的信息，建立约束优先级：

```
1. 先建基础形（三角形/四边形的顶点）
2. 再建关系约束（中点、平行、垂直、点在线上）
3. 然后建辅助元素（延长线、辅助线、圆）
4. 最后建标注（长度、角度、OCR文本）
```

**重要：** 如果题目给出具体长度（如AB=10），先按比例设定坐标，再用`Text`或`Caption`标注实际长度值。

---

### 步骤3：生成XML

参照 `references/xml-cheatsheet.md` 和 `references/common-patterns.md` 生成XML。

**必须遵守的格式规则：**
1. 所有`"`在XML属性中必须转义为`&quot;`
2. 点标签用大写字母（A, B, C...），线段用小写字母或描述性名称（sideAB, midline）
3. 动态点用蓝色(r=0,g=0,b=255)，中点用紫色(r=255,g=0,b=255)，所求用红色(r=255,g=0,b=0)
4. 辅助线用长虚线(`type="1"`，这是虚线 preset 中间隔最大的；想更显眼就加粗到 `thickness="2"`，虚线间隔随线宽等比放大)，实线用type=0
5. **可拖动动点** = 单输入 `Point(路径)` + element 里写 `<coords>` 定初始位置；**禁止** `Point(路径, 数值)`（会把点钉死）；滑块驱动才用 `Point(路径, 滑块变量)`
6. **基形顶点必须固定**：题目给定的非动点顶点，element 里加 `<fixed val="true"/>`，保证页面上能拖动的只有题目规定的动点
7. **Intersect 必须显式声明全部输出**（圆/线求交常产生多个交点，少声明会被自动改名 F_1/F_2 导致连锁失效）；能改用 Dilate/Mirror 等确定性构造时优先用后者
8. **动点路径必须有界**：约束到线段/圆弧，禁止直线/射线（会拖出画面）
9. **文字对象命名约定**：题目文字命名 `textProblem*`、解答/答案文字命名 `textAnswer*` 或 `textSolution*`（如 `textAnswerMin`）。打包网页时这些对象会自动从**嵌入版 ggb** 中剔除（网页侧栏已有题目与答案，画布保持纯净）；**独立 .ggb 保留全部文字**。点标签(lblA)、动态数值(textTry)、操作提示(textHint)等用其他名字，不受影响。

---

### 步骤4：打包ggb + 质量验证

**先跑自动校验（必做）：**

```bash
python scripts/pack_ggb.py output.ggb -i output.xml
python scripts/validate_ggb.py output.ggb     # 有 ERROR 必须修复后重打包
```

然后按 `references/quality-check.md` 逐项验证，其中**阶段7 两阶段图形校验强制执行**：

1. **形式一致**：原题有图时，逐点逐线对照原图（底边、顶点方位、标签顺序必须一致）
2. **动点与边界**：动点可拖且只有动点可拖、路径有界、全程依赖对象 defined、初始位置合理

其余重点检查：
- 约束工具使用是否正确（是否用了Midpoint而不是手动坐标）
- 所求目标是否用红色突出显示
- 辅助线是否用虚线
- OCR文本是否完整

---

### 步骤5：双产物交付（.ggb + 互动网页 HTML）

ggb 打包完成且质量验证通过后，**默认同时交付两个产物**，不再询问：

1. **`.ggb` 文件** —— 在 GeoGebra Class 6（桌面版/网页版）中打开，适合继续编辑加工；
2. **互动网页 HTML** —— 双击即开（带原图对照、答案、引导提问和难度评分），适合直接发给孩子/家长使用。

只有用户**明确说只要 ggb**（例如要导入自己的 GeoGebra 工程继续加工）时，才跳过网页打包。
网页打包进入下方的"互动网页打包流程"。

---

## 互动网页打包流程

### 功能一览

单文件 HTML 课件，双击即开（GeoGebra 引擎从官方 CDN 在线加载，需联网，加载时有进度提示）：

| 功能 | 说明 |
|------|------|
| ggb 内嵌 | .ggb 转 base64 嵌入网页，无需另存文件；嵌入版自动剔除题目/解答文字（textProblem*/textAnswer*/textSolution*），独立 .ggb 保留 |
| 原图对照 | OCR 题目文本在侧栏首位，原题照片默认收起，点"显示原题"展开核对 |
| 苏格拉底式提问 | 3–5 个层层递进的引导问题，逐问展开，每问可配提示 |
| 难度五星评分 | 知识点难度 / 理解难度 / 综合运用 三维度各 1–5 星（5星≈北京中考28题），综合分取平均精确到半星 |
| 新课标考察点 | 对应《义务教育数学课程标准（2022年版）》的考察内容，言简意赅逐条列出 |
| 答案显示/隐藏 | 默认隐藏，点击"显示答案"展开，可再收起 |
| 明暗双主题 | 一键切换，自动记忆 |
| 多端适配 | 响应式布局，适配手机/iPad 竖屏与横屏；多题标签在窄屏可横向滑动 |
| 多题切换 | 最多 3 道题合一个网页，标签按钮切换 |

### 流程

```
[1] 撰写元数据 meta.json（每题一份，schema 见下）
      - problem_text：OCR 题目原文
      - answer：分步解答
      - socratic：3–5 个引导问题（写法见 references/socratic-questions-guide.md）
      - difficulty：三维度五星评分（标准见同上指南）
      - curriculum：新课标考察点 2–4 条（言简意赅，建议补充）
[2] 准备原题图片（如有）
[3] 运行打包脚本：
    python scripts/pack_interactive_html.py 输出.html \
        --problem 题目1.ggb 题目1.json 原图1.jpg
[4] 交付 HTML 文件
```

### 元数据 meta.json schema

```json
{
  "tab_title": "第1题",
  "title": "菱形最短路径问题",
  "problem_text": "OCR 识别的题目原文…",
  "difficulty": {
    "knowledge":     {"stars": 3, "reason": "一句话理由"},
    "comprehension": {"stars": 3, "reason": "一句话理由"},
    "synthesis":     {"stars": 4, "reason": "一句话理由"}
  },
  "curriculum": [
    "对应 2022 版新课标的考察点（言简意赅，2–4 条）",
    "例：图形的轴对称；两点之间线段最短"
  ],
  "answer": "解：……（支持换行）",
  "socratic": [
    {"question": "引导问题1", "hint": "可选提示"},
    {"question": "引导问题2"}
  ]
}
```

所有字段均可选，但 `problem_text`、`answer`、`socratic`、`difficulty` 是网页的核心价值，**默认必须写全**；`hint` 可省略。`curriculum`（新课标考察点）建议补充，2–4 条、每条一句话即可。提问与评分的质量标准见 `references/socratic-questions-guide.md`。

### 多题处理（最多 3 道）

用户一次性给多道题（如拍照 3 道）时：

1. **逐题串行处理**：完整做完第 1 题（理解→XML→ggb→meta.json），再开始第 2 题。不要并行展开多题的分析细节，避免上下文溢出。
2. 每完成一题，把 ggb 和 meta.json 落盘，上下文里只保留一句话摘要。
3. 全部完成后一次性打包：

```bash
python scripts/pack_interactive_html.py 错题集.html \
    --problem t1.ggb t1.json p1.jpg \
    --problem t2.ggb t2.json p2.jpg \
    --problem t3.ggb t3.json p3.jpg
```

4. **上限 3 道**（脚本强制）。超过 3 道时主动建议用户分批生成多个网页。

### 打包脚本说明

- `scripts/pack_interactive_html.py` — HTML 打包器（模板在 `templates/interactive.html`）
- `scripts/image_utils.py` — 原图压缩与 base64（装了 Pillow 会自动缩到长边 1200px；没装则原样嵌入并提示体积）
- 原图嵌入网页**不受** ggb 内嵌图片 >10KB 的老限制（那个限制只针对 .ggb 文件内部）

## 常见题型建模指南

### 题型A：静态几何计算题

**特征：** 求长度、面积、角度

**建模要点：**
- 所有点用固定坐标（按给定比例）
- 特殊约束用工具实现（中点、垂线等）
- 所求线段用**红色加粗**
- 已知长度用`caption`或文本标注

### 题型B：动态几何探究题

**特征：** 动点、求范围/最值

**建模要点：**
- 动点必须用`Point`工具约束到线段/圆上（可拖动）
- 依赖动点的元素会自动更新
- 添加轨迹或测量显示变化
- 可用滑块或拖动验证特殊位置

### 题型C：函数图像题

**特征：** 抛物线、直线、坐标系

**建模要点：**
- 开启坐标轴和网格
- 函数用`expression`元素定义
- 交点用`Intersect`工具
- 关键点（顶点、交点）标注坐标

### 题型D：几何证明题

**特征：** 求证、证明

**建模要点：**
- 用不同颜色区分已知条件（黑）、辅助线（绿/虚线）、所求证（红）
- 添加文本框标注"已知：...""求证：..."
- 保留完整的辅助线构造痕迹

---

## 约束工具速查

### 基础约束

```xml
<!-- 点在线段上（可拖动） -->
<command name="Point">
    <input a0="sideBC"/>
    <output a0="E"/>
</command>

<!-- 中点 -->
<command name="Midpoint">
    <input a0="A" a1="B"/>
    <output a0="M"/>
</command>

<!-- 交点 -->
<command name="Intersect">
    <input a0="line1" a1="line2"/>
    <output a0="D"/>
</command>
```

### 高级约束

```xml
<!-- 角平分线 -->
<command name="AngleBisector">
    <input a0="B" a1="A" a2="C"/>  <!-- ∠BAC的平分线 -->
    <output a0="bisector"/>
</command>

<!-- 过点作平行线 -->
<command name="Line">
    <input a0="C"/>                 <!-- 经过的点 -->
    <input a1="lineAB"/>            <!-- 平行的线 -->
    <output a0="parallel"/>
</command>

<!-- 过点作垂线 -->
<command name="PerpendicularLine">
    <input a0="C"/>                 <!-- 经过的点 -->
    <input a1="sideAB"/>            <!-- 垂直的线段/线 -->
    <output a0="perp"/>
</command>

<!-- 圆（圆心+半径） -->
<command name="Circle">
    <input a0="O"/>                 <!-- 圆心 -->
    <input a1="3"/>                 <!-- 半径（数值或线段） -->
    <output a0="c1"/>
</command>

<!-- 圆的切线（过圆外一点） -->
<command name="Tangent">
    <input a0="P"/>                 <!-- 圆外点 -->
    <input a1="c1"/>                <!-- 圆 -->
    <output a0="t1"/>
    <output a0="t2"/>               <!-- 两个切点/切线 -->
</command>

<!-- 角度 -->
<command name="Angle">
    <input a0="B" a1="A" a2="C"/>  <!-- ∠BAC -->
    <output a0="alpha"/>
</command>
```

详见 `references/common-patterns.md` 获取完整模式。

---

## 完整示例

见 `references/common-patterns.md` 中的完整示例。

---

## 参考资料

- `references/constraint-guide.md` - 约束建模深度指南
- `references/xml-cheatsheet.md` - XML快速参考与完整元素列表
- `references/common-patterns.md` - 常见几何构造模式（含圆、切线、轨迹等）
- `references/quality-check.md` - 质量复查机制与约束验证
- `references/problem-analysis-guide.md` - 人教版题目理解指南
- `references/dynamic-demo-patterns.md` - 动态演示XML模板
- `references/common-misunderstandings.md` - 常见理解偏差与修正
- `references/socratic-questions-guide.md` - 苏格拉底式提问写法与难度五星评分标准
- `scripts/pack_ggb.py` - ggb打包工具
- `scripts/validate_ggb.py` - ggb静态校验（打包前必跑）
- `scripts/pack_interactive_html.py` - 互动网页打包工具（ggb+原图+元数据 → 单文件HTML）
- `scripts/image_utils.py` - 原题图片压缩与base64
- `templates/interactive.html` - 互动网页模板
