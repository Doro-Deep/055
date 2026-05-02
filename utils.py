import pygame
import os
import sys


class FontManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._fonts = {}
        self._default_font_name = self._get_system_chinese_font()
    
    def _get_system_chinese_font(self):
        chinese_fonts = [
            "Microsoft YaHei",
            "SimHei",
            "SimSun",
            "KaiTi",
            "FangSong",
            "PingFang SC",
            "Heiti TC",
            "Noto Sans CJK SC",
            "WenQuanYi Micro Hei",
            "simsun",
            "msyh",
            "simhei",
        ]
        
        for font_name in chinese_fonts:
            try:
                if pygame.font.match_font(font_name):
                    return font_name
            except:
                continue
        
        return None
    
    def get_font(self, size, bold=False, italic=False):
        key = (size, bold, italic)
        
        if key not in self._fonts:
            try:
                if self._default_font_name:
                    font_path = pygame.font.match_font(self._default_font_name)
                    if font_path:
                        self._fonts[key] = pygame.font.Font(font_path, size)
                        if bold:
                            self._fonts[key].set_bold(True)
                        if italic:
                            self._fonts[key].set_italic(True)
                        return self._fonts[key]
            except:
                pass
            
            try:
                self._fonts[key] = pygame.font.SysFont(
                    self._default_font_name or "arial", 
                    size, 
                    bold, 
                    italic
                )
            except:
                self._fonts[key] = pygame.font.Font(None, size)
        
        return self._fonts[key]
    
    def render_text(self, text, size, color, bold=False, italic=False):
        font = self.get_font(size, bold, italic)
        try:
            return font.render(text, True, color)
        except:
            fallback_font = pygame.font.Font(None, size)
            return fallback_font.render(str(text), True, color)


def draw_pixel_text(surface, text, x, y, color, scale=3):
    pixel_patterns = {
        '0': ['  ##  ', ' #  # ', '#  # #', '# #  #', ' #  # ', '  ##  '],
        '1': ['  #   ', ' ##   ', '  #   ', '  #   ', '  #   ', ' ###  '],
        '2': ['  ##  ', ' #  # ', '   #  ', '  #   ', ' #    ', ' #### '],
        '3': ['  ##  ', ' #  # ', '   #  ', '  ##  ', '    # ', '  ##  '],
        '4': ['   #  ', '  ##  ', ' # #  ', '####  ', '   #  ', '   #  '],
        '5': [' #### ', ' #    ', ' ###  ', '    # ', ' #  # ', '  ##  '],
        '6': ['  ##  ', ' #    ', ' ###  ', ' #  # ', ' #  # ', '  ##  '],
        '7': [' #### ', '    # ', '   #  ', '  #   ', ' #    ', ' #    '],
        '8': ['  ##  ', ' #  # ', '  ##  ', ' #  # ', ' #  # ', '  ##  '],
        '9': ['  ##  ', ' #  # ', ' #  # ', '  ### ', '    # ', '  ##  '],
        ':': ['      ', '  ##  ', '  ##  ', '      ', '  ##  ', '  ##  '],
        '!': ['  ##  ', '  ##  ', '  ##  ', '  ##  ', '      ', '  ##  '],
        '?': ['  ##  ', ' #  # ', '   #  ', '  #   ', '      ', '  #   '],
        '-': ['      ', '      ', ' #### ', '      ', '      ', '      '],
        '+': ['      ', '   #  ', ' #### ', '   #  ', '      ', '      '],
        '=': ['      ', ' #### ', '      ', ' #### ', '      ', '      '],
    }
    
    current_x = x
    spacing = 6 * scale
    
    for char in text.upper():
        if char == ' ':
            current_x += spacing
            continue
        
        if char in pixel_patterns:
            pattern = pixel_patterns[char]
            for row_idx, row in enumerate(pattern):
                for col_idx, pixel in enumerate(row):
                    if pixel == '#':
                        pygame.draw.rect(
                            surface,
                            color,
                            (
                                current_x + col_idx * scale,
                                y + row_idx * scale,
                                scale,
                                scale
                            )
                        )
            current_x += spacing
        else:
            font = pygame.font.Font(None, 16 * scale)
            char_surface = font.render(char, True, color)
            surface.blit(char_surface, (current_x, y))
            current_x += char_surface.get_width() + 2


def get_text_width(text, scale=3):
    spacing = 6 * scale
    total_width = 0
    for char in text:
        if char == ' ':
            total_width += spacing
        else:
            total_width += spacing
    return total_width
