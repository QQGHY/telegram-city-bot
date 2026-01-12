> **Note**
> 本项目由 [Manus AI](https://manus.im) 自动生成，旨在演示如何快速构建一个功能完整的 Telegram 机器人。

# Telegram 城市频道导航机器人

这是一个基于三级菜单架构的 Telegram 机器人，用于实现全球城市频道的智能导航系统。用户可以通过简单的按钮点击，快速从主分类、地区/城市分类，最终定位到具体的城市服务频道。

[![GitHub Stars](https://img.shields.io/github/stars/QQGHY/telegram-city-bot?style=social)](https://github.com/QQGHY/telegram-city-bot/stargazers)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/)

---

## ✨ 功能特性

- **三级菜单导航**：清晰的 `主分类 → 地区/城市 → 频道` 导航逻辑。
- **动态菜单生成**：所有菜单均从 `cities_data.json` 动态生成，方便扩展。
- **可视化架构**：提供系统架构图、用户流程图、菜单树状图和数据库关系图。
- **模块化设计**：代码结构清晰，分为配置、数据、菜单、处理器等模块。
- **异步处理**：基于 `python-telegram-bot` 的异步框架，性能高效。
- **详细文档**：包含完整的部署和使用说明。
- **易于扩展**：预留了管理员、多语言、搜索等功能接口。

## 🖼️ 系统可视化

我们使用 Mermaid 生成了四张核心图表来可视化系统设计，帮助您快速理解项目架构。

| 图表类型 | 描述 | 预览 |
| :--- | :--- | :--- |
| **系统架构图** | 展示了从用户到后端服务的完整数据流和组件交互关系。 | ![系统架构图](./diagrams/architecture.png) |
| **用户导航流程图** | 描绘了用户从启动机器人到访问目标频道的完整交互路径。 | ![用户导航流程图](./diagrams/user_flow.png) |
| **菜单树状图** | 清晰地展示了三级菜单的层级结构和所有可导航的路径。 | ![菜单树状图](./diagrams/menu_tree.png) |
| **数据库关系图** | 定义了城市、频道、分类等核心数据的实体关系模型。 | ![数据库关系图](./diagrams/database_schema.png) |

## 📂 目录结构

项目采用模块化的目录结构，便于维护和扩展。

```
telegram-city-bot/
├── bot/                      # Bot 核心代码
│   ├── __init__.py
│   ├── main.py               # 🚀 主程序入口
│   ├── config.py             # ⚙️ 配置文件
│   ├── data/
│   │   ├── __init__.py
│   │   └── database.py       # 🗃️ 数据访问层
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── commands.py       # 🤖 命令处理器
│   │   └── callbacks.py      # 👆 回调查询处理器
│   └── menus/
│       ├── __init__.py
│       └── menu_generator.py # 🗺️ 菜单生成器
├── diagrams/                 # 📊 可视化图表
│   ├── architecture.mmd
│   ├── architecture.png
│   ├── user_flow.mmd
│   ├── user_flow.png
│   ├── menu_tree.mmd
│   ├── menu_tree.png
│   ├── database_schema.mmd
│   └── database_schema.png
├── logs/                     # 📜 日志目录
│   └── bot.log
├── .env.example              # 环境变量示例
├── .gitignore                # Git 忽略文件
├── ARCHITECTURE.md           # 详细架构设计文档
├── cities_data.json          # 🏙️ 城市频道数据
├── README.md                 # 📖 项目说明文档
└── requirements.txt          # 🐍 Python 依赖
```

## 🚀 快速开始

### 1. 环境准备

- Python 3.8+
- Git

### 2. 克隆项目

```bash
gh repo clone QQGHY/telegram-city-bot
cd telegram-city-bot
```

### 3. 安装依赖

```bash
sudo pip3 install -r requirements.txt
```

### 4. 配置环境变量

首先，你需要从 Telegram 的 [@BotFather](https://t.me/BotFather) 获取你的 Bot Token。

然后，创建 `.env` 文件并填入你的 Token：

```bash
cp .env.example .env
nano .env
```

将 `your_bot_token_here` 替换为你的真实 Token。

```dotenv
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
```

### 5. 运行 Bot

```bash
python3.11 bot/main.py
```

如果一切顺利，你将看到 Bot 成功启动的日志信息。现在可以打开你的 Telegram 客户端与机器人进行交互了！

## ⚙️ 配置与定制

### 1. 修改城市数据

所有城市和频道数据都存储在 `cities_data.json` 文件中。你可以直接编辑此文件来增删改查城市或频道链接。

- **添加新城市**：在对应的分类和地区下，按照现有格式添加新的城市对象。
- **修改频道链接**：直接修改 `url` 字段即可。
- **调整排序**：修改 `order` 字段可以控制分类、地区和城市的显示顺序。

修改完成后，如果你配置了管理员，可以使用 `/reload` 命令热重载数据，无需重启 Bot。

### 2. 配置管理员

在 `bot/config.py` 文件中，你可以设置管理员的用户 ID。管理员拥有执行特殊命令（如 `/reload`）的权限。

```python
# bot/config.py

ADMIN_USER_IDS = [
    123456789,  # 替换为你的 Telegram User ID
]
```

你可以通过 [@userinfobot](https://t.me/userinfobot) 获取你的 User ID。

## 🤝 贡献代码

欢迎任何形式的贡献！你可以：

1.  **Fork** 本仓库
2.  创建你的功能分支 (`git checkout -b feature/AmazingFeature`)
3.  提交你的修改 (`git commit -m 'Add some AmazingFeature'`)
4.  推送到分支 (`git push origin feature/AmazingFeature`)
5.  发起一个 **Pull Request**

## 📄 开源协议

本项目采用 [MIT License](https://choosealicense.com/licenses/mit/) 开源协议。
