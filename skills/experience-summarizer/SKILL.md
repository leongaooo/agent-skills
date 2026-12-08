---
name: experience-summarizer
description: "Captures reusable engineering lessons from complex debugging, configuration, compatibility, performance, or security work into structured experience documents. Use when a task took significant investigation, fixed a non-trivial bug, touched multiple files, or produced knowledge that should be reusable later."
---

# Experience Summarizer

自动识别有价值的技术问题并生成结构化经验文档。

## 功能概述

本 Skill 用于：
1. **自动识别**有价值的技术问题
2. **提取经验**从解决方案中总结
3. **生成文档**结构化经验记录
4. **推荐位置**项目级 vs 全局级
5. **搜索历史**避免重复踩坑

## 触发条件

### 强触发（必须总结）
- 解决时间 > 30 分钟
- 涉及 3 个以上文件修改
- Bug 修复（非功能开发）
- 配置问题（环境、依赖、构建）
- 兼容性问题（浏览器、设备、版本）

### 弱触发（建议总结）
- 不常见的技术问题
- 踩坑类问题（边界情况、隐藏特性）
- 有参考价值的设计决策
- 性能优化经验
- 安全相关经验

### 不触发（无需总结）
- 简单 CRUD 操作
- 常规功能开发
- 文档编写
- 代码格式化

## 存储位置

### 项目级
```
项目根目录/docs/experiences/
├── vue/
├── typescript/
├── css/
├── architecture/
└── debugging/
```

### 全局级
```
~/.config/opencode/experiences/
├── vue/
├── typescript/
├── css/
├── architecture/
└── debugging/
```

## 推荐逻辑

```
1. 问题是否涉及项目特定代码？
   → 是：项目级
   → 否：继续判断

2. 问题是否涉及项目特定配置？
   → 是：项目级
   → 否：继续判断

3. 问题是否可跨项目复用？
   → 是：全局级
   → 否：项目级

4. 默认：项目级
```

## 文档模板

```markdown
# [问题标题]

> 创建时间：YYYY-MM-DD
> 分类：vue | typescript | css | architecture | debugging
> 推荐存储：项目级 | 全局级

## 问题背景

- **时间**：YYYY-MM-DD
- **项目**：项目名称
- **场景**：具体使用场景

## 问题描述

[详细描述问题现象]

## 根因分析

[深入分析问题根因]

## 解决方案

### 方案一（推荐）
[具体解决步骤]

## 关键代码

```typescript
// 核心代码片段
```

## 经验教训

### 关键点
- [要点 1]
- [要点 2]

### 避坑指南
- [避免什么]

## 相关资源

- [官方文档链接]

## 标签

`#标签1` `#标签2`
```

## 分类体系

| 分类 | 说明 |
|------|------|
| **vue/** | 组件、响应式、生命周期、Props/Emits、插槽、指令 |
| **typescript/** | 类型定义、泛型、类型推断、类型错误 |
| **css/** | 布局、样式覆盖、兼容性、动画 |
| **architecture/** | 架构设计、模块划分、状态管理、路由设计 |
| **debugging/** | Bug 调试、性能问题、内存泄漏、构建问题 |

## 搜索功能

### 搜索命令
```
@experience search [关键词]
@experience search #标签
@experience search 分类:vue
```

### 搜索范围
- 项目级经验目录
- 全局级经验目录

## 工作流程

### 1. 识别阶段
```
分析对话内容：
- 问题类型
- 解决难度
- 涉及范围
- 是否有总结价值
```

### 2. 确认阶段
```
向用户确认：
- 是否生成经验文档
- 存储位置选择
```

### 3. 生成阶段
```
生成结构化文档：
- 填充模板
- 添加代码示例
- 整理经验教训
- 添加标签
```

### 4. 存储阶段
```
保存文档：
- 创建目录（如需要）
- 写入文件
- 返回路径
```

## 使用示例

### 示例 1：Vue Props 默认值问题

**问题**：Vue 3 中对象类型 props 的默认值设置不正确导致响应式丢失

**生成文档**：
```markdown
# Vue 3 对象类型 Props 默认值问题

> 创建时间：2024-01-15
> 分类：vue
> 推荐存储：全局级

## 问题背景

- **时间**：2024-01-15
- **项目**：A8KV3
- **场景**：定义组件 props 时，对象类型默认值设置

## 问题描述

组件 props 定义如下：
```typescript
interface Props {
  config?: DeviceConfig
}

const props = withDefaults(defineProps<Props>(), {
  config: {} // ❌ 错误：直接赋值对象
})
```

导致问题：props.config 不是响应式的。

## 根因分析

Vue 3 中，对象类型的 props 默认值必须使用工厂函数返回，否则每次组件实例共享同一个对象引用。

## 解决方案

```typescript
const props = withDefaults(defineProps<Props>(), {
  config: () => ({}) // ✅ 正确：使用工厂函数
})
```

## 经验教训

### 关键点
- 对象/数组类型 props 默认值必须用工厂函数
- 基本类型可以直接赋值

## 标签

`#vue3` `#props` `#响应式`
```

### 示例 2：Pinia 持久化配置问题

**问题**：Pinia persistedstate 插件配置错误导致状态丢失

**生成文档**：
```markdown
# Pinia persistedstate 插件配置问题

> 创建时间：2024-01-16
> 分类：vue
> 推荐存储：项目级

## 问题背景

- **时间**：2024-01-16
- **项目**：A8KV3
- **场景**：配置 Pinia 状态持久化

## 问题描述

配置后状态无法持久化，刷新页面后状态丢失。

## 根因分析

1. 插件配置顺序错误
2. 存储路径配置不正确

## 解决方案

```typescript
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'

const pinia = createPinia()
// ✅ 必须在创建 store 之前安装插件
pinia.use(piniaPluginPersistedstate({
  storage: localStorage
}))
```

## 标签

`#pinia` `#持久化` `#配置`
```

## 注意事项

1. **自动识别，用户确认**
2. **默认项目级，推荐全局级**
3. **结构化文档，便于搜索**
4. **添加标签，便于分类**
5. **定期搜索，避免重复踩坑**
6. **持续维护，更新经验**
