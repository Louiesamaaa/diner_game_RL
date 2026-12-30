import pygame
from sys import exit
from collections import deque
from load_image import load_image, get_frames, get_station_at_pos, make_bright
from path_finding import find_path

pygame.init()
screen = pygame.display.set_mode((1200, 600))
pygame.display.set_caption("Pho Diner")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)

background = load_image("background")
player_image = load_image("waiter")
player = pygame.Rect(600,300,40, 60)

waiter = {"down": get_frames(player_image, 0), "up": get_frames(player_image, 1), "right": get_frames(player_image, 2)}
waiter["left"] = [pygame.transform.flip(f, True, False) for f in waiter["right"]]

facing = "down"
walktime = 0

images = {name: load_image(name) for name in ["table", "table_dirty", "counter", "stool", "pho"]}
bright_images = {name: make_bright(image) for name, image in images.items()}

pos = pygame.math.Vector2(player.center)
target = None
speed = 500 # pixels/s

stations = [
    {
        "name": "Kitchen Counter",
        "rect": pygame.Rect(120, 120, 140, 80),
        "stand_pos": (190, 250),
        "image": "counter",
    },
{
        "name": "Table 1",
        "rect": pygame.Rect(800, 200, 100, 100),
        "stand_pos": (760, 250),
        "image": "table",
    },
{
        "name": "Table 2",
        "rect": pygame.Rect(800, 400, 100, 100),
        "stand_pos": (760, 450),
        "image": "table",
    },
    {
        "name": "Register",
        "rect": pygame.Rect(356, 388, 64, 136),
        "stand_pos": (396, 345),
        "image": None,
},    
]

action_queue = deque()
move_target = None

# obstacles
wall = [
    pygame.Rect(0, 0, 1200, 112),       # back wall
    pygame.Rect(276, 112, 24, 100),     # kitchen wall above the door
    pygame.Rect(276, 360, 24, 240),     # kitchen wall below the door
    pygame.Rect(12, 516, 160, 84),      # rice sacks and crate
    ]

stools = [
    pygame.Rect(station["rect"].right + 4, station["rect"].y + 30, 48, 48)
    for station in stations
    if station["image"] == "table"
]

obstacles = wall + stools + [station["rect"] for station in stations]

path = []
path_goal = None

status_text = "Click a station or table"

running = True

while running:

    dt = clock.tick(60)/1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:

                clicked_station = get_station_at_pos(event.pos, stations)
                if clicked_station:
                    action_queue.append({
                        "pos":  pygame.math.Vector2(clicked_station["stand_pos"]),
                        "station": clicked_station
                    })
                else:
                    move_target = pygame.math.Vector2(event.pos)
            elif event.button == 3:
                action_queue.clear()    # Clear all actions
                move_target = None
# ______________________________________________________________________________
# Moving logic
    if move_target is not None:
        target = move_target
    elif action_queue:
        target = action_queue[0]["pos"]
    else:
        target = None

# Plan a new path only when the goal changes
    if target is None:
        path = []
        path_goal = None
    elif target != path_goal:
        path = find_path(pos, target, obstacles, player.size, screen.get_rect())
        path_goal = pygame.math.Vector2(target)
        if not path:
            status_text = "Blocked!"
            path_goal = None
            if move_target is not None:
                move_target = None
            else:
                action_queue.popleft()

    if path:
        old_pos = pygame.math.Vector2(pos)
        step = speed * dt

        # Walk along the path, one point at a time
        while path and step > 0:
            to_next = path[0] - pos
            distance = to_next.length()
            if distance <= step:
                pos = pygame.math.Vector2(path.pop(0))
                step -= distance
            else:
                pos += to_next.normalize() * step
                step = 0

        player.center = (round(pos.x), round(pos.y))

        velocity = pos - old_pos
        if abs(velocity.x) > abs(velocity.y):
            facing = "right" if velocity.x > 0 else "left"
        elif velocity.y != 0:
            facing = "down" if velocity.y > 0 else "up"

        # No points left means he arrived
        if not path:
            path_goal = None
            if move_target is not None:
                move_target = None
                status_text = "Arrived!"
            else:
                finished_task = action_queue.popleft()
                status_text = finished_task["station"]["name"]
        else:
            if move_target is not None:
                label = "spot"
            else:
                label = action_queue[0]["station"]["name"]
            status_text = f"Heading to {label}"

            

# Furniture drawing loop (Updating)
    screen.blit(background,(0,0))
    # Draw and update furniture   

    hovered_station = get_station_at_pos(pygame.mouse.get_pos(), stations)

    for station in stations:

        rect = station["rect"]
        is_hovered = station is hovered_station

        if station["image"] is not None:
            if is_hovered:
                screen.blit(bright_images[station["image"]], rect)
            else:
                screen.blit(images[station["image"]], rect)

        if is_hovered:
            pygame.draw.rect(screen, (255,210,80), rect.inflate(8,8),width = 4, border_radius = 8)

        if station["image"] not in (None, "counter"):
            screen.blit(images["stool"], (rect.right + 4, rect.y + 30))

    if target is not None:
        walktime += dt
        frame_number =  [1, 0, 2, 0][int(walktime * 8) % 4]
    else:
        walktime = 0
        frame_number = 0

    frame = waiter[facing][frame_number]
    screen.blit(frame, frame.get_rect(midbottom=player.midbottom))

    #pygame.draw.rect(screen,(200,60,60), player)    # Draw and update Player
    status_surface = font.render(status_text, True, (40,40,40))
    screen.blit(status_surface, (20,20))

    pygame.display.update()

pygame.quit()
exit()