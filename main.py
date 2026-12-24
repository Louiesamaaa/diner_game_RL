import pygame
from sys import exit
from collections import deque

pygame.init()
screen = pygame.display.set_mode((1200, 600))
pygame.display.set_caption("Pho Diner")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
background = pygame.image.load("assets/background.png").convert()

player = pygame.Rect(600,300,40, 60)

pos = pygame.math.Vector2(player.center)
target = pygame.math.Vector2(pos)
speed = 500 # pixels/s

stations = [
    {
        "name": "Kitchen Counter",
        "rect": pygame.Rect(120, 120, 140, 80),
        "stand_pos": (190, 250),
        "color": (120, 100, 60),
    },
{
        "name": "Table 1",
        "rect": pygame.Rect(800, 200, 100, 100),
        "stand_pos": (760, 250),
        "color": (120, 150, 180),
    },
{
        "name": "Table 2",
        "rect": pygame.Rect(800, 400, 100, 100),
        "stand_pos": (760, 450),
        "color": (120, 150, 180),
    },
    {
        "name": "Register",
        "rect": pygame.Rect(356, 388, 64, 136),
        "stand_pos": (396, 345),
        "color": None,
},    
]

action_queue = deque()

obstacles = [station["rect"] for station in stations]
status_text = "Click a station or table"

running = True

while running:

    dt = clock.tick(60)/1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:

                clicked_station = None
                for station in stations:
                    if station["rect"].collidepoint(event.pos):
                        clicked_station = station
                        break
                if clicked_station:
                    action_queue.append({
                        "pos":  pygame.math.Vector2(clicked_station["stand_pos"]),
                        "station": clicked_station
                    })
                else:
                    action_queue.append({
                        "pos":  pygame.math.Vector2(event.pos),
                        "station": None
                    })
            elif event.button == 3:
                action_queue.clear()    # Clear all actions
# ______________________________________________________________________________
    if action_queue:
        current_task = action_queue[0]
        target = current_task["pos"]
        direction = target - pos
        distance = direction.length()
        step = speed * dt

        if distance <= step:
            velocity = direction
        else:
            velocity = direction.normalize() * step

        old_center = player.center

        # Obstacles collisions handle

        pos.x += velocity.x
        player.centerx = round(pos.x)
        for obstacle in obstacles:
            if player.colliderect(obstacle):
                if velocity.x > 0:
                    player.right = obstacle.left
                elif velocity.x <0:
                    player.left = obstacle.right
                pos.x = player.centerx

        pos.y += velocity.y
        player.centery = round(pos.y)
        for obstacle in obstacles:
            if player.colliderect(obstacle):
                if velocity.y > 0:
                    player.bottom = obstacle.top
                elif velocity.y <0:
                    player.top = obstacle.bottom
                pos.y = player.centery

        player.clamp_ip(screen.get_rect())
        pos.x, pos.y = player.centerx, player.centery


        # Check if player arrive at the target
        if (target - pos).length() <= 2:
            pos = pygame.math.Vector2(target)
            player.center = (round(pos.x),round(pos.y))
            finished_task = action_queue.popleft()

            if finished_task["station"]:
                status_text = f"{finished_task['station']['name']}"
            elif not action_queue:
                status_text = f"Arrived!"

        elif player.center == old_center:
            action_queue.popleft()
            status_text = "Blocked!"
        else:
            label = current_task['station']['name'] if current_task['station'] else "spot"
            status_text = f"Heading to {label}"

# Fill back screen
    screen.blit(background,(0,0))
    # Draw and update furniture   

    for station in stations:
        if station["color"] is None:
            continue
        else:
            pygame.draw.rect(screen, station["color"], station['rect'], border_radius=8)
        pygame.draw.circle(screen, (180,180,180), station['stand_pos'], 6)
        label = font.render(station["name"], True, (255,255,255))
        screen.blit(label, (station["rect"].x + 10, station["rect"].y + 10))

    pygame.draw.rect(screen,(200,60,60), player)    # Draw and update Player
    status_surface = font.render(status_text, True, (40,40,40))
    screen.blit(status_surface, (20,20))

    pygame.display.update()

pygame.quit()
exit()