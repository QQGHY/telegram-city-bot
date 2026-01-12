"""
菜单生成器 - 负责生成三级菜单的按钮布局
"""
import logging
from typing import List, Dict, Any, Optional
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

logger = logging.getLogger(__name__)


class MenuGenerator:
    """菜单生成器类"""
    
    def __init__(self, database):
        """
        初始化菜单生成器
        
        Args:
            database: CityDatabase 实例
        """
        self.db = database
    
    def generate_main_menu(self) -> InlineKeyboardMarkup:
        """
        生成主菜单 (Level 1)
        
        Returns:
            InlineKeyboardMarkup 对象
        """
        keyboard = []
        
        # 获取所有分类
        categories = self.db.get_categories()
        special_sections = self.db.get_special_sections()
        
        # 按 order 排序分类
        sorted_categories = sorted(
            categories.items(),
            key=lambda x: x[1].get('order', 999)
        )
        
        # 添加分类按钮（每行2个）
        row = []
        for category_id, category in sorted_categories:
            button = InlineKeyboardButton(
                text=category['name'],
                callback_data=f"menu:2:{category_id}"
            )
            row.append(button)
            
            if len(row) == 2:
                keyboard.append(row)
                row = []
        
        if row:  # 添加剩余按钮
            keyboard.append(row)
        
        # 按 order 排序特殊栏目
        sorted_sections = sorted(
            special_sections.items(),
            key=lambda x: x[1].get('order', 999)
        )
        
        # 添加特殊栏目按钮（每行2个）
        row = []
        for section_id, section in sorted_sections:
            button = InlineKeyboardButton(
                text=section['name'],
                callback_data=f"special:{section_id}"
            )
            row.append(button)
            
            if len(row) == 2:
                keyboard.append(row)
                row = []
        
        if row:  # 添加剩余按钮
            keyboard.append(row)
        
        return InlineKeyboardMarkup(keyboard)
    
    def generate_level2_menu(self, category_id: str) -> Optional[InlineKeyboardMarkup]:
        """
        生成二级菜单 (Level 2)
        
        Args:
            category_id: 分类ID
        
        Returns:
            InlineKeyboardMarkup 对象，如果分类不存在则返回 None
        """
        category = self.db.get_category(category_id)
        if not category:
            return None
        
        keyboard = []
        
        # 判断是否有地区层级
        if 'regions' in category:
            # 有地区层级（如海外城市）
            regions = category['regions']
            sorted_regions = sorted(
                regions.items(),
                key=lambda x: x[1].get('order', 999)
            )
            
            row = []
            for region_id, region in sorted_regions:
                button = InlineKeyboardButton(
                    text=region['name'],
                    callback_data=f"menu:3:{category_id}:{region_id}"
                )
                row.append(button)
                
                if len(row) == 2:
                    keyboard.append(row)
                    row = []
            
            if row:
                keyboard.append(row)
        
        elif 'cities' in category:
            # 没有地区层级（如一线城市、二线城市）
            cities = category['cities']
            sorted_cities = sorted(
                cities.items(),
                key=lambda x: x[1].get('order', 999)
            )
            
            row = []
            for city_id, city in sorted_cities:
                button = InlineKeyboardButton(
                    text=city['name'],
                    callback_data=f"menu:3:{category_id}:{city_id}"
                )
                row.append(button)
                
                if len(row) == 2:
                    keyboard.append(row)
                    row = []
            
            if row:
                keyboard.append(row)
        
        # 添加返回按钮
        keyboard.append([
            InlineKeyboardButton(
                text="⬅️ 返回主菜单",
                callback_data="menu:1:main"
            )
        ])
        
        return InlineKeyboardMarkup(keyboard)
    
    def generate_level3_menu(
        self,
        category_id: str,
        target_id: str,
        is_region: bool = False
    ) -> Optional[InlineKeyboardMarkup]:
        """
        生成三级菜单 (Level 3)
        
        Args:
            category_id: 分类ID
            target_id: 目标ID（地区ID或城市ID）
            is_region: 是否为地区（True=显示城市列表，False=显示频道列表）
        
        Returns:
            InlineKeyboardMarkup 对象
        """
        keyboard = []
        
        if is_region:
            # 显示地区下的城市列表
            cities = self.db.get_cities(category_id, target_id)
            if not cities:
                return None
            
            sorted_cities = sorted(
                cities.items(),
                key=lambda x: x[1].get('order', 999)
            )
            
            for city_id, city in sorted_cities:
                channels = city.get('channels', [])
                if channels:
                    # 城市有多个频道，显示城市名
                    button = InlineKeyboardButton(
                        text=city['name'],
                        callback_data=f"city:{category_id}:{target_id}:{city_id}"
                    )
                    keyboard.append([button])
            
            # 返回按钮
            keyboard.append([
                InlineKeyboardButton(
                    text="⬅️ 返回地区选择",
                    callback_data=f"menu:2:{category_id}"
                )
            ])
        
        else:
            # 显示城市的频道列表
            # 判断是否有地区层级
            category = self.db.get_category(category_id)
            if 'regions' in category:
                # 需要解析 target_id 为 region_id:city_id
                # 这种情况由 city: 回调处理
                return None
            
            # 没有地区层级，直接显示频道
            channels = self.db.get_channels(category_id, target_id)
            if not channels:
                return None
            
            for channel in channels:
                button = InlineKeyboardButton(
                    text=f"{channel['price']}",
                    url=channel['url']
                )
                keyboard.append([button])
            
            # 返回按钮
            keyboard.append([
                InlineKeyboardButton(
                    text="⬅️ 返回城市选择",
                    callback_data=f"menu:2:{category_id}"
                )
            ])
        
        return InlineKeyboardMarkup(keyboard)
    
    def generate_city_channels_menu(
        self,
        category_id: str,
        region_id: str,
        city_id: str
    ) -> Optional[InlineKeyboardMarkup]:
        """
        生成城市频道菜单（用于有地区层级的分类）
        
        Args:
            category_id: 分类ID
            region_id: 地区ID
            city_id: 城市ID
        
        Returns:
            InlineKeyboardMarkup 对象
        """
        keyboard = []
        
        channels = self.db.get_channels(category_id, city_id, region_id)
        if not channels:
            return None
        
        city = self.db.get_city(category_id, city_id, region_id)
        city_name = city['name'] if city else "城市"
        
        for channel in channels:
            button = InlineKeyboardButton(
                text=f"{city_name} {channel['price']}",
                url=channel['url']
            )
            keyboard.append([button])
        
        # 返回按钮
        keyboard.append([
            InlineKeyboardButton(
                text="⬅️ 返回城市列表",
                callback_data=f"menu:3:{category_id}:{region_id}"
            )
        ])
        
        return InlineKeyboardMarkup(keyboard)
    
    def generate_error_menu(self) -> InlineKeyboardMarkup:
        """
        生成错误菜单（当操作失败时显示）
        
        Returns:
            InlineKeyboardMarkup 对象
        """
        keyboard = [[
            InlineKeyboardButton(
                text="🏠 返回主菜单",
                callback_data="menu:1:main"
            )
        ]]
        return InlineKeyboardMarkup(keyboard)
