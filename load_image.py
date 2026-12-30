import pygame
from sys import exit
from collections import deque

def load_image(path):
    return pygame.image.load(f"assets/{path}.png").convert_alpha()

def get_frames(image,row):
    return [image.subsurface((col * 64, row * 88, 64, 88)) for col in range(3)]

def get_station_at_pos(pos, stations):
    for station in stations:
        if station["rect"].collidepoint(pos):
            return station
    return None

def make_bright(image):
    bright_image = image.copy()
    bright_image.fill((45,45,45),special_flags = pygame.BLEND_RGB_ADD)
    return bright_image 