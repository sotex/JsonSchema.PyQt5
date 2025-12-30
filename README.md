# JSON Schema Editor

## 项目概述

JSON Schema Editor 是一个基于 PyQt5 的图形用户界面工具，用于可视化和编辑 JSON Schema 文件。它提供了直观的界面来创建和修改 JSON Schema，支持实时预览，并允许用户加载和保存 JSON Schema 文件。

## 主要功能

1. **可视化编辑**：通过直观的界面编辑 JSON Schema 的各种属性
2. **实时预览**：编辑时实时查看生成的 JSON Schema
3. **类型支持**：支持所有 JSON Schema 类型（object, array, string, integer, number, boolean）
4. **格式验证**：内置多种格式验证器（date, email, ipv4 等）
5. **嵌套结构**：支持对象和数组的嵌套编辑
6. **加载/保存**：支持从文件加载和保存 JSON Schema

## 安装与运行

### 依赖项
- Python 3.7+
- PyQt5
- 其他依赖：`pip install PyQt5`

### 运行方式
```bash
python main.py
```

## 使用说明

### 主界面
主界面分为两个主要部分：
- 左侧：JSON Schema 的可视化编辑器
- 右侧：实时生成的 JSON Schema 预览

### 工具栏功能
- **加载**：从 JSON 文件加载 Schema
- **保存**：将当前 Schema 保存到 JSON 文件

### 编辑器功能
1. **基本属性编辑**：
   - 类型选择（object, array, string 等）
   - 字段名
   - 标题
   - 描述
   - 必需标记

2. **详细属性编辑**（点击"︽"按钮展开）：
   - 格式（date, email, ipv4 等）
   - 默认值
   - 示例值
   - 最小值/最大值（适用于数字类型）

3. **嵌套编辑**：
   - 对于 object 类型：可以添加子属性
   - 对于 array 类型：可以编辑数组项的结构

4. **视觉区分**：
   - 不同层级的属性使用不同的颜色边框和背景
   - 颜色方案符合 WCAG 2.0 AA 标准

## 代码结构

### 主要文件
1. **JsonSchemaEditor.py** - 主应用程序窗口
   - 创建主界面
   - 管理加载/保存功能
   - 集成编辑器和预览组件

2. **JsonValueEditor.py** - JSON Schema 属性编辑器组件
   - 处理各种类型的属性编辑
   - 管理嵌套结构
   - 实现格式验证
   - 处理颜色区分

3. **CollapsibleGroupBox.py** - 可折叠分组框组件（未提供）

### 关键类
- `JsonSchemaEditor` (主窗口类)
  - 继承自 `QMainWindow`
  - 包含编辑器、预览和工具栏

- `JsonValueEditor` (属性编辑器类)
  - 继承自 `QWidget`
  - 处理单个属性的编辑
  - 支持嵌套编辑

## 开发指南

### 贡献
欢迎通过 GitHub 提交问题和拉取请求。请确保代码符合 PEP 8 标准，并为新功能添加测试。

### 扩展功能
1. 添加更多格式验证器
2. 实现 JSON Schema 的完整规范支持
3. 添加主题切换功能
4. 实现撤销/重做功能

## 许可证
本项目采用 LGPL 许可证。详细信息请查看 LICENSE 文件。

## 示例截图

![预览](docs/preview.jpg)
