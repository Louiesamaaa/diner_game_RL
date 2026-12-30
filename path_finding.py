"""Finds a walking path around obstacles.

Idea: the shortest way around a box always passes close to its corners.
So we only need to look at these points: the start, the goal, and the corners.
Two points are connected if a straight line between them hits nothing.
Then Dijkstra's algorithm finds the shortest route through those points.
"""
import heapq
import pygame

Vector2 = pygame.math.Vector2


def grow_obstacles(obstacles, player_size):
    """Make each obstacle bigger by the player's size.

    After this we can treat the player as a single point (his center),
    which makes every check much simpler.
    """
    width, height = player_size
    return [rect.inflate(width, height) for rect in obstacles]


def is_free(point, blocked, area):
    """True if the player's center can stand on this point."""
    inside_area = area.left <= point.x <= area.right and area.top <= point.y <= area.bottom
    return inside_area and not any(rect.collidepoint(point) for rect in blocked)


def is_clear(a, b, blocked):
    """True if a straight line from a to b hits no obstacle."""
    return not any(rect.clipline(a, b) for rect in blocked)


def get_corners(blocked, area):
    """Points just outside the corners of every obstacle."""
    corners = []
    for rect in blocked:
        r = rect.inflate(4, 4)
        for corner in (r.topleft, r.topright, r.bottomleft, r.bottomright):
            point = Vector2(corner)
            if is_free(point, blocked, area):
                corners.append(point)
    return corners


def nearest_free_point(point, blocked, area):
    """If the point is inside a wall or table, return the closest free spot."""
    point = Vector2(
        max(area.left, min(point.x, area.right)),
        max(area.top, min(point.y, area.bottom)),
    )
    if is_free(point, blocked, area):
        return point

    options = get_corners(blocked, area)
    for rect in blocked:
        r = rect.inflate(4, 4)
        for x, y in ((r.left, point.y), (r.right, point.y), (point.x, r.top), (point.x, r.bottom)):
            option = Vector2(x, y)
            if is_free(option, blocked, area):
                options.append(option)
    return min(options, key=point.distance_to)


def find_path(start, goal, obstacles, player_size, screen_rect):
    """Return a list of points to walk through, ending at the goal.

    Returns an empty list if there is no way to get there.
    """
    blocked = grow_obstacles(obstacles, player_size)
    area = screen_rect.inflate(-player_size[0], -player_size[1])

    start = nearest_free_point(Vector2(start), blocked, area)
    goal = nearest_free_point(Vector2(goal), blocked, area)

    if is_clear(start, goal, blocked):
        return [start, goal]

    points = [start, goal] + get_corners(blocked, area)   # start is 0, goal is 1
    best_distance = {0: 0}
    came_from = {}
    to_visit = [(0, 0)]                                   # (distance so far, point number)
    visited = set()

    while to_visit:
        distance, current = heapq.heappop(to_visit)       # always take the closest one
        if current in visited:
            continue
        visited.add(current)

        if current == 1:                                  # reached the goal: walk back to the start
            path = [points[1]]
            while current != 0:
                current = came_from[current]
                path.append(points[current])
            path.reverse()
            return path

        for i, point in enumerate(points):
            if i in visited or not is_clear(points[current], point, blocked):
                continue
            new_distance = distance + points[current].distance_to(point)
            if new_distance < best_distance.get(i, float("inf")):
                best_distance[i] = new_distance
                came_from[i] = current
                heapq.heappush(to_visit, (new_distance, i))

    return []