import pygame
from core.scene_manager import Scene
from core.settings import SCREEN_WIDTH, TEXT_COLOR, TITLE_FONT_NAME, TITLE_FONT_SIZE
from core.ui import center_text

class GameScene(Scene):
    def __init__(self, manager):
        self.manager = manager
        self.title_font = pygame.font.SysFont(TITLE_FONT_NAME, TITLE_FONT_SIZE)
        self.ui_font = pygame.font.SysFont(TITLE_FONT_NAME, 24)

        self.title = self.title_font.render("Shift 1", True, TEXT_COLOR)
        self.info1 = self.ui_font.render("Gameplay screen placeholder.", True, TEXT_COLOR)
        self.info2 = self.ui_font.render("Press B to go back to Title.", True, TEXT_COLOR)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_b:
            from scenes.title import TitleScene
            self.manager.switch(TitleScene(self.manager))

    def update(self, dt):
        pass

    def draw(self):
        # Different background would normally be set in main; keeping text only here
        center_text(self.title, 160)
        center_text(self.info1, 320)
        center_text(self.info2, 360)