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

# jmet une file d'attente comme sa jspam pas tout le bordel + pygame peut être tranquille dans sa loop
ENCODEUR_QUEUE = queue.Queue()
# fonction anonyme c mieux # ccw/cw = counter/clockwise
ENCODEUR_1_ROT.when_rotated_clockwise = lambda: ENCODEUR_QUEUE.put("cw")
ENCODEUR_1_ROT.when_rotated_counter_clockwise = lambda: ENCODEUR_QUEUE.put("ccw")
ENCODEUR_1_BOUTON.when_pressed = lambda: ENCODEUR_QUEUE.put("press")

# ont init tout les modules pygame
pygame.init()
SCREEN = pygame.display.set_mode((WIDTH,HEIGHT))
clock = pygame.time.Clock()
running = True

# USELESS POUR L'INSTANT
def menu_draw_text(screen):
    # TODO FONCTION SEPARER
    # SEPARATION DE 64 PAR TEXTE
    text = FONTS["big"].render("RADIO FM", True, "white", None)
    rect = text.get_rect(center=(240,96))
    screen.blit(text,rect)
    text = FONTS["big"].render("BLUETOOTH", True, "white", None)
    rect = text.get_rect(center=(240,160))
    screen.blit(text,rect)
    text = FONTS["big"].render("STOP", True, "white", None)
    rect = text.get_rect(center=(240,224))
    screen.blit(text,rect)

# FAUDRA REMPLACER PAR DES APPEL DE FONCTION
def menu_select(i):
    global running
    if i == 0:
        print("RADIO FM\n")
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
    "medium": pygame.font.Font(None,40)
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
        queue_evt = ENCODEUR_QUEUE.get_nowait()
        if queue_evt == "cw":
            MENU_SELECTION = (MENU_SELECTION + 1) % 3
        elif queue_evt == "ccw":
            MENU_SELECTION = (MENU_SELECTION - 1) % 3
        elif queue_evt == "press":
            menu_select(MENU_SELECTION)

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
