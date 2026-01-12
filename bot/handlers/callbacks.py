"""
回调查询处理器 - 处理按钮点击事件
"""
import logging
from telegram import Update
from telegram.ext import ContextTypes

from bot.config import MESSAGES

logger = logging.getLogger(__name__)


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    处理按钮回调
    
    Args:
        update: Telegram Update 对象
        context: Context 对象
    """
    query = update.callback_query
    user = query.from_user
    callback_data = query.data
    
    logger.info(f"用户 {user.id} ({user.username}) 点击按钮: {callback_data}")
    
    # 确认回调（移除加载状态）
    await query.answer()
    
    # 获取必要的组件
    menu_generator = context.bot_data.get('menu_generator')
    database = context.bot_data.get('database')
    
    if not menu_generator or not database:
        await query.edit_message_text("系统初始化中，请稍后重试...")
        return
    
    try:
        # 解析回调数据
        parts = callback_data.split(':')
        action = parts[0]
        
        if action == 'menu':
            await handle_menu_callback(query, parts, menu_generator)
        
        elif action == 'city':
            await handle_city_callback(query, parts, menu_generator)
        
        elif action == 'special':
            await handle_special_callback(query, parts, database)
        
        else:
            # 无效的回调数据
            logger.warning(f"无效的回调数据: {callback_data}")
            keyboard = menu_generator.generate_main_menu()
            await query.edit_message_text(
                text=MESSAGES['invalid_callback'],
                reply_markup=keyboard,
                parse_mode='HTML'
            )
    
    except Exception as e:
        logger.error(f"处理回调时出错: {e}", exc_info=True)
        keyboard = menu_generator.generate_error_menu()
        await query.edit_message_text(
            text=MESSAGES['error'],
            reply_markup=keyboard,
            parse_mode='HTML'
        )


async def handle_menu_callback(query, parts, menu_generator) -> None:
    """
    处理菜单导航回调
    
    Args:
        query: CallbackQuery 对象
        parts: 回调数据分割后的列表
        menu_generator: MenuGenerator 实例
    """
    level = int(parts[1])
    
    if level == 1:
        # 返回主菜单
        keyboard = menu_generator.generate_main_menu()
        await query.edit_message_text(
            text=MESSAGES['welcome'],
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    elif level == 2:
        # 显示二级菜单（地区或城市列表）
        category_id = parts[2]
        category = menu_generator.db.get_category(category_id)
        
        if not category:
            keyboard = menu_generator.generate_error_menu()
            await query.edit_message_text(
                text=MESSAGES['error'],
                reply_markup=keyboard
            )
            return
        
        keyboard = menu_generator.generate_level2_menu(category_id)
        
        text = f"📍 <b>{category['name']}</b>\n\n请选择："
        
        await query.edit_message_text(
            text=text,
            reply_markup=keyboard,
            parse_mode='HTML'
        )
    
    elif level == 3:
        # 显示三级菜单
        category_id = parts[2]
        target_id = parts[3]
        
        category = menu_generator.db.get_category(category_id)
        if not category:
            keyboard = menu_generator.generate_error_menu()
            await query.edit_message_text(
                text=MESSAGES['error'],
                reply_markup=keyboard
            )
            return
        
        # 判断是否有地区层级
        is_region = 'regions' in category
        
        if is_region:
            # 显示地区下的城市列表
            region = category['regions'].get(target_id)
            if not region:
                keyboard = menu_generator.generate_error_menu()
                await query.edit_message_text(
                    text=MESSAGES['error'],
                    reply_markup=keyboard
                )
                return
            
            keyboard = menu_generator.generate_level3_menu(
                category_id, target_id, is_region=True
            )
            
            text = f"📍 <b>{category['name']} - {region['name']}</b>\n\n请选择城市："
        
        else:
            # 显示城市的频道列表
            city = menu_generator.db.get_city(category_id, target_id)
            if not city:
                keyboard = menu_generator.generate_error_menu()
                await query.edit_message_text(
                    text=MESSAGES['error'],
                    reply_markup=keyboard
                )
                return
            
            keyboard = menu_generator.generate_level3_menu(
                category_id, target_id, is_region=False
            )
            
            text = f"📍 <b>{city['name']}</b>\n\n请选择价格档位："
        
        await query.edit_message_text(
            text=text,
            reply_markup=keyboard,
            parse_mode='HTML'
        )


async def handle_city_callback(query, parts, menu_generator) -> None:
    """
    处理城市频道回调（用于有地区层级的分类）
    
    Args:
        query: CallbackQuery 对象
        parts: 回调数据分割后的列表
        menu_generator: MenuGenerator 实例
    """
    category_id = parts[1]
    region_id = parts[2]
    city_id = parts[3]
    
    city = menu_generator.db.get_city(category_id, city_id, region_id)
    if not city:
        keyboard = menu_generator.generate_error_menu()
        await query.edit_message_text(
            text=MESSAGES['error'],
            reply_markup=keyboard
        )
        return
    
    keyboard = menu_generator.generate_city_channels_menu(
        category_id, region_id, city_id
    )
    
    if not keyboard:
        keyboard = menu_generator.generate_error_menu()
        await query.edit_message_text(
            text=MESSAGES['no_channels'],
            reply_markup=keyboard
        )
        return
    
    text = f"📍 <b>{city['name']}</b>\n\n请选择价格档位："
    
    await query.edit_message_text(
        text=text,
        reply_markup=keyboard,
        parse_mode='HTML'
    )


async def handle_special_callback(query, parts, database) -> None:
    """
    处理特殊栏目回调
    
    Args:
        query: CallbackQuery 对象
        parts: 回调数据分割后的列表
        database: CityDatabase 实例
    """
    section_id = parts[1]
    section = database.get_special_section(section_id)
    
    if not section:
        await query.answer("❌ 栏目不存在", show_alert=True)
        return
    
    # 特殊栏目直接跳转到 URL
    # 由于 Telegram 限制，我们只能提示用户点击链接
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(
            text=f"🔗 进入 {section['name']}",
            url=section['url']
        )
    ], [
        InlineKeyboardButton(
            text="⬅️ 返回主菜单",
            callback_data="menu:1:main"
        )
    ]])
    
    text = f"<b>{section['name']}</b>\n\n{section.get('description', '')}\n\n点击下方按钮进入频道 👇"
    
    await query.edit_message_text(
        text=text,
        reply_markup=keyboard,
        parse_mode='HTML'
    )
