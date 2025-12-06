import pygame
import sys
import random
from pygame.locals import *

pygame.init()

# --- Konfigūracija ---
FPS = 30
FONT_MAIN = pygame.font.SysFont(None, 40)
FONT_SMALL = pygame.font.SysFont(None, 26)

# Sunkumo lygiai
diifficulty_presets = {
    "Lengvas": {"cols": 4, "rows": 3, "reveal": 2.0},
    "Vidutinis": {"cols": 4, "rows": 4, "reveal": 1.6},
    "Sunkus": {"cols": 6, "rows": 4, "reveal": 1.3},
}

TILE_SIZE = 90
GAP = 10
BG_COLOR = (30, 40, 60)
TILE_COVER_COLOR = (70, 90, 130)
TILE_BG_COLOR = (240, 240, 240)
NUM_COLOR = (10, 10, 10)

BUTTON_COLOR = (100, 150, 200)
BUTTON_HOVER_COLOR = (150, 200, 250)
BUTTON_TEXT_COLOR = (240, 240, 240)

# --------------------- Pagalbinės funkcijos ---------------------

def sukurti_lenta(cols, rows):
    poros = (cols * rows) // 2
    skaiciai = list(range(1, poros + 1)) * 2
    random.shuffle(skaiciai)
    return skaiciai


class Plytele:
    def __init__(self, rect, number):
        self.rect = rect
        self.number = number
        self.revealed = False
        self.matched = False

    def piesk(self, surf, rodyti=False):
        pygame.draw.rect(surf, TILE_BG_COLOR if (self.revealed or rodyti) else TILE_COVER_COLOR, self.rect, border_radius=8)
        if self.revealed or rodyti:
            txt = FONT_MAIN.render(str(self.number), True, NUM_COLOR)
            surf.blit(txt, txt.get_rect(center=self.rect.center))


# --------------------- Žaidimo klasė ---------------------

class AtmintiesZaidas:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.busena = "meniu"
        self.plytele = []
        self.pasirinktos = []
        self.laukia = False
        self.laukti_iki = 0
        self.rodyti_visas_iki = 0
        self.taskai = 0
        self.ejimai = 0
        self.starto_laikas = 0
        self.praejes_laikas = 0
        self.mygtukai = []

    # --- Žaidimo paleidimas ---
    def paleisti_zydima(self, diff_name):
        cfg = diifficulty_presets[diff_name]
        self.cols = cfg["cols"]
        self.rows = cfg["rows"]
        self.reveal_seconds = cfg["reveal"]

        skaiciai = sukurti_lenta(self.cols, self.rows)

        # Lentos centravimas
        board_w = self.cols * TILE_SIZE + (self.cols - 1) * GAP
        board_h = self.rows * TILE_SIZE + (self.rows - 1) * GAP

        sw, sh = self.screen.get_size()
        start_x = (sw - board_w) // 2
        start_y = (sh - board_h) // 2

        self.plytele = []
        idx = 0

        for r in range(self.rows):
            for c in range(self.cols):
                x = start_x + c * (TILE_SIZE + GAP)
                y = start_y + r * (TILE_SIZE + GAP)
                rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
                self.plytele.append(Plytele(rect, skaiciai[idx]))
                idx += 1

        self.pasirinktos = []
        self.taskai = 0
        self.ejimai = 0
        self.baigta = False

        self.rodyti_visas_iki = pygame.time.get_ticks() + int(self.reveal_seconds * 1000)
        self.starto_laikas = pygame.time.get_ticks()

        self.busena = "zaidimas"

    # --- Paspaudimai ---
    def paspaudimas(self, pos):
        if self.busena != "zaidimas":
            return
        if self.laukia or self.baigta:
            return

        for t in self.plytele:
            if t.rect.collidepoint(pos) and not t.revealed and not t.matched:
                t.revealed = True
                self.pasirinktos.append(t)

                if len(self.pasirinktos) == 2:
                    self.ejimai += 1
                    a, b = self.pasirinktos
                    if a.number == b.number:
                        a.matched = True
                        b.matched = True
                        self.taskai += 1
                        self.pasirinktos = []
                        if all(t.matched for t in self.plytele):
                            self.baigta = True
                    else:
                        self.laukia = True
                        self.laukti_iki = pygame.time.get_ticks() + 700
                return

    # --- Logika ---
    def atnaujinti(self):
        if self.busena != "zaidimas":
            return

        if not self.baigta:
            dabartis = pygame.time.get_ticks()
            self.praejes_laikas = (dabartis - self.starto_laikas) // 1000

        if self.laukia and pygame.time.get_ticks() >= self.laukti_iki:
            for t in self.pasirinktos:
                t.revealed = False
            self.pasirinktos = []
            self.laukia = False

    # --- Piešimas: Meniu su mygtukais ---
    def piesk_meniu(self):
        self.screen.fill(BG_COLOR)
        title = FONT_MAIN.render("Pasirinkite sunkumą", True, (255,255,255))
        self.screen.blit(title, title.get_rect(center=(self.screen.get_width()//2, 120)))

        self.mygtukai = []
        y = 220
        mouse_pos = pygame.mouse.get_pos()
        for name in diifficulty_presets.keys():
            rect = pygame.Rect(self.screen.get_width()//2 - 100, y-25, 200, 50)
            color = BUTTON_HOVER_COLOR if rect.collidepoint(mouse_pos) else BUTTON_COLOR
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            txt = FONT_MAIN.render(name, True, BUTTON_TEXT_COLOR)
            self.screen.blit(txt, txt.get_rect(center=rect.center))
            self.mygtukai.append((rect, name))
            y += 70

    # --- Piešimas: Žaidimas ---
    def piesk_zaidima(self):
        self.screen.fill(BG_COLOR)
        dabartis = pygame.time.get_ticks()
        rodyti = dabartis < self.rodyti_visas_iki

        for t in self.plytele:
            t.piesk(self.screen, rodyti)

        # Laikmatis ir ėjimai
        info = FONT_SMALL.render(f"Laikas: {self.praejes_laikas}s    Ėjimai: {self.ejimai}", True, (255,255,255))
        self.screen.blit(info, (20, 20))

        if self.baigta:
            fin = FONT_MAIN.render("Įveikta! Spauskite SPACE.", True, (255,255,255))
            self.screen.blit(fin, fin.get_rect(center=(self.screen.get_width()//2, 50)))

    # --- Pagrindinis ciklas ---
    def vykdyti(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                elif event.type == KEYDOWN and event.key == K_ESCAPE:
                    running = False

                elif self.busena == "meniu" and event.type == MOUSEBUTTONDOWN:
                    for rect, name in self.mygtukai:
                        if rect.collidepoint(event.pos):
                            self.paleisti_zydima(name)

                elif self.busena == "zaidimas":
                    if event.type == MOUSEBUTTONDOWN:
                        self.paspaudimas(event.pos)
                    if event.type == KEYDOWN and event.key == K_SPACE and self.baigta:
                        self.busena = "meniu"

            if self.busena == "zaidimas":
                self.atnaujinti()
                self.piesk_zaidima()
            else:
                self.piesk_meniu()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


# --------------------- Paleidimas ---------------------
if __name__ == "__main__":
    screen = pygame.display.set_mode((900, 700))
    pygame.display.set_caption("Atminties žaidimas")
    AtmintiesZaidas(screen).vykdyti()
