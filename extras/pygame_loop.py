"""extras/pygame_loop.py: a bare-bones game event loop. Move the square with the arrow keys.

Slide topic: "Event loops" (Toga and every game run a loop like this for you).

How to run (pygame lives in the optional "extras" group):
    uv sync --group extras
    uv run python extras/pygame_loop.py
"""

import pygame

pygame.init()
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Event loop demo: arrow keys move, close window to quit")
clock = pygame.time.Clock()
square = pygame.Rect(180, 130, 40, 40)

running = True
while running:  # the event loop: check events, update, draw, repeat
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()  # which keys are held down right now
    square.x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 5
    square.y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 5
    square.clamp_ip(screen.get_rect())  # keep the square on screen

    screen.fill("white")
    pygame.draw.rect(screen, "tomato", square)
    pygame.display.flip()
    clock.tick(60)  # at most 60 loops per second

pygame.quit()
