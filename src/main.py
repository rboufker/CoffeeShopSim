import sys
import pygame

from core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, BG_COLOR
from core.scene_manager import SceneManager
from scenes.title import TitleScene

def main():
    pygame.init()

    # Window
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Coffee Game")
    clock = pygame.time.Clock()

    # Scene manager + first scene
    manager = SceneManager()
    manager.switch(TitleScene(manager))

    running = True
    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            else:
                manager.handle_event(event)

        manager.update(dt)

        screen.fill(BG_COLOR)
        manager.draw()
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
