import pygame
from core.settings import SCREEN_WIDTH, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER, UI_FONT_NAME, UI_FONT_SIZE

# Cache the font so we don't recreate it every frame
_UI_FONT = None
def ui_font():
    global _UI_FONT
    if _UI_FONT is None:
        _UI_FONT = pygame.font.SysFont(UI_FONT_NAME, UI_FONT_SIZE)
    return _UI_FONT

def center_text(surface, y):
    """Blit a text surface centered horizontally at y."""
    screen = pygame.display.get_surface()
    x = (SCREEN_WIDTH // 2) - (surface.get_width() // 2)
    screen.blit(surface, (x, y))

def draw_button(rect, label):
    """Draw a simple rounded button; returns True if hovered."""
    screen = pygame.display.get_surface()
    mouse_pos = pygame.mouse.get_pos()
    hovered = rect.collidepoint(mouse_pos)

    pygame.draw.rect(screen, BUTTON_HOVER if hovered else BUTTON_COLOR, rect, border_radius=10)

    text = ui_font().render(label, True, (255, 255, 255))
    screen.blit(text, (rect.centerx - text.get_width() // 2,
                       rect.centery - text.get_height() // 2))
    return hovered


def blit_anchor(surf, child, pos, anchor="topleft"):
    """
    Blit `child` surface at `pos` using an anchor:
    anchors: 'topleft','top','topright','left','center','right','bottomleft','bottom','bottomright'
    """
    r = child.get_rect()
    setattr(r, anchor, pos)
    surf.blit(child, r)

def panel(rect, fill=(250,246,240), border=(200,190,180), radius=12, border_w=2):
    """Draw a soft card/panel."""
    s = pygame.display.get_surface()
    pygame.draw.rect(s, fill, rect, border_radius=radius)
    if border_w:
        pygame.draw.rect(s, border, rect, width=border_w, border_radius=radius)
