# scenes/steam.py
import pygame, math
from core.scene_manager import Scene
from core.settings import SCREEN_WIDTH, SCREEN_HEIGHT, TEXT_COLOR, TITLE_FONT_NAME, TITLE_FONT_SIZE

class SteamThreePhaseScene(Scene):
    """
    Three presses:
      1) AIRING (near surface) -> builds air_amount (0..1)
      2) SUBMERGED (under wand) -> pops bubbles, heats milk
      3) FINISH -> compute score and return

    Core state:
      - air_amount: how much air you incorporated during phase 1
      - bubble_level: starts at air_amount when you submerge, then decays in phase 2
      - temp_c: milk temperature (rises in phase 2, slight cool otherwise)
    """

    def __init__(self, manager, on_finish, machine=None):
        self.manager = manager
        self.on_finish = on_finish
        self.machine = machine  
        # fonts
        self.font_header = pygame.font.SysFont(TITLE_FONT_NAME, max(28, TITLE_FONT_SIZE - 16))
        self.font_ui = pygame.font.SysFont(TITLE_FONT_NAME, 24)

        # phases: 'idle' -> 'airing' -> 'submerged' -> 'done'
        self.phase = 'idle'
        self.phase_time = 0.0

        # inputs / click handling
        self.wait_clear = any(pygame.mouse.get_pressed())  # ignore carried click
        self.click_cooldown = 0.0   

        # sim variables
        self.air_amount = 0.0        # 0..1
        self.bubble_level = 0.0      # 0..1
        self.temp_c = 20.0           # start temp
        self.max_temp_c = 20.0

        # -------- tuning (slow + friendly) --------
        self.TIME_SCALE   = 0.6   # global slow-down

        # AIRING dynamics
        self.AIR_RATE     = 0.12  # eased growth per second (toward 1.0)

        # SUBMERGED dynamics
        self.BUBBLE_POP_K = 0.22  # multiplicative pop (fast when high, slow near zero)
        self.TEMP_RISE    = 12.0  # °C/s while submerged (eased with git init)

        # Cooling
        self.TEMP_COOL    = 2.5   # °C/s when not submerged

        # Temperature targets
        self.TEMP_MIN     = 50.0  # below = too cold
        self.TEMP_TARGET  = 60.0  # sweet spot
        self.TEMP_MAX     = 70.0  # above = too hot (penalty)
        self.TEMP_HARSH   = 80.0  # harsh fail if exceeded

        # Phase minimum times (debounce speed-clicking)
        self.MIN_AIR_TIME = 1.2   # must air at least this long before submerge
        self.MIN_SUB_TIME = 2.0   # must submerge at least this long before finish

        # scoring weights
        self.W_AIR = 0.35
        self.W_BUB = 0.25
        self.W_TMP = 0.40

        # air target range (not too little / not too much)
        self.AIR_IDEAL   = 0.35
        self.AIR_OK_LOW  = 0.20
        self.AIR_OK_HIGH = 0.55

        # Final microfoam target (not zero!)
        self.BUBBLE_TARGET   = 0.15   # ideal final bubble level (smooth/creamy)
        self.BUBBLE_OK_LOW   = 0.08   # acceptable band lower bound
        self.BUBBLE_OK_HIGH  = 0.22   # acceptable band upper bound
        
        # NEW: apply machine tuning if provided
        self.show_hints = True
        if self.machine is not None:
            adj = self.machine.adjust_steam_params({
                "TEMP_RISE": self.TEMP_RISE,
                "BUBBLE_POP_K": self.BUBBLE_POP_K,
            })
            self.TEMP_RISE = adj["TEMP_RISE"]
            self.BUBBLE_POP_K = adj["BUBBLE_POP_K"]

            # optional: tie on-screen helper to machine feature
            if hasattr(self.machine, "spec"):
                self.show_hints = bool(getattr(self.machine.spec, "ui_hints", True))

                
    # ---------- scoring ----------
    def _score_air(self, a):
        # gentler bell-ish curve around AIR_IDEAL
        dist = abs(a - self.AIR_IDEAL)
        score = max(0.0, 100.0 - (dist * 100.0 * 1.6))
        if a < self.AIR_OK_LOW or a > self.AIR_OK_HIGH:
            score *= 0.8
            
        return score

    def _score_bubbles(self, b):

        b = max(0.0, min(1.0, b))
        # distance from target
        dist = abs(b - self.BUBBLE_TARGET)

        # smooth bell-ish curve centered on target
        # Within ~0.03 it's near-perfect; falls off more gently than linear
        base = max(0.0, 100.0 - (dist * 100.0 * 2.0))

        # extra penalty if clearly outside acceptable band (too flat or too foamy)
        if b < self.BUBBLE_OK_LOW or b > self.BUBBLE_OK_HIGH:
            base *= 0.75

        return base

    def _score_temp(self, t):
        if t >= self.TEMP_HARSH or t < self.TEMP_MIN - 5:
            return 0.0
        if t <= self.TEMP_TARGET:
            span = (self.TEMP_TARGET - self.TEMP_MIN)
            return max(0.0, 100.0 * (t - self.TEMP_MIN) / max(1.0, span))
        else:
            span = (self.TEMP_MAX - self.TEMP_TARGET)
            return max(0.0, 100.0 * (self.TEMP_MAX - t) / max(1.0, span)) * 0.9  # softer drop-off

    def _final_score(self):
        air_s = self._score_air(self.air_amount)
        bub_s = self._score_bubbles(self.bubble_level)
        tmp_s = self._score_temp(self.temp_c)
        raw = self.W_AIR * air_s + self.W_BUB * bub_s + self.W_TMP * tmp_s
        if self.max_temp_c >= self.TEMP_HARSH:
            raw *= 0.4  # harsh overheat penalty
        return int(max(0.0, min(100.0, raw)))

    # ---------- input ----------
    def handle_event(self, e):
        # ignore the mouse-up from the previous scene
        if self.wait_clear:
            if e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                self.wait_clear = False
            return

        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            self.on_finish(0)
            return

        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            # simple debounce so one click can't skip two phases
            if self.click_cooldown > 0.0:
                return

            if self.phase == 'idle':
                self.phase = 'airing'
                self.phase_time = 0.0

            elif self.phase == 'airing':
                # Advance even if not "ready" yet.
                self.phase = 'submerged'
                self.bubble_level = self.air_amount
                self.phase_time = 0.0

            elif self.phase == 'submerged':
                # Finish anytime; finishing early likely means low temp/bubbles left → bad score.
                score = self._final_score()
                self.phase = 'done'
                self.on_finish(score)
                return

            # brief cooldown to avoid accidental double-advance
            self.click_cooldown = 0.15


    # ---------- sim ----------
    def update(self, dt):
        dt *= self.TIME_SCALE
        self.phase_time += dt
        if self.click_cooldown > 0.0:
            self.click_cooldown = max(0.0, self.click_cooldown - dt)

        if self.phase == 'airing':
            # ease-in toward 1.0 (fast early, slower later)
            self.air_amount += self.AIR_RATE * (1.0 - self.air_amount) * dt
            self.air_amount = min(1.0, self.air_amount)
            # slight cool drift
            self.temp_c = max(20.0, self.temp_c - self.TEMP_COOL * 0.2 * dt)

        elif self.phase == 'submerged':
            # multiplicative bubble pop (never negative, slows near 0)
            self.bubble_level -= self.BUBBLE_POP_K * self.bubble_level * dt
            self.bubble_level = max(0.0, self.bubble_level)
            # eased heating: strong when cold, gentle near hot
            t_norm = max(0.0, min(1.0, (self.temp_c - 20.0) / 60.0))  # 20..80C -> 0..1
            heat_factor = 0.6 + 0.4 * (1.0 - t_norm) 
            self.temp_c += self.TEMP_RISE * heat_factor * dt
            if self.temp_c > self.max_temp_c:
                self.max_temp_c = self.temp_c  # record peak temperature once


        else:
            # idle/done: slow cool
            self.temp_c = max(20.0, self.temp_c - self.TEMP_COOL * dt)

    # ---------- minimal readout UI ----------
    def draw(self):
        s = pygame.display.get_surface()
        s.fill((235, 232, 226))

        # --- HEADER ---
        y = 80  # starting Y position
        line_gap = 40  # space between header lines

        title = self.font_header.render("Milk Steaming", True, TEXT_COLOR)
        s.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, y))
        y += line_gap

        phase_text = self.font_ui.render(f"Phase: {self.phase.upper()}", True, TEXT_COLOR)
        s.blit(phase_text, (SCREEN_WIDTH//2 - phase_text.get_width()//2, y))
        y += line_gap

        lines = {
            'idle':      "Click to start: AIR IN (stretch).",
            'airing':    "Click to SUBMERGE when air looks right.",
            'submerged': "Click to FINISH when temp is right & bubbles popped.",
            'done':      "Done."
        }
        info = self.font_ui.render(lines[self.phase], True, TEXT_COLOR)
        s.blit(info, (SCREEN_WIDTH//2 - info.get_width()//2, y))

        # --- READOUTS ---
        y += 60  # extra spacing before stats
        line_gap = 40  # more relaxed spacing

        r1 = self.font_ui.render(
            f"Air amount: {self.air_amount:.2f}  (ideal ~{self.AIR_IDEAL})",
            True, TEXT_COLOR
        )
        s.blit(r1, (SCREEN_WIDTH//2 - r1.get_width()//2, y))
        y += line_gap

        r2 = self.font_ui.render(
            f"Bubbles: {self.bubble_level:.2f}  (target ~{self.BUBBLE_TARGET:.2f})",
            True, TEXT_COLOR
        )
        s.blit(r2, (SCREEN_WIDTH//2 - r2.get_width()//2, y))
        y += line_gap

        r3 = self.font_ui.render(
            f"Temp: {int(self.temp_c)}°C  (target {int(self.TEMP_TARGET)}°C; max {int(self.TEMP_MAX)}°C)",
            True, TEXT_COLOR
        )
        s.blit(r3, (SCREEN_WIDTH//2 - r3.get_width()//2, y))
        y += 50  # a bit of extra space before the gauge

        # --- BUBBLE GAUGE ---
        g_x, g_y, g_w, g_h = SCREEN_WIDTH//2 - 160, y, 320, 12
        pygame.draw.rect(s, (210,210,210), (g_x, g_y, g_w, g_h), border_radius=5)

        # target band
        t_low = g_x + int(self.BUBBLE_OK_LOW * g_w)
        t_high = g_x + int(self.BUBBLE_OK_HIGH * g_w)
        pygame.draw.rect(s, (180,210,180), (t_low, g_y, t_high - t_low, g_h), border_radius=5)

        # current bubble level
        cur = g_x + int(max(0.0, min(1.0, self.bubble_level)) * g_w)
        pygame.draw.rect(s, (120,160,200), (g_x, g_y, cur - g_x, g_h), border_radius=5)
        y += 40

        # --- ADVISORY DOT ---
        advisory = None
        if self.phase == 'airing':
            advisory = self.phase_time >= self.MIN_AIR_TIME
        elif self.phase == 'submerged':
            advisory = self.phase_time >= self.MIN_SUB_TIME

        if self.show_hints and advisory is not None:
            dot = self.font_ui.render("●" if advisory else "○", True,
                                    (40, 140, 80) if advisory else (150, 150, 150))
            s.blit(dot, (SCREEN_WIDTH//2 - dot.get_width()//2, y))
            y += 28

            tip = "Green = recommended timing (optional)"
            tip_s = self.font_ui.render(tip, True, TEXT_COLOR)
            s.blit(tip_s, (SCREEN_WIDTH//2 - tip_s.get_width()//2, y))
            y += 40

        # --- FOOTER ---
        hint = self.font_ui.render("ESC to cancel", True, TEXT_COLOR)
        s.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, SCREEN_HEIGHT - 80))
