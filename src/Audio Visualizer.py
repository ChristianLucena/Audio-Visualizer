import pygame
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 640, 480
PIXEL_SIZE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PixelFreq - Week 1 Prototype")
clock = pygame.time.Clock()