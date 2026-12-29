# GeoGebra XML 快速参考

## 版本策略（全面 Class 6）

| 决策 | 取值 | 理由 |
|------|------|------|
| 目标版本 | **Class 6**（网页引擎 / 桌面版 6.x） | 互动课件走网页引擎，本身就是 Class 6 |
| 文件头 | `format="5.0"` + `version="6.0.820.0"` | format="5.0" 是 Class 6 自己的存档格式，照常保留；version 写 6.x，与 Class 6 产出一致 |
| 老系统用户 | Windows 7 及以下 → 直接用网页版 | 不再为 Class 5 桌面版做兼容承诺 |
| XML 线型编码 | **0 实线 / 15 长虚线 / 10 短虚线 / 20 点线 / 30 点划线** | 注意：不是 SetLineStyle 的菜单参数 0~4！ |
| 虚线观感 | 辅助线 `type="15"` + `thickness="2"` | Class 6 用 Canvas 渲染虚线，偏细偏密，靠加粗补足（虚线间隔随线宽等比放大） |

---

## 核心原则

**使用GeoGebra原生工具，不要手动计算！**

---

## 基本结构

```xml
<?xml version="1.0" encoding="utf-8"?>
<!-- Class 6：format 保持 5.0（Class 6 自己的存档格式），version 写 6.x -->
<geogebra format="5.0" version="6.0.820.0" app="classic">
<euclidianView>
    <viewNumber viewNo="1"/>
    <coordSystem xZero="600" yZero="400" scale="50" yscale="50"/>
    <evSettings axes="false" grid="true"/>
    <bgColor r="255" g="255" b="255"/>
</euclidianView>
<construction title="数学题目" author="OCR" date="">
    <!-- 几何对象 -->
</construction>
</geogebra>
```

---

## 几何对象

### 点

#### 自由点

```xml
<element type="point" label="A">
    <show object="true" label="true"/>
    <objColor r="0" g="0" b="0" alpha="0"/>
    <pointSize val="4"/>
    <pointStyle val="0"/>
    <coords x="0" y="0" z="1"/>
</element>
```

#### 点在线段上（关键！）

```xml
<!-- 1. 先创建线段 -->
<command name="Segment">
    <input a0="B" a1="C"/>
    <output a0="sideBC"/>
</command>
<element type="segment" label="sideBC">
    <show object="true" label="false"/>
    <lineStyle thickness="2" type="0"/>
</element>

<!-- 2. 使用Point工具约束到线段上 -->
<command name="Point">
    <input a0="sideBC"/>    <!-- 约束到线段 -->
    <output a0="E"/>
</command>
<element type="point" label="E">
    <show object="true" label="true"/>
    <objColor r="255" g="0" b="0" alpha="0"/>
    <pointSize val="5"/>
</element>
```

#### 点在直线上（用于延长线）

```xml
<command name="Line">
    <input a0="A" a1="B"/>
    <output a0="lineAB"/>
</command>
<element type="line" label="lineAB">
    <show object="false" label="false"/>
</element>

<command name="Point">
    <input a0="lineAB"/>       <!-- 约束到直线 -->
    <input a1="1.5"/>          <!-- 参数：1=点B，0=点A，>1在B外侧 -->
    <output a0="F"/>
</command>
```

#### 点在圆上

```xml
<command name="Point">
    <input a0="c1"/>           <!-- 约束到圆 -->
    <input a1="0.3"/>          <!-- 参数：0~1对应圆周位置 -->
    <output a0="P"/>
</command>
<element type="point" label="P">
    <show object="true" label="true"/>
    <objColor r="0" g="0" b="255" alpha="0"/>
</element>
```

---

### 线段

```xml
<!-- 创建线段 -->
<command name="Segment">
    <input a0="A" a1="B"/>
    <output a0="s1"/>
</command>

<!-- 设置显示属性 -->
<element type="segment" label="s1">
    <show object="true" label="false"/>
    <objColor r="0" g="0" b="0" alpha="0"/>
    <lineStyle thickness="3" type="0"/>  <!-- 原题黑实线，线宽3（辅助虚线用 type=1 thickness=2） -->
</element>
```

线型 `type` 编码（**XML `<lineStyle>` 内部编码**，2026-12 经 GeoGebra Class 6 实测 `getXML()` 验证）：

| 线型 | **XML `type`（写进 XML）** | SetLineStyle 命令参数（命令行用） |
|---|---|---|
| 实线 | `0` | 0 |
| 短虚线 | `10` | 2 |
| 长虚线（间隔最大，辅助线统一用） | **`15`** | 1 |
| 点线 | `20` | 3 |
| 点划线 | `30` | 4 |

**⚠️ 高频大坑**：`SetLineStyle(线, 1)` 里的 `1` 是**菜单参数**，写进 XML 的 `type` 必须是 **`15`**！如果把 `type="1"` 写进 XML，GeoGebra Class 6 会把它当无效编码回退成**实线**（虚线失效、辅助线和原题线混在一起）。想让虚线更明显：用 `type="15"` + `thickness="2"`（虚线间隔随线宽等比放大）。

想让虚线更显眼：没有更大的虚线 preset，靠**加粗 thickness**（虚线间隔随线宽等比放大），辅助线建议 `type="15"` + `thickness="2"`。

粗细建议：
- 普通边线：`thickness="2"`
- 所求目标：`thickness="4"`
- 辅助线：`type="15"` + `thickness="2"`

---

### 中点（Midpoint工具）

```xml
<!-- 使用Midpoint工具自动计算中点 -->
<command name="Midpoint">
    <input a0="A" a1="E"/>  <!-- 输入两个端点 -->
    <output a0="M"/>
</command>
<element type="point" label="M">
    <show object="true" label="true"/>
    <objColor r="255" g="0" b="255" alpha="0"/>
    <pointSize val="4"/>
</element>
```

**注意**：不要使用坐标计算中点！

---

### 直线

```xml
<command name="Line">
    <input a0="A" a1="B"/>
    <output a0="l1"/>
</command>
<element type="line" label="l1">
    <show object="true" label="false"/>
    <lineStyle thickness="2" type="0"/>
</element>
```

---

### 圆

```xml
<!-- 圆心+半径 -->
<command name="Circle">
    <input a0="O"/>     <!-- 圆心 -->
    <input a1="3"/>     <!-- 半径数值 -->
    <output a0="c1"/>
</command>

<!-- 圆心+圆上一点 -->
<command name="Circle">
    <input a0="O"/>     <!-- 圆心 -->
    <input a1="A"/>     <!-- 圆上一点 -->
    <output a0="c1"/>
</command>

<element type="conic" label="c1">
    <show object="true" label="false"/>
    <objColor r="0" g="0" b="255" alpha="0"/>
    <lineStyle thickness="2" type="0"/>
</element>
```

---

### 角度

```xml
<!-- ∠BAC -->
<command name="Angle">
    <input a0="B" a1="A" a2="C"/>
    <output a0="alpha"/>
</command>
<element type="angle" label="alpha">
    <show object="true" label="true"/>
</element>
```

---

### 垂线

```xml
<command name="PerpendicularLine">
    <input a0="C"/>         <!-- 经过的点 -->
    <input a1="sideAB"/>    <!-- 垂直对象（线段/直线） -->
    <output a0="perp"/>
</command>
<element type="line" label="perp">
    <show object="true" label="false"/>
    <lineStyle thickness="2" type="15"/>
</element>
```

---

### 平行线

```xml
<!-- 先定义参考线 -->
<command name="Line">
    <input a0="A" a1="B"/>
    <output a0="lineAB"/>
</command>

<!-- 过C作AB的平行线 -->
<command name="Line">
    <input a0="C"/>
    <input a1="lineAB"/>    <!-- 平行于lineAB -->
    <output a0="parallel"/>
</command>
```

---

### 角平分线

```xml
<!-- ∠BAC的角平分线 -->
<command name="AngleBisector">
    <input a0="B" a1="A" a2="C"/>
    <output a0="bisector"/>
</command>
<element type="line" label="bisector">
    <show object="true" label="false"/>
    <objColor r="0" g="128" b="0" alpha="0"/>
    <lineStyle thickness="2" type="15"/>
</element>
```

---

### 切线

```xml
<!-- 过圆上一点A作切线 -->
<command name="Tangent">
    <input a0="A"/>
    <input a1="c1"/>
    <output a0="tangent"/>
</command>

<!-- 过圆外一点P作切线（两条） -->
<command name="Tangent">
    <input a0="P"/>
    <input a1="c1"/>
    <output a0="t1"/>
    <output a0="t2"/>
</command>
```

---

### 交点

```xml
<!-- 两线交点 -->
<command name="Intersect">
    <input a0="line1" a1="line2"/>
    <output a0="D"/>
</command>

<!-- 线与圆交点 -->
<command name="Intersect">
    <input a0="line1" a1="c1"/>
    <output a0="E"/>
    <output a0="F"/>
</command>
```

---

### 垂足

```xml
<!-- 方法一：PerpendicularLine + Intersect -->
<command name="PerpendicularLine">
    <input a0="C"/>
    <input a1="sideAB"/>
    <output a0="perp"/>
</command>
<command name="Intersect">
    <input a0="perp" a1="sideAB"/>
    <output a0="H"/>
</command>
```

---

## 函数图像

```xml
<element type="function" label="f">
    <show object="true" label="true"/>
    <objColor r="0" g="0" b="255" alpha="0"/>
    <lineStyle thickness="2" type="0"/>
</element>
<expression label="f" exp="x^2-2*x-3" type="function"/>
```

---

## OCR文本框

```xml
<!-- 文本命令 -->
<command name="Text">
    <input a0="&quot;题目OCR内容...&quot;"/>
    <input a1="(-10, 9)"/>  <!-- 位置坐标 -->
    <output a0="textOCR"/>
</command>

<!-- 文本元素设置 -->
<element type="text" label="textOCR">
    <show object="true" label="false"/>
    <objColor r="0" g="0" b="0" alpha="0"/>
    <fontSize val="12"/>
</element>
```

---

## 颜色与线型编码规范（五色统一规则）

**所有可见线/圆/点必须显式写 `<objColor>`，不要省略（省略会被 GeoGebra 自动分配默认色导致配色混乱）。**

| 类别 | 颜色 (r,g,b) | 线型 | 说明 |
|----------|-------------|------|------|
| 原题已知图形（含所求线段、题给函数图象、固定点） | (0,0,0) 黑色 | 实线 type="0"，thickness=3（所求线段用 4） | 题目给定的边、角、坐标系函数图象、固定顶点 |
| 要求补全的图形（补画线段/多边形/函数） | (0,0,255) 蓝色 | 实线 type="0"，thickness=3 | 题目要求补全的图形或补全的函数 |
| 正式解答辅助线（对称轴、辅助垂线、连线） | (0,150,0) 绿色 | 长虚线 type="15"，thickness=2 | 解答/证明正式添加的辅助线；辅助构造点也用此色（pointSize=3） |
| 其他辅助线（运动轨迹、轨迹圆弧） | (230,170,0) 琥珀黄 | 长虚线 type="15"，thickness=2 | 轨迹线、轨迹圆 |
| 动点 / 滑块 / 试误连线 | (220,20,20) 红色 | 动点 pointSize=5；试误连线实线 thickness=2 | **动点一律红色**，不再用蓝色；滑块红滑钮 |

禁：红色标所求线段（与动点混淆）、蓝色动点、紫色中点、灰色虚线。

---

## 常见错误

### 错误1：手动计算中点

```xml
<!-- ✗ 错误 -->
<element type="point" label="M">
    <coords x="1" y="3" z="1"/>  <!-- 手动计算 -->
</element>

<!-- ✓ 正确 -->
<command name="Midpoint">
    <input a0="A" a1="E"/>
    <output a0="M"/>
</command>
<element type="point" label="M">
    <show object="true" label="true"/>
</element>
```

### 错误2：点不约束到线段

```xml
<!-- ✗ 错误 -->
<element type="point" label="E">
    <coords x="2" y="0" z="1"/>
</element>

<!-- ✓ 正确 -->
<command name="Point">
    <input a0="sideBC"/>
    <output a0="E"/>
</command>
```

### 错误3：特殊字符未转义

```xml
<!-- ✗ 错误 -->
<input a0="题目内容"ABCD"..."/>

<!-- ✓ 正确 -->
<input a0="&quot;题目内容ABCD...&quot;"/>
```

### 错误4：手动计算垂足坐标

```xml
<!-- ✗ 错误 -->
<element type="point" label="H">
    <coords x="2" y="1" z="1"/>  <!-- 手算投影 -->
</element>

<!-- ✓ 正确 -->
<command name="PerpendicularLine">
    <input a0="C"/>
    <input a1="sideAB"/>
    <output a0="perp"/>
</command>
<command name="Intersect">
    <input a0="perp" a1="sideAB"/>
    <output a0="H"/>
</command>
```

### 错误5：手动计算平行线

```xml
<!-- ✗ 错误：通过斜率相同手动设点 -->
<element type="point" label="D">
    <coords x="5" y="2" z="1"/>  <!-- 假设斜率相同 -->
</element>

<!-- ✓ 正确：使用Line工具的平行模式 -->
<command name="Line">
    <input a0="A" a1="B"/>
    <output a0="lineAB"/>
</command>
<command name="Line">
    <input a0="C"/>
    <input a1="lineAB"/>
    <output a0="parallel"/>
</command>
```

---

## 完整三角形示例

```xml
<?xml version="1.0" encoding="utf-8"?>
<!-- Class 6：format 保持 5.0（Class 6 自己的存档格式），version 写 6.x -->
<geogebra format="5.0" version="6.0.820.0" app="classic">
<euclidianView>
    <viewNumber viewNo="1"/>
    <coordSystem xZero="400" yZero="300" scale="50"/>
    <evSettings axes="false" grid="true"/>
</euclidianView>
<construction>
    <!-- 三个顶点 -->
    <element type="point" label="A">
        <show object="true" label="true"/>
        <coords x="0" y="0" z="1"/>
    </element>
    <element type="point" label="B">
        <show object="true" label="true"/>
        <coords x="5" y="0" z="1"/>
    </element>
    <element type="point" label="C">
        <show object="true" label="true"/>
        <coords x="2.5" y="4.33" z="1"/>
    </element>
    
    <!-- 三条边 -->
    <command name="Segment"><input a0="A" a1="B"/><output a0="c"/></command>
    <element type="segment" label="c">
        <show object="true" label="false"/>
        <lineStyle thickness="2" type="0"/>
    </element>
    
    <command name="Segment"><input a0="B" a1="C"/><output a0="a"/></command>
    <element type="segment" label="a">
        <show object="true" label="false"/>
        <lineStyle thickness="2" type="0"/>
    </element>
    
    <command name="Segment"><input a0="C" a1="A"/><output a0="b"/></command>
    <element type="segment" label="b">
        <show object="true" label="false"/>
        <lineStyle thickness="2" type="0"/>
    </element>
    
    <!-- OCR文本框 -->
    <command name="Text">
        <input a0="&quot;三角形ABC，求面积&quot;"/>
        <input a0="(-2, 6)"/>
        <output a0="text1"/>
    </command>
    <element type="text" label="text1">
        <show object="true" label="false"/>
        <fontSize val="14"/>
    </element>
</construction>
</geogebra>
```
