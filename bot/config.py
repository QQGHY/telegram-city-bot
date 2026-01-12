"""
Telegram Bot 配置文件
"""
import os
from pathlib import Path

# Bot Token (从环境变量读取)
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据文件路径
DATA_FILE = PROJECT_ROOT / "cities_data.json"

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = PROJECT_ROOT / "logs" / "bot.log"

# Bot 配置
BOT_CONFIG = {
    "parse_mode": "HTML",
    "disable_web_page_preview": True,
}

# 按钮配置
BUTTON_CONFIG = {
    "max_buttons_per_row": 2,  # 每行最多按钮数
    "max_buttons_per_page": 20,  # 每页最多按钮数
}

# 回调数据前缀
CALLBACK_PREFIX = {
    "menu": "menu",
    "channel": "channel",
    "special": "special",
    "page": "page",
}

# 消息文本
MESSAGES = {
    "welcome": """
🎉 <b>欢迎使用城市频道导航机器人！</b>

本机器人为您提供全球 100+ 城市频道的智能导航服务。

📍 <b>覆盖区域：</b>
• 🌍 海外城市：北美、欧洲、澳洲、日韩、东南亚
• 🏙️ 一线城市：北京、上海、深圳、杭州、广州
• 🏘️ 二线城市：成都、武汉、西安、南京等
• 🎯 特区海外：香港、澳门、台湾

💎 <b>特色服务：</b>
• 私人定制
• 公告评价
• 官方入口
• 会员指南

请选择您感兴趣的分类开始浏览 👇
""",
    "help": """
❓ <b>使用帮助</b>

<b>基本操作：</b>
• 点击按钮进行导航
• 使用"返回"按钮回到上一级
• 使用 /start 命令返回主菜单

<b>导航流程：</b>
1️⃣ 选择主分类（如：海外城市）
2️⃣ 选择地区/城市（如：北美）
3️⃣ 选择具体城市和价格档位
4️⃣ 点击后自动跳转到对应频道

<b>常用命令：</b>
/start - 显示主菜单
/help - 显示帮助信息

如有问题，请联系管理员 👨‍💼
""",
    "error": "❌ 操作失败，请重试或使用 /start 返回主菜单",
    "loading": "⏳ 加载中...",
    "no_channels": "暂无可用频道",
    "invalid_callback": "⚠️ 无效的操作，已返回主菜单",
}

# 管理员配置（可选）
ADMIN_USER_IDS = [
    # 在此添加管理员的 Telegram User ID
    # 123456789,
]

# 速率限制配置
RATE_LIMIT = {
    "enabled": True,
    "max_requests": 10,  # 每分钟最多请求数
    "window_seconds": 60,  # 时间窗口（秒）
}

# 统计功能配置
STATS_ENABLED = True

# 数据库配置（可选，用于持久化存储）
DATABASE_CONFIG = {
    "enabled": False,
    "type": "sqlite",  # sqlite, mysql, postgresql
    "path": PROJECT_ROOT / "data" / "bot.db",
}
