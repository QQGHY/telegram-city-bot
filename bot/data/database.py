"""
数据访问层 - 负责加载和管理城市数据
"""
import json
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class CityDatabase:
    """城市数据库管理类"""
    
    def __init__(self, data_file: Path):
        """
        初始化数据库
        
        Args:
            data_file: 数据文件路径
        """
        self.data_file = data_file
        self.data: Dict[str, Any] = {}
        self.load_data()
    
    def load_data(self) -> None:
        """从 JSON 文件加载数据"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            logger.info(f"成功加载数据文件: {self.data_file}")
            logger.info(f"数据统计: {self.get_stats()}")
        except FileNotFoundError:
            logger.error(f"数据文件不存在: {self.data_file}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"JSON 解析错误: {e}")
            raise
    
    def reload_data(self) -> None:
        """重新加载数据（用于动态更新）"""
        self.load_data()
    
    def get_stats(self) -> Dict[str, int]:
        """获取数据统计信息"""
        metadata = self.data.get('metadata', {})
        return {
            'total_cities': metadata.get('total_cities', 0),
            'total_channels': metadata.get('total_channels', 0),
            'version': metadata.get('version', 'unknown'),
        }
    
    def get_categories(self) -> Dict[str, Any]:
        """获取所有主分类"""
        return self.data.get('categories', {})
    
    def get_category(self, category_id: str) -> Optional[Dict[str, Any]]:
        """
        获取指定分类
        
        Args:
            category_id: 分类ID (overseas, tier1, tier2, special_overseas)
        
        Returns:
            分类数据字典，如果不存在则返回 None
        """
        return self.data.get('categories', {}).get(category_id)
    
    def get_regions(self, category_id: str) -> Optional[Dict[str, Any]]:
        """
        获取指定分类下的所有地区
        
        Args:
            category_id: 分类ID
        
        Returns:
            地区数据字典，如果不存在则返回 None
        """
        category = self.get_category(category_id)
        if category:
            return category.get('regions', category.get('cities'))
        return None
    
    def get_cities(self, category_id: str, region_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        获取城市列表
        
        Args:
            category_id: 分类ID
            region_id: 地区ID（可选，如果分类有地区层级）
        
        Returns:
            城市数据字典
        """
        category = self.get_category(category_id)
        if not category:
            return None
        
        # 如果有地区层级（如海外城市）
        if region_id and 'regions' in category:
            region = category['regions'].get(region_id)
            if region:
                return region.get('cities')
        
        # 如果没有地区层级（如一线城市、二线城市）
        return category.get('cities')
    
    def get_city(self, category_id: str, city_id: str, region_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        获取指定城市
        
        Args:
            category_id: 分类ID
            city_id: 城市ID
            region_id: 地区ID（可选）
        
        Returns:
            城市数据字典
        """
        cities = self.get_cities(category_id, region_id)
        if cities:
            return cities.get(city_id)
        return None
    
    def get_channels(self, category_id: str, city_id: str, region_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取指定城市的所有频道
        
        Args:
            category_id: 分类ID
            city_id: 城市ID
            region_id: 地区ID（可选）
        
        Returns:
            频道列表
        """
        city = self.get_city(category_id, city_id, region_id)
        if city:
            return city.get('channels', [])
        return []
    
    def get_special_sections(self) -> Dict[str, Any]:
        """获取特殊栏目（私人定制、公告评价等）"""
        return self.data.get('special_sections', {})
    
    def get_special_section(self, section_id: str) -> Optional[Dict[str, Any]]:
        """
        获取指定特殊栏目
        
        Args:
            section_id: 栏目ID (custom, announcements, official, guide)
        
        Returns:
            栏目数据字典
        """
        return self.data.get('special_sections', {}).get(section_id)
    
    def search_city(self, keyword: str) -> List[Dict[str, Any]]:
        """
        搜索城市（按名称）
        
        Args:
            keyword: 搜索关键词
        
        Returns:
            匹配的城市列表
        """
        results = []
        keyword_lower = keyword.lower()
        
        for category_id, category in self.get_categories().items():
            # 处理有地区层级的分类
            if 'regions' in category:
                for region_id, region in category['regions'].items():
                    cities = region.get('cities', {})
                    for city_id, city in cities.items():
                        if (keyword_lower in city['name'].lower() or 
                            keyword_lower in city.get('name_en', '').lower()):
                            results.append({
                                'category_id': category_id,
                                'region_id': region_id,
                                'city_id': city_id,
                                'city': city,
                            })
            # 处理没有地区层级的分类
            elif 'cities' in category:
                cities = category['cities']
                for city_id, city in cities.items():
                    if (keyword_lower in city['name'].lower() or 
                        keyword_lower in city.get('name_en', '').lower()):
                        results.append({
                            'category_id': category_id,
                            'region_id': None,
                            'city_id': city_id,
                            'city': city,
                        })
        
        return results
    
    def validate_callback_data(self, callback_data: str) -> bool:
        """
        验证回调数据的有效性
        
        Args:
            callback_data: 回调数据字符串
        
        Returns:
            是否有效
        """
        try:
            parts = callback_data.split(':')
            action = parts[0]
            
            if action == 'menu':
                level = int(parts[1])
                if level == 1:
                    return parts[2] == 'main'
                elif level == 2:
                    category_id = parts[2]
                    return self.get_category(category_id) is not None
                elif level == 3:
                    category_id = parts[2]
                    if len(parts) == 4:
                        # 没有地区层级
                        city_id = parts[3]
                        return self.get_city(category_id, city_id) is not None
                    elif len(parts) == 5:
                        # 有地区层级
                        region_id = parts[3]
                        return self.get_regions(category_id) is not None
            
            elif action == 'channel':
                # 频道链接不需要验证
                return True
            
            elif action == 'special':
                section_id = parts[1]
                return self.get_special_section(section_id) is not None
            
            return False
        except (IndexError, ValueError):
            return False
