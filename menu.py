import os
import threading
import time
import pygame
from gpiozero import RotaryEncoder, Button
from smbus2 import SMBus, i2c_msg
from signal import pause

# ont set l'écran GPIO
os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
os.environ["SDL_KMSDRM_DEVICE_INDEX"] = "0"

WIDTH, HEIGHT = 480, 320

# ont init tout les modules pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH,HEIGHT))
clock = pygame.time.Clock()
running = True

def menu_draw_text(screen):
    # TODO FONCTION SEPARER
    # SEPARATION DE 64 PAR TEXTE
    text = fonts["big"].render("RADIO FM", True, "white", None)
    rect = text.get_rect(center=(240,96))
    screen.blit(text,rect)
    text = fonts["big"].render("BLUETOOTH", True, "white", None)
    rect = text.get_rect(center=(240,160))
    screen.blit(text,rect)
    text = fonts["big"].render("STOP", True, "white", None)
    rect = text.get_rect(center=(240,224))
    screen.blit(text,rect)

# plus facile pour gerer la taille d'affichage
fonts = {
    "big": pygame.font.Font(None,60),
    "medium": pygame.font.Font(None,40)
    }

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # fill the screen with a color to wipe away anything from last frame
    screen.fill("black")

    # RENDER YOUR GAME HERE
    pygame.draw.line(screen,"white",(0,32),(480,32))
    pygame.draw.line(screen,"white",(0,288),(480,288))
    menu_draw_text(screen)

    # flip() the display to put your work on screen
    pygame.display.flip()

    # en vrai ont s'en fout du fps, c le delai qui me fait peur
    clock.tick(60)  # limits FPS to 60

pygame.quit()
