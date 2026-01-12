"""
命令处理器 - 处理 /start, /help 等命令
"""
import logging
from telegram import Update
from telegram.ext import ContextTypes

from bot.config import MESSAGES

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    处理 /start 命令
    
    Args:
        update: Telegram Update 对象
        context: Context 对象
    """
    user = update.effective_user
    logger.info(f"用户 {user.id} ({user.username}) 启动了 Bot")
    
    # 获取菜单生成器
    menu_generator = context.bot_data.get('menu_generator')
    if not menu_generator:
        await update.message.reply_text("系统初始化中，请稍后重试...")
        return
    
    # 生成主菜单
    keyboard = menu_generator.generate_main_menu()
    
    # 发送欢迎消息
    await update.message.reply_text(
        text=MESSAGES['welcome'],
        reply_markup=keyboard,
        parse_mode='HTML'
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    处理 /help 命令
    
    Args:
        update: Telegram Update 对象
        context: Context 对象
    """
    user = update.effective_user
    logger.info(f"用户 {user.id} ({user.username}) 请求帮助")
    
    # 获取菜单生成器
    menu_generator = context.bot_data.get('menu_generator')
    if not menu_generator:
        await update.message.reply_text("系统初始化中，请稍后重试...")
        return
    
    # 生成主菜单
    keyboard = menu_generator.generate_main_menu()
    
    # 发送帮助消息
    await update.message.reply_text(
        text=MESSAGES['help'],
        reply_markup=keyboard,
        parse_mode='HTML'
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    处理 /stats 命令（显示统计信息）
    
    Args:
        update: Telegram Update 对象
        context: Context 对象
    """
    user = update.effective_user
    logger.info(f"用户 {user.id} ({user.username}) 请求统计信息")
    
    # 获取数据库
    database = context.bot_data.get('database')
    if not database:
        await update.message.reply_text("系统初始化中，请稍后重试...")
        return
    
    # 获取统计信息
    stats = database.get_stats()
    
    stats_text = f"""
📊 <b>系统统计信息</b>

🏙️ 城市数量: {stats['total_cities']}
📺 频道数量: {stats['total_channels']}
🔖 数据版本: {stats['version']}

系统运行正常 ✅
"""
    
    await update.message.reply_text(
        text=stats_text,
        parse_mode='HTML'
    )


async def reload_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    处理 /reload 命令（重新加载数据，仅管理员）
    
    Args:
        update: Telegram Update 对象
        context: Context 对象
    """
    from bot.config import ADMIN_USER_IDS
    
    user = update.effective_user
    
    # 检查是否为管理员
    if ADMIN_USER_IDS and user.id not in ADMIN_USER_IDS:
        await update.message.reply_text("⚠️ 此命令仅限管理员使用")
        return
    
    logger.info(f"管理员 {user.id} ({user.username}) 重新加载数据")
    
    # 获取数据库
    database = context.bot_data.get('database')
    if not database:
        await update.message.reply_text("系统初始化中，请稍后重试...")
        return
    
    try:
        database.reload_data()
        stats = database.get_stats()
        
        await update.message.reply_text(
            f"✅ 数据重新加载成功！\n\n"
            f"城市数量: {stats['total_cities']}\n"
            f"频道数量: {stats['total_channels']}\n"
            f"数据版本: {stats['version']}"
        )
    except Exception as e:
        logger.error(f"重新加载数据失败: {e}")
        await update.message.reply_text(f"❌ 数据重新加载失败: {str(e)}")
