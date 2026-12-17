import os
import threading
import queue
import time
import pygame
from button import PyButton
from gpiozero import RotaryEncoder, Button
from smbus2 import SMBus, i2c_msg
from signal import pause

# ont set l'écran GPIO
os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
os.environ["SDL_KMSDRM_DEVICE_INDEX"] = "0"

WIDTH, HEIGHT = 480, 320

# LENCODEUR
ENCODEUR_1_ROT = RotaryEncoder(5, 6, max_steps=0)
ENCODEUR_1_BOUTON = Button(13, pull_up=True, bounce_time=0.05)
LATEST_STEPS_1 = ENCODEUR_1_ROT.steps

ENCODEUR_2_ROT = RotaryEncoder(16,20, max_steps=0)
ENCODEUR_2_BOUTON = Button(21, pull_up=True, bounce_time=0.05)
LATEST_STEPS_2 = ENCODEUR_2_ROT.steps

# jmet une file d'attente comme sa jspam pas tout le bordel + pygame peut être tranquille dans sa loop
ENCODEUR_QUEUE = queue.Queue()
# fonction anonyme c mieux # ccw/cw = counter/clockwise
ENCODEUR_1_ROT.when_rotated_clockwise = lambda: ENCODEUR_QUEUE.put(("enc1","cw"))
ENCODEUR_1_ROT.when_rotated_counter_clockwise = lambda: ENCODEUR_QUEUE.put(("enc1","ccw"))
ENCODEUR_1_BOUTON.when_pressed = lambda: ENCODEUR_QUEUE.put(("enc1","press"))

ENCODEUR_2_ROT.when_rotated_clockwise = lambda: ENCODEUR_QUEUE.put(("enc2","cw"))
ENCODEUR_2_ROT.when_rotated_counter_clockwise = lambda: ENCODEUR_QUEUE.put(("enc2","ccw"))
ENCODEUR_2_BOUTON.when_pressed = lambda: ENCODEUR_QUEUE.put(("enc2","press"))

# ont init tout les modules pygame
pygame.init()
SCREEN = pygame.display.set_mode((WIDTH,HEIGHT))
clock = pygame.time.Clock()
running = True

# USELESS POUR L'INSTANT
# def menu_draw_text(screen):
    # TODO FONCTION SEPARER
    # SEPARATION DE 64 PAR TEXTE
    # text = FONTS["big"].render("RADIO FM", True, "white", None)
    # rect = text.get_rect(center=(240,96))
    # screen.blit(text,rect)
    # text = FONTS["big"].render("BLUETOOTH", True, "white", None)
    # rect = text.get_rect(center=(240,160))
    # screen.blit(text,rect)
    # text = FONTS["big"].render("STOP", True, "white", None)
    # rect = text.get_rect(center=(240,224))
    # screen.blit(text,rect)

class FMRadio:
    # __VALUE__ #
    FM_FREQ_MIN = 875 # dixième MHz
    FM_FREQ_MAX = 1080 # dixième MHz

    def __init__(self):
        self.FM_ADRESSE = 0x60 # Adresse IC2 TEA5767
        self.FM_FREQ_CURRENT = 1031 # dixième MHz - Radio classique
        self.FM_MUTE = False
        self.FM_BUS = SMBus(1) #I2C
        self.fm_freq_set()

    def fm_freq_set(self): # A PEAUFINER #
        frequence_MHz = self.FM_FREQ_CURRENT / 10
        freq14bit = int(4 * (frequence_MHz * 1_000_000 + 225_000) / 32_768) # Valeur pour le PLL (according to the data sheet)
        freqH = freq14bit >> 8 # freq High (bit poids fort)
        freqL = freq14bit & 0xFF # freq Low (bit poids faible)
        data = [(freqH & 0x3F | (0x80 if self.FM_MUTE else 0)), # Conserve 6bit poids fort et ajoute le mute ou pas ### freqH # 1.bajt (MUTE bit; Frequency H)  // MUTE is 0x80
            freqL, # bit poids faible ### 2.bajt (frequency L)
            0xB0, # bit de configuration tuner ### 3.bajt (SUD; SSL1, SSL2; HLSI, MS, MR, ML; SWP1)
            0x10, # Octet configuration ### 4.bajt (SWP2; STBY, BL; XTAL; smut; HCC, SNC, SI)
            0x00] # DEACCENTUATION 50us # Octet configuration ### 5.bajt (PLREFF; DTC; 0; 0; 0; 0; 0; 0)
        self.FM_BUS.i2c_rdwr(i2c_msg.write(self.FM_ADRESSE, data)) # Envoie les donnée a l'adresse FM_ADRESSE
        print(f"Fréquence défini : {frequence_MHz:.1f}MHz\n")

    def fm_mute_toggle(self):
        self.FM_MUTE = not self.FM_MUTE
        self.fm_freq_set()
        print("MUTED\n" if self.FM_MUTE else "UNMUTED\n")

    def fm_freq_select(self,variation): # jfait le traitement de l'encodeur dans radio menu, dcp cette fonction devient très courte
        self.FM_FREQ_CURRENT = max(self.FM_FREQ_MIN, min(self.FM_FREQ_MAX, self.FM_FREQ_CURRENT + variation))
        self.fm_freq_set()

    def fm_close(self):
        print("CLOSING FM")
        self.FM_MUTE = True
        self.fm_freq_set()
        self.FM_BUS.close()
        print("Done...\n")

def radio_menu():
    radio = FMRadio()
    LATEST_STEPS_2 = ENCODEUR_2_ROT.steps
    while True:

        CURRENT_STEPS_2 = ENCODEUR_2_ROT.steps
        variation = CURRENT_STEPS_2 - LATEST_STEPS_2
        LATEST_STEPS_2 = CURRENT_STEPS_2

        if variation:
            radio.fm_freq_select(variation)

        while not ENCODEUR_QUEUE.empty():
            queue_src,queue_act = ENCODEUR_QUEUE.get_nowait()
            if queue_src == "enc2" and queue_act == "press":
                radio.fm_mute_toggle()
            elif queue_src == "enc1" and queue_act == "press":
                radio.fm_close()
                return

        SCREEN.fill("black")
        pygame.draw.line(SCREEN,"white",(0,32),(480,32))
        pygame.draw.line(SCREEN,"white",(0,288),(480,288))

        # AFFICHAGE AIGUILLE TROP STYLE WOLAH
        pygame.draw.line(SCREEN,"white",(50,230),(420,230),5)
        aiguille = round(50+((radio.FM_FREQ_CURRENT-radio.FM_FREQ_MIN)/(radio.FM_FREQ_MAX-radio.FM_FREQ_MIN))*(420-50))
        pygame.draw.line(SCREEN,"red",(aiguille,230-15),(aiguille,230+15),5)

        affichage_frequence = FONTS["big"].render(f"{radio.FM_FREQ_CURRENT / 10:.1f} MHz", True, "white")
        SCREEN.blit(affichage_frequence, affichage_frequence.get_rect(center=(240, 160)))

        affichage_retour = FONTS["medium"].render("RETOUR", True, "white", None)
        SCREEN.blit(affichage_retour, affichage_retour.get_rect(center=(60,305)))

        affichage_mute = FONTS["medium"].render("MUTED" if radio.FM_MUTE else "", True, "red")
        SCREEN.blit(affichage_mute, affichage_mute.get_rect(center=(420,305)))

        pygame.display.flip()
        clock.tick(30)

# FAUDRA REMPLACER PAR DES APPEL DE FONCTION
def main_menu_select(i):
    global running
    if i == 0:
        radio_menu()
    elif i == 1:
        print("BLUETOOTH\n")
    elif i == 2:
        running = False

# COMME LE NOM, SA DESINNE LE RECTANGLE JAUNE AUTOUR # A MODIFIER, TROP DE LIGNE QUI FONT LA MM CHOSES
def draw_selection(screen,selection):
    if selection == 0:
        text = FONTS["big"].render("RADIO FM", True, "white", None) # C'est pour récuperer le RECT
        rect = text.get_rect(center=(240,96)).inflate(20,10)
        pygame.draw.rect(screen,"yellow",rect,3)
    elif selection == 1:
        text = FONTS["big"].render("BLUETOOTH", True, "white", None) # C'est pour récuperer le RECT
        rect = text.get_rect(center=(240,160)).inflate(20,10)
        pygame.draw.rect(screen,"yellow",rect,3)
    elif selection == 2:
        text = FONTS["big"].render("QUIT", True, "white", None) # C'est pour récuperer le RECT
        rect = text.get_rect(center=(240,224)).inflate(20,10)
        pygame.draw.rect(screen,"yellow",rect,3)

# plus facile pour gerer la taille d'affichage
FONTS = {
    "big": pygame.font.Font(None,60),
    "medium": pygame.font.Font(None,35)
    }
# plus facile pour gerer le main menu
BUTTONS = [
    PyButton(image=None,pos=(240,96),text_input="RADIO_FM", font=FONTS["big"], base_color="#d7fcd4", hovering_color="blue"),
    PyButton(image=None,pos=(240,160),text_input="BLUETOOTH", font=FONTS["big"], base_color="#d7fcd4", hovering_color="blue"),
    PyButton(image=None,pos=(240,224),text_input="QUIT", font=FONTS["big"], base_color="#d7fcd4", hovering_color="red")
]

MENU_SELECTION = 0 # 0 = RADIO_FM ; 1 = BLUETOOTH ; 3 = QUIT

# Pour avoir plusieurs menu dans pygame faut plusieur fonction avec leurs propres gameloop
# j'hésite a tout séparer dans plusieurs fichier
while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # QUEUE ENCODEUR
    while not ENCODEUR_QUEUE.empty():
        queue_src,queue_act = ENCODEUR_QUEUE.get_nowait()
        if queue_src == "enc1":
            if queue_act == "cw":
                MENU_SELECTION = (MENU_SELECTION + 1) % 3
            elif queue_act == "ccw":
                MENU_SELECTION = (MENU_SELECTION - 1) % 3
            elif queue_act == "press":
                main_menu_select(MENU_SELECTION)

    # fill the screen with a color to wipe away anything from last frame
    SCREEN.fill("black")

    # RENDER YOUR GAME HERE
    pygame.draw.line(SCREEN,"white",(0,32),(480,32))
    pygame.draw.line(SCREEN,"white",(0,288),(480,288))

    for button in BUTTONS:
        button.update(SCREEN)

    draw_selection(SCREEN,MENU_SELECTION)

    # flip() the display to put your work on screen
    pygame.display.flip()
    # en vrai ont s'en fout du fps, c le delai qui me fait peur
    clock.tick(30)  # limits FPS to 30

pygame.quit()
