"""
Telegram Bot 主程序
"""
import logging
import sys
from pathlib import Path

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from bot.config import BOT_TOKEN, DATA_FILE, LOG_LEVEL, LOG_FILE
from bot.data.database import CityDatabase
from bot.menus.menu_generator import MenuGenerator
from bot.handlers.commands import (
    start_command,
    help_command,
    stats_command,
    reload_command,
)
from bot.handlers.callbacks import button_callback


# 配置日志
def setup_logging():
    """配置日志系统"""
    # 创建日志目录
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    # 配置日志格式
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # 配置根日志记录器
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=log_format,
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # 设置 httpx 日志级别为 WARNING（减少噪音）
    logging.getLogger('httpx').setLevel(logging.WARNING)


def main():
    """主函数"""
    # 设置日志
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 50)
    logger.info("启动 Telegram 城市频道导航机器人")
    logger.info("=" * 50)
    
    # 检查 Bot Token
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("错误: 未设置 Bot Token！")
        logger.error("请设置环境变量 TELEGRAM_BOT_TOKEN 或修改 config.py")
        sys.exit(1)
    
    # 检查数据文件
    if not DATA_FILE.exists():
        logger.error(f"错误: 数据文件不存在: {DATA_FILE}")
        sys.exit(1)
    
    try:
        # 初始化数据库
        logger.info("正在加载城市数据...")
        database = CityDatabase(DATA_FILE)
        stats = database.get_stats()
        logger.info(f"数据加载完成: {stats['total_cities']} 个城市, {stats['total_channels']} 个频道")
        
        # 初始化菜单生成器
        logger.info("正在初始化菜单生成器...")
        menu_generator = MenuGenerator(database)
        logger.info("菜单生成器初始化完成")
        
        # 创建 Application
        logger.info("正在创建 Telegram Application...")
        application = Application.builder().token(BOT_TOKEN).build()
        
        # 将数据库和菜单生成器存储到 bot_data 中
        application.bot_data['database'] = database
        application.bot_data['menu_generator'] = menu_generator
        
        # 注册命令处理器
        logger.info("正在注册命令处理器...")
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("stats", stats_command))
        application.add_handler(CommandHandler("reload", reload_command))
        
        # 注册回调查询处理器
        logger.info("正在注册回调查询处理器...")
        application.add_handler(CallbackQueryHandler(button_callback))
        
        # 启动 Bot
        logger.info("=" * 50)
        logger.info("Bot 启动成功！正在监听消息...")
        logger.info("按 Ctrl+C 停止 Bot")
        logger.info("=" * 50)
        
        # 运行 Bot（使用 polling 模式）
        application.run_polling(allowed_updates=["message", "callback_query"])
    
    except KeyboardInterrupt:
        logger.info("收到停止信号，正在关闭 Bot...")
    
    except Exception as e:
        logger.error(f"Bot 运行时发生错误: {e}", exc_info=True)
        sys.exit(1)
    
    finally:
        logger.info("Bot 已停止")


if __name__ == '__main__':
    main()
