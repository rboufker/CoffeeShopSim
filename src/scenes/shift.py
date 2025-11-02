# scenes/shift.py
import pygame
import random
from core.scene_manager import Scene
from core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, TEXT_COLOR, TITLE_FONT_NAME, TITLE_FONT_SIZE
from core.ui import center_text, draw_button
from scenes.steam import SteamThreePhaseScene

def compute_payout_from_score(score, base_price, patience_ratio):
    if score < 30:
        return (0.0, False)  # customer refuses
    elif score < 50:
        return (round(base_price * 0.3, 2), True)
    elif score < 80:
        return (round(base_price, 2), True)
    elif score < 95:
        tip = (score - 80) / 15.0 * 1.5
        tip *= (0.5 + 0.5 * patience_ratio)
        return (round(base_price + tip, 2), True)
    else:
        tip = 2.5 * (0.6 + 0.4 * patience_ratio)
        return (round(base_price + tip, 2), True)

class ShiftScene(Scene):
    def __init__(self, manager, duration_s, customers_total):
        self.manager = manager
        self.duration_s = duration_s
        self.time_left = duration_s
        self.money = 0.0
        self.served = 0
        self.missed = 0
        self.font_title = pygame.font.SysFont(TITLE_FONT_NAME, TITLE_FONT_SIZE)
        self.font_ui = pygame.font.SysFont(TITLE_FONT_NAME, 24)

        # “Make Drink” button
        self.btn_rect = pygame.Rect(0, 0, 260, 70)
        self.btn_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 140)

        # Simple customer queue
        self.customers_total = customers_total
        self.current_customer = None
        self.spawn_next_customer()

        # End state
        self.shift_over = False
        self.end_info = None

    # --- helpers ---
    def spawn_next_customer(self):
        # Basic customer with patience and a base order
        order = random.choice(["Espresso", "Latte", "Cappuccino"])
        base_price = {"Espresso": 3.0, "Latte": 4.0, "Cappuccino": 4.0}[order]
        # patience in seconds
        patience = random.randint(10, 18)
        self.current_customer = {
            "order": order,
            "base_price": base_price,
            "patience": patience,
            "patience_left": patience
        }



    def serve_customer(self):
        if not self.current_customer:
            return
        # Placeholder scoring: small RNG tip + small speed bonus if patience still high
        c = self.current_customer
        tip = random.uniform(0.0, 2.5)
        speed_bonus = 0.5 if c["patience_left"] > (0.6 * c["patience"]) else 0.0
        payout = c["base_price"] + tip + speed_bonus
        self.money += round(payout, 2)
        self.served += 1
        self.spawn_next_customer()

    def update(self, dt):
        if self.shift_over:
            return

        # countdown
        self.time_left = max(0.0, self.time_left - dt)

        # patience decay
        if self.current_customer:
            self.current_customer["patience_left"] -= dt
            if self.current_customer["patience_left"] <= 0:
                self.missed += 1
                self.spawn_next_customer()

        # end condition
        if self.time_left <= 0 and not self.shift_over:
            self.shift_over = True
            self.end_info = {
                "earned": self.money,
                "served": self.served,
                "missed": self.missed,
                "orders": self.customers_total
            }


    def handle_event(self, event):
        if self.shift_over:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                # Lazy import to avoid circular dependency
                from scenes.title import TitleScene
                self.manager.switch(TitleScene(self.manager))
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_rect.collidepoint(event.pos) and self.current_customer:
                shift_ref = self
                c = self.current_customer

                def on_finish(score):
                    patience_ratio = max(0.0, min(1.0, c["patience_left"] / c["patience"]))
                    money_delta, served_flag = compute_payout_from_score(score, c["base_price"], patience_ratio)
                    if served_flag:
                        shift_ref.money += money_delta
                        shift_ref.served += 1
                    else:
                        shift_ref.missed += 1
                    shift_ref.spawn_next_customer()
                    shift_ref.manager.switch(shift_ref)

                self.manager.switch(SteamThreePhaseScene(self.manager, on_finish))



    def draw(self):
    
        screen = pygame.display.get_surface()
        screen.fill((230, 235, 240))  # single scene bg

        # Regions
        M, G = 48, 24
        header_y = M
        left_x   = M
        right_x  = SCREEN_WIDTH - M - 260
        content_y = 200
        actions_y = SCREEN_HEIGHT - 140

        # Header
        title = self.font_title.render("Shift", True, TEXT_COLOR)
        from core.ui import blit_anchor, panel, draw_button
        blit_anchor(screen, title, (SCREEN_WIDTH//2, header_y), "midtop")

        # HUD panels
        left_box = pygame.Rect(left_x, header_y+70, 260, 120)
        right_box = pygame.Rect(right_x, header_y+70, 260, 120)
        panel(left_box); panel(right_box)

        # Left HUD text
        timer_text = self.font_ui.render(f"Time: {int(self.time_left)}s", True, TEXT_COLOR)
        money_text = self.font_ui.render(f"Money: €{self.money:.2f}", True, TEXT_COLOR)
        blit_anchor(screen, timer_text, (left_box.left+16, left_box.top+14), "topleft")
        blit_anchor(screen, money_text, (left_box.left+16, left_box.top+14+28), "topleft")

        # Right HUD text
        served_text = self.font_ui.render(f"Served: {self.served}", True, TEXT_COLOR)
        missed_text = self.font_ui.render(f"Missed: {self.missed}", True, TEXT_COLOR)
        blit_anchor(screen, served_text, (right_box.left+16, right_box.top+14), "topleft")
        blit_anchor(screen, missed_text, (right_box.left+16, right_box.top+14+28), "topleft")

        # Customer card (center panel)
        card = pygame.Rect(0, 0, 540, 140)
        card.center = (SCREEN_WIDTH//2, content_y + card.height//2)
        panel(card)

        if self.current_customer:
            c = self.current_customer
            order_text = self.font_ui.render(f"Order: {c['order']}", True, TEXT_COLOR)
            blit_anchor(screen, order_text, (card.centerx, card.top+16), "midtop")

            # Patience bar inside card
            bar_w, bar_h = card.width-64, 18
            bar_x = card.centerx - bar_w//2
            bar_y = card.top + 60
            # bg
            pygame.draw.rect(screen, (210,210,210), (bar_x, bar_y, bar_w, bar_h), border_radius=6)
            # fill
            pct = max(0.0, c["patience_left"]/c["patience"])
            pygame.draw.rect(screen, (120,190,120), (bar_x, bar_y, int(bar_w*pct), bar_h), border_radius=6)
        else:
            info = self.font_ui.render("No current customer.", True, TEXT_COLOR)
            blit_anchor(screen, info, (card.centerx, card.centery), "center")

        # Action button region
        self.btn_rect.center = (SCREEN_WIDTH//2, actions_y)
        draw_button(self.btn_rect, "Make Drink" if (self.current_customer and not self.shift_over) else "Waiting...")

    

        # End-of-shift overlay
        if self.shift_over and self.end_info:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))

            box = pygame.Rect(0, 0, 520, 280)
            box.center = (SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
            pygame.draw.rect(screen, (250, 246, 240), box, border_radius=16)
            pygame.draw.rect(screen, (200, 190, 180), box, width=2, border_radius=16)

            y = box.top + 22
            headline = self.font_title.render("Shift Complete!", True, TEXT_COLOR)
            screen.blit(headline, (box.centerx - headline.get_width()//2, y))
            y += 80

            lines = [
                f"Earnings: €{self.end_info['earned']:.2f}",
                f"Served: {self.end_info['served']} / {self.end_info['served'] + self.end_info['missed']}",
                f"Missed: {self.end_info['missed']}",
                "Press Enter to return"
            ]
            for line in lines:
                t = self.font_ui.render(line, True, TEXT_COLOR)
                screen.blit(t, (box.centerx - t.get_width()//2, y))
                y += 34
