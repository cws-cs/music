#!/usr/bin/env python3
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'words_api.settings')
django.setup()

from apps.music.models import Category

def update_category_icons():
    icon_map = {
        '流行': '🎵',
        '古风': '🎸',
        '轻音乐': '🎧',
        '治愈': '💖',
        '电子': '⚡',
        '摇滚': '🥁',
        '民谣': '🎻',
        '经典': '💿',
    }
    
    for name, icon in icon_map.items():
        try:
            category = Category.objects.get(name=name)
            category.icon = icon
            category.save()
            print(f"更新分类 {name}: {icon}")
        except Category.DoesNotExist:
            print(f"分类 {name} 不存在")

if __name__ == "__main__":
    update_category_icons()
    print("\n分类图标更新完成!")
