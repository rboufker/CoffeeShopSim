# scenes/title.py
import pygame
from core.scene_manager import Scene
from core.settings import SCREEN_WIDTH, TEXT_COLOR, TITLE_FONT_NAME, TITLE_FONT_SIZE
from core.ui import center_text, draw_button
from scenes.shift import ShiftScene   

class TitleScene(Scene):
    def __init__(self, manager):
        self.manager = manager
        self.title_font = pygame.font.SysFont(TITLE_FONT_NAME, TITLE_FONT_SIZE)
        self.ui_font = pygame.font.SysFont(TITLE_FONT_NAME, 24)

        self.title = self.title_font.render("Coffee Game", True, TEXT_COLOR)
        self.info  = self.ui_font.render("Press ESC to quit", True, TEXT_COLOR)

        self.button_rect = pygame.Rect(0, 0, 300, 80)
        self.button_rect.center = (SCREEN_WIDTH // 2, 500)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.button_rect.collidepoint(event.pos):
                # Start a 60s shift with 5 customers (tweak if you want)
                self.manager.switch(ShiftScene(self.manager, duration_s=15, customers_total=5))

    def update(self, dt):
        pass

    def draw(self):
        center_text(self.title, 180)
        draw_button(self.button_rect, "Start Game")
        center_text(self.info, 600)
