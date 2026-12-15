from gpiozero import RotaryEncoder, Button
from smbus2 import SMBus, i2c_msg
from signal import pause

# TODO #
# - Revoir les fonction mute et fm_freq_select -> je suis pas trop satisfait du global, j'esserait de faire un appel
# avec valeur intégré.
# - Être sûr qu'elle marche bien
# - Commencer l'interface

#########################
#       __INIT__        #
#########################

# __VALUE__ #
FM_ADRESSE = 0x60 # Adresse IC2 TEA5767
FM_FREQ_MIN = 875 # dixième MHz
FM_FREQ_MAX = 1080 # dixième MHz
FM_FREQ_CURRENT = 1031 # dixième MHz - Radio classique
FM_MUTE = False

# __ROTARY ENCODEUR__ #
ENCODEUR_1 = RotaryEncoder(5, 6, max_steps=0)
BOUTON_1 = Button(13, pull_up=True, bounce_time=0.05)
LATEST_STEPS_1 = ENCODEUR_1.steps

# __SMBUS2 I2C__ #
FM_BUS = SMBus(1)

#########################
#       __FUNC__        #
#########################

def fm_freq_set(frequence_Dixieme_MHz): # A PEAUFINER #
    frequence_MHz = frequence_Dixieme_MHz / 10
    freq14bit = int(4 * (frequence_MHz * 1_000_000 + 225_000) // 32_768) # Valeur pour le PLL (according to the data sheet)
    freqH = freq14bit >> 8 # freq High (bit poids fort)
    freqL = freq14bit & 0xFF # freq Low (bit poids faible)
    data = [(freqH & 0x3F | (0x80 if FM_MUTE else 0)), # Conserve 6bit poids fort et ajoute le mute ou pas ### freqH # 1.bajt (MUTE bit; Frequency H)  // MUTE is 0x80
        freqL, # bit poids faible ### 2.bajt (frequency L)
        0xB0, # bit de configuration tuner ### 3.bajt (SUD; SSL1, SSL2; HLSI, MS, MR, ML; SWP1)
        0x10, # Octet configuration ### 4.bajt (SWP2; STBY, BL; XTAL; smut; HCC, SNC, SI)
        0x00] # DEACCENTUATION 50us # Octet configuration ### 5.bajt (PLREFF; DTC; 0; 0; 0; 0; 0; 0)
    FM_BUS.i2c_rdwr(i2c_msg.write(FM_ADRESSE, data)) # Envoie les donnée a l'adresse FM_ADRESSE
    print(f"Fréquence défini : {frequence_MHz:.1f}MHz\n")

def fm_mute_toggle():
    global FM_MUTE
    FM_MUTE = not FM_MUTE
    fm_freq_set(FM_FREQ_CURRENT)
    print("MUTED\n" if FM_MUTE else "UNMUTED\n")

def fm_freq_select():
    global FM_FREQ_CURRENT, LATEST_STEPS_1
    CURRENT_STEPS_1 = ENCODEUR_1.steps
    variation = CURRENT_STEPS_1 - LATEST_STEPS_1
    LATEST_STEPS_1 = CURRENT_STEPS_1
    if variation == 0:
        return
    new_freq = max(FM_FREQ_MIN, min(FM_FREQ_MAX, FM_FREQ_CURRENT + variation))
    if new_freq != FM_FREQ_CURRENT :
        FM_FREQ_CURRENT = new_freq
        fm_freq_set(FM_FREQ_CURRENT)

#########################
#       __MAIN__        #
#########################

# A REVOIR AUSSI #
fm_freq_set(FM_FREQ_CURRENT)
ENCODEUR_1.when_rotated = fm_freq_select
BOUTON_1.when_pressed = fm_mute_toggle
print("RADIO\n")
try:
    pause()
except KeyboardInterrupt:
    print("Exit...\n")
finally:
    # MUTE Radio avant de fermer
    FM_MUTE = True
    fm_freq_set(FM_FREQ_CURRENT)
    FM_BUS.close()
    print("Done...\n")
