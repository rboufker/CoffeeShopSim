# scenes/shift.py
import pygame, random
from core.scene_manager import Scene
from core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, TEXT_COLOR, TITLE_FONT_NAME, TITLE_FONT_SIZE
from core.ui import center_text, draw_button
from scenes.steam import SteamThreePhaseScene

# NEW: entities
from entities.customer import Customer
from entities.equipment.machine import Machine
# (optional) if you have Barista later:
# from entities.barista import Barista

class ShiftScene(Scene):
    def __init__(self, manager, duration_s, customers_total):
        self.manager = manager
        self.duration_s = duration_s
        self.time_left = duration_s
        self.money = 0.0
        self.served = 0
        self.missed = 0

        # NEW: keep your machine (model can come from saved profile)
        self.machine = Machine("Wood Machine I")
        # optional later:
        # self.barista = Barista()

        self.font_title = pygame.font.SysFont(TITLE_FONT_NAME, TITLE_FONT_SIZE)
        self.font_ui = pygame.font.SysFont(TITLE_FONT_NAME, 24)

        self.btn_rect = pygame.Rect(0, 0, 260, 70)
        self.btn_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 140)

        self.customers_total = customers_total
        self.current_customer = None
        self.spawn_next_customer()

        self.shift_over = False
        self.end_info = None

    # --- helpers ---
    def spawn_next_customer(self):
        # NEW: use your entity (it creates its own Drink with base_price)
        self.current_customer = Customer()

    def update(self, dt):
        if self.shift_over:
            return

        self.time_left = max(0.0, self.time_left - dt)

        if self.current_customer:
            c = self.current_customer
            c.update(dt)  # lets Customer handle patience & mood internally
            if c.is_gone():
                self.missed += 1
                self.spawn_next_customer()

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
                from scenes.title import TitleScene
                self.manager.switch(TitleScene(self.manager))
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_rect.collidepoint(event.pos) and self.current_customer:
                shift_ref = self
                cust = self.current_customer
                drink = cust.drink

                def on_finish(score):
                    # store quality on the Drink
                    drink.set_quality(score)

                    # payout now comes from Drink.payout()
                    patience_ratio = max(0.0, min(1.0, cust.patience_left / cust.patience))
                    # tips_bonus from barista later if you add it
                    money_delta, served_flag = drink.payout(patience_ratio, tips_bonus=0.0)

                    if served_flag:
                        shift_ref.money += money_delta
                        shift_ref.served += 1
                    else:
                        shift_ref.missed += 1

                    shift_ref.spawn_next_customer()
                    shift_ref.manager.switch(shift_ref)

                # Pass machine tuning into Steam scene
                # (Steam scene will accept `machine` and adjust its own params)
                self.manager.switch(SteamThreePhaseScene(self.manager, on_finish, machine=self.machine))

    def draw(self):
        screen = pygame.display.get_surface()
        screen.fill((230, 235, 240))

        # Regions
        M, G = 48, 24
        header_y = M
        left_x   = M
        right_x  = SCREEN_WIDTH - M - 260
        content_y = 200
        actions_y = SCREEN_HEIGHT - 140

        title = self.font_title.render("Shift", True, TEXT_COLOR)
        from core.ui import blit_anchor, panel, draw_button
        blit_anchor(screen, title, (SCREEN_WIDTH//2, header_y), "midtop")

        left_box = pygame.Rect(left_x, header_y+70, 260, 120)
        right_box = pygame.Rect(right_x, header_y+70, 260, 120)
        panel(left_box); panel(right_box)

        timer_text = self.font_ui.render(f"Time: {int(self.time_left)}s", True, TEXT_COLOR)
        money_text = self.font_ui.render(f"Money: €{self.money:.2f}", True, TEXT_COLOR)
        blit_anchor(screen, timer_text, (left_box.left+16, left_box.top+14), "topleft")
        blit_anchor(screen, money_text, (left_box.left+16, left_box.top+14+28), "topleft")

        served_text = self.font_ui.render(f"Served: {self.served}", True, TEXT_COLOR)
        missed_text = self.font_ui.render(f"Missed: {self.missed}", True, TEXT_COLOR)
        blit_anchor(screen, served_text, (right_box.left+16, right_box.top+14), "topleft")
        blit_anchor(screen, missed_text, (right_box.left+16, right_box.top+14+28), "topleft")

        card = pygame.Rect(0, 0, 540, 140)
        card.center = (SCREEN_WIDTH//2, content_y + card.height//2)
        panel(card)

        if self.current_customer:
            c = self.current_customer
            order_text = self.font_ui.render(f"Order: {c.drink.kind}", True, TEXT_COLOR)
            blit_anchor(screen, order_text, (card.centerx, card.top+16), "midtop")

            bar_w, bar_h = card.width-64, 18
            bar_x = card.centerx - bar_w//2
            bar_y = card.top + 60
            pygame.draw.rect(screen, (210,210,210), (bar_x, bar_y, bar_w, bar_h), border_radius=6)
            pct = max(0.0, c.patience_left / c.patience)
            pygame.draw.rect(screen, (120,190,120), (bar_x, bar_y, int(bar_w*pct), bar_h), border_radius=6)
        else:
            info = self.font_ui.render("No current customer.", True, TEXT_COLOR)
            blit_anchor(screen, info, (card.centerx, card.centery), "center")

        self.btn_rect.center = (SCREEN_WIDTH//2, actions_y)
        draw_button(self.btn_rect, "Steam Milk" if (self.current_customer and not self.shift_over) else "Waiting...")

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
