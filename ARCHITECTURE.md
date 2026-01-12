# Telegram 城市频道导航机器人 - 系统架构设计

## 1. 系统概述

本系统是一个基于三级菜单架构的 Telegram 机器人，用于智能导航全球 100+ 城市频道。通过层级化的按钮菜单，用户可以快速定位到目标城市和价格档位的频道。

## 2. 核心架构

### 2.1 三级菜单层级结构

```
Level 1 - 主导航层 (8个主按钮)
    ├─ 🌍 海外城市
    ├─ 🏙️ 一线城市
    ├─ 🏘️ 二线城市
    ├─ 🎯 特区海外
    ├─ 💎 私人定制
    ├─ 📢 公告评价
    ├─ 🚪 官方入口
    └─ ℹ️ 会员指南

Level 2 - 地区细分层 (动态按钮数量)
    ├─ 海外城市
    │   ├─ 🇺🇸 北美
    │   ├─ 🇪🇺 欧洲
    │   ├─ 🇦🇺 澳洲
    │   ├─ 🇯🇵 日韩
    │   └─ 🌏 东南亚
    ├─ 一线城市
    │   ├─ 北京
    │   ├─ 上海
    │   ├─ 深圳
    │   ├─ 杭州
    │   └─ 广州
    └─ 二线城市
        ├─ 成都
        ├─ 武汉
        ├─ 西安
        └─ ...

Level 3 - 城市频道层 (直接跳转链接)
    ├─ 北美/纽约
    │   ├─ 纽约$1200
    │   ├─ 纽约$1500
    │   ├─ 纽约$2000
    │   └─ 纽约$3000
    └─ 北京
        ├─ 北京3k
        ├─ 北京5k
        └─ 北京8k
```

### 2.2 技术架构

```
┌─────────────────────────────────────────────┐
│           Telegram Bot API                  │
│         (python-telegram-bot)               │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│          Bot Core Handler                   │
│  - Command Handler (/start, /help)          │
│  - Callback Query Handler (按钮点击)        │
│  - Message Handler (用户输入)               │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│         Menu Navigation System              │
│  - Level 1: Main Menu Generator             │
│  - Level 2: Region Menu Generator           │
│  - Level 3: City Channel Generator          │
│  - Navigation State Manager                 │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│          Data Storage Layer                 │
│  - City Database (JSON/SQLite)              │
│  - Channel URL Mapping                      │
│  - User State Cache                         │
└─────────────────────────────────────────────┘
```

## 3. 数据结构设计

### 3.1 城市数据结构

```python
{
    "categories": {
        "overseas": {
            "name": "🌍 海外城市",
            "regions": {
                "north_america": {
                    "name": "🇺🇸 北美",
                    "cities": {
                        "new_york": {
                            "name": "纽约",
                            "channels": [
                                {"price": "1200", "url": "https://t.me/ny_1200"},
                                {"price": "1500", "url": "https://t.me/ny_1500"},
                                {"price": "2000", "url": "https://t.me/ny_2000"},
                                {"price": "3000", "url": "https://t.me/ny_3000"}
                            ]
                        },
                        "los_angeles": {
                            "name": "洛杉矶",
                            "channels": [...]
                        }
                    }
                },
                "europe": {...},
                "australia": {...},
                "japan_korea": {...},
                "southeast_asia": {...}
            }
        },
        "tier1": {
            "name": "🏙️ 一线城市",
            "cities": {
                "beijing": {
                    "name": "北京",
                    "channels": [
                        {"price": "3k", "url": "https://t.me/bj_3k"},
                        {"price": "5k", "url": "https://t.me/bj_5k"},
                        {"price": "8k", "url": "https://t.me/bj_8k"}
                    ]
                }
            }
        },
        "tier2": {...},
        "special_overseas": {...}
    },
    "special_sections": {
        "custom": {
            "name": "💎 私人定制",
            "url": "https://t.me/custom_channel"
        },
        "announcements": {
            "name": "📢 公告评价",
            "url": "https://t.me/announcements"
        },
        "official": {
            "name": "🚪 官方入口",
            "url": "https://t.me/official"
        },
        "guide": {
            "name": "ℹ️ 会员指南",
            "url": "https://t.me/guide"
        }
    }
}
```

### 3.2 回调数据格式

为了在按钮点击时传递导航信息，使用以下回调数据格式：

```
格式: action:level:data

示例:
- "menu:1:main"           → 返回主菜单
- "menu:2:overseas"       → 进入海外城市地区选择
- "menu:2:tier1"          → 进入一线城市列表
- "menu:3:overseas:north_america"  → 进入北美城市列表
- "menu:3:tier1:beijing"  → 进入北京频道列表
- "channel:ny_1200"       → 直接跳转到纽约$1200频道
- "special:custom"        → 跳转到私人定制
```

## 4. 按钮容量规划

### 4.1 Telegram 限制

- 每条消息最多 **100 个按钮**
- 每行最多 **8 个按钮**
- 每个按钮文本最多 **64 字符**
- 回调数据最多 **64 字节**

### 4.2 各层级按钮分配

**Level 1 - 主菜单**
- 8 个主按钮（2行4列布局）
- 预留空间充足

**Level 2 - 地区/城市列表**
- 海外城市：5 个地区按钮
- 一线城市：5-8 个城市按钮
- 二线城市：分页显示，每页 20 个城市
- 每页底部保留 2 个导航按钮（上一页/下一页/返回）

**Level 3 - 频道列表**
- 每个城市 3-6 个价格档位
- 单列布局，便于点击
- 底部 1 个返回按钮

## 5. 导航流程设计

### 5.1 正向导航流程

```
用户启动 (/start)
    ↓
显示主菜单 (Level 1)
    ↓
用户选择分类 (如: 🌍 海外城市)
    ↓
显示地区列表 (Level 2)
    ↓
用户选择地区 (如: 🇺🇸 北美)
    ↓
显示城市列表 (Level 3)
    ↓
用户选择城市 (如: 纽约$1200)
    ↓
跳转到 Telegram 频道
```

### 5.2 返回导航流程

每个菜单都包含返回按钮：
- Level 3 → "⬅️ 返回地区" → Level 2
- Level 2 → "⬅️ 返回主菜单" → Level 1
- Level 1 → "🔄 刷新菜单" → 重新显示 Level 1

### 5.3 异常处理

- **频道失效**：显示提示信息，引导用户联系管理员
- **数据加载失败**：显示错误提示，提供重试按钮
- **无效回调**：自动返回主菜单
- **并发请求**：使用状态锁防止重复操作

## 6. 功能模块划分

### 6.1 核心模块

```
bot/
├── main.py                 # 主程序入口
├── config.py               # 配置文件（Bot Token等）
├── handlers/
│   ├── __init__.py
│   ├── commands.py         # 命令处理器 (/start, /help)
│   ├── callbacks.py        # 回调查询处理器
│   └── messages.py         # 消息处理器
├── menus/
│   ├── __init__.py
│   ├── level1.py           # 主菜单生成器
│   ├── level2.py           # 地区菜单生成器
│   └── level3.py           # 城市频道生成器
├── data/
│   ├── __init__.py
│   ├── cities.json         # 城市数据库
│   └── database.py         # 数据访问层
└── utils/
    ├── __init__.py
    ├── logger.py           # 日志工具
    └── validator.py        # 数据验证工具
```

### 6.2 扩展模块（可选）

- **统计模块**：记录用户点击行为，生成热门城市报告
- **搜索模块**：支持直接输入城市名快速跳转
- **管理模块**：管理员命令，动态更新频道链接
- **多语言模块**：支持中英文切换

## 7. 部署架构

### 7.1 推荐部署方式

```
方案 1: 轻量级部署
- 平台: 任意 VPS (1核1G即可)
- 运行方式: systemd service
- 数据存储: JSON 文件

方案 2: 容器化部署
- 平台: Docker
- 镜像: python:3.11-slim
- 数据存储: SQLite + Volume 挂载

方案 3: 云函数部署
- 平台: AWS Lambda / Google Cloud Functions
- 触发器: Webhook
- 数据存储: DynamoDB / Firestore
```

### 7.2 高可用架构（可选）

```
┌──────────────┐
│ Load Balancer│
└──────┬───────┘
       │
   ┌───┴────┐
   │        │
┌──▼──┐  ┌──▼──┐
│Bot-1│  │Bot-2│  (多实例部署)
└──┬──┘  └──┬──┘
   │        │
   └───┬────┘
       │
┌──────▼───────┐
│ Redis Cache  │  (共享状态)
└──────────────┘
```

## 8. 安全性设计

### 8.1 访问控制

- **白名单机制**：仅允许特定用户访问（可选）
- **频率限制**：防止恶意刷屏（每用户每分钟最多 10 次操作）
- **管理员验证**：敏感操作需要管理员权限

### 8.2 数据安全

- **Token 保护**：Bot Token 存储在环境变量中
- **日志脱敏**：不记录用户敏感信息
- **HTTPS 通信**：所有 API 调用使用 HTTPS

## 9. 性能优化

### 9.1 缓存策略

- **菜单缓存**：预生成常用菜单，减少实时计算
- **数据缓存**：城市数据加载到内存，避免频繁读取文件
- **CDN 加速**：静态资源（如图标）使用 CDN

### 9.2 响应优化

- **异步处理**：使用 async/await 提高并发性能
- **消息编辑**：优先使用 edit_message 而非发送新消息
- **批量操作**：合并多个 API 调用

## 10. 监控与维护

### 10.1 日志系统

```python
日志级别:
- DEBUG: 详细的调试信息
- INFO: 用户操作记录
- WARNING: 异常但可恢复的情况
- ERROR: 错误信息（如 API 调用失败）
- CRITICAL: 严重错误（如 Bot 崩溃）
```

### 10.2 监控指标

- **QPS**：每秒请求数
- **响应时间**：平均响应延迟
- **错误率**：失败请求占比
- **活跃用户数**：日活/月活统计

---

**文档版本**: v1.0  
**最后更新**: 2026-01-13  
**维护者**: Manus AI
