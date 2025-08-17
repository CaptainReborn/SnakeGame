import pygame
import sys
import random

# Initialize pygame
pygame.init()

# Constants
CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (40, 40, 40)

# Setup display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Snake Game")

# Clock
clock = pygame.time.Clock()

# Snake setup
snake = [(5, 5),(4, 5), (3, 5)]
direction = (1, 0)  # Moving to the right
score = 0

font = pygame.font.SysFont("Arial", 24)
game_over = False


# Food setup
def spawn_food():
    while True:
        pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if pos not in snake:
            return pos

food = spawn_food()

# Draw grid
def draw_grid():
    for x in range(0, SCREEN_WIDTH, CELL_SIZE):
        pygame.draw.line(screen, DARK_GRAY, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, DARK_GRAY, (0, y), (SCREEN_WIDTH, y))

# Draw snake
def draw_snake():
    for segment in snake:
        x = segment[0] * CELL_SIZE
        y = segment[1] * CELL_SIZE
        pygame.draw.rect(screen, WHITE, (x, y, CELL_SIZE, CELL_SIZE))

# Draw food
def draw_food():
    x = food[0] * CELL_SIZE
    y = food[1] * CELL_SIZE
    pygame.draw.rect(screen, (255, 0, 0), (x, y, CELL_SIZE, CELL_SIZE))

# Move snake
def move_snake():
    global food, score
    head_x, head_y = snake[0]
    new_head = (head_x + direction[0], head_y + direction[1])
    snake.insert(0, new_head)
    if new_head == food:
        food = spawn_food()
        score += 1
    else:
        snake.pop()
    
# Check collision
def check_collision():
    head = snake[0]
    if head[0] < 0 or head[0] >= GRID_WIDTH or head[1] < 0 or head[1] >= GRID_HEIGHT:
        return True
    if head in snake[1:]:
        return True
    return False

def draw_score(score):
    text = font.render(f"Score: {score}", True, (200, 200, 200))
    screen.blit(text, (10, 10))

def show_game_over():
    text = font.render("Game Over! Press R to Restart", True, (255, 0, 0))
    rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
    screen.blit(text, rect)



class Node:
    def __init__(self, position, parent=None):
        self.position = position
        self.parent = parent
        self.g = 0  # Distance from start node
        self.h = 0  # Heuristic to goal
        self.f = 0  # Total cost

    def __eq__(self, other):
        return self.position == other.position
    
def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def draw_path(path):
    for position in path[1:]:  # exclude head
        x = position[0] * CELL_SIZE
        y = position[1] * CELL_SIZE
        pygame.draw.rect(screen, (0, 100, 255), (x, y, CELL_SIZE, CELL_SIZE))


def astar(start, goal, snake_body, grid_width, grid_height):
    open_list = []
    closed_list = []

    start_node = Node(start)
    goal_node = Node(goal)

    open_list.append(start_node)

    while open_list:
        # Get node with lowest f cost
        current_node = min(open_list, key=lambda node: node.f)
        open_list.remove(current_node)
        closed_list.append(current_node)

        # Reached goal
        if current_node == goal_node:
            path = []
            while current_node:
                path.append(current_node.position)
                current_node = current_node.parent
            return path[::-1]  # Reverse the path

        # Generate neighbors
        neighbors = []
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            x, y = current_node.position[0] + dx, current_node.position[1] + dy
            neighbor_pos = (x, y)

            # Check boundaries
            if x < 0 or y < 0 or x >= grid_width or y >= grid_height:
                continue

            # Skip if colliding with snake body
            if neighbor_pos in snake_body:
                continue

            neighbor_node = Node(neighbor_pos, current_node)

            if neighbor_node in closed_list:
                continue

            neighbor_node.g = current_node.g + 1
            neighbor_node.h = heuristic(neighbor_pos, goal)
            neighbor_node.f = neighbor_node.g + neighbor_node.h

            if any(open_node for open_node in open_list if neighbor_node == open_node and neighbor_node.g >= open_node.g):
                continue

            open_list.append(neighbor_node)

    return None  # No path found

# Game loop
while True:
    if not game_over:
        # Handle quit event
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Find path using A*
        path = astar(snake[0], food, snake[1:], GRID_WIDTH, GRID_HEIGHT)

        if path and len(path) > 1:
            # Get next step from path
            next_cell = path[1]
            direction = (next_cell[0] - snake[0][0], next_cell[1] - snake[0][1])
            move_snake()
            draw_path(path)  # optional
        else:
            move_snake()

        # Check collision
        if check_collision():
            game_over = True

        # Draw everything
        screen.fill(BLACK)
        draw_grid()
        draw_snake()
        draw_food()
        draw_score(score)
        pygame.display.flip()
        clock.tick(10)

    else:
        # Game over screen
        show_game_over()
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                # Reset everything
                snake = [(5, 5), (4, 5), (3, 5)]
                direction = (1, 0)
                food = spawn_food()
                score = 0
                game_over = False

    


