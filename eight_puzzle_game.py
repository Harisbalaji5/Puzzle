import pygame
import random
import sys
import heapq

# --- INITIAL SETUP ---
pygame.init()
size = 400
rows, cols = 3, 3
tile_size = size // rows
screen = pygame.display.set_mode((size, size + 50))  # extra space for moves/AI
pygame.display.set_caption("8-Puzzle Game")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 150, 255)
GRAY = (200, 200, 200)
LIGHT_GRAY = (150, 150, 150)
GREEN = (0, 150, 0)

# --- GAME STATE ---
board = [[1, 2, 3],
         [4, 5, 6],
         [7, 8, 0]]  # 0 is empty tile
moves = 0
ai_mode = False

# --- FUNCTIONS ---
def draw_board():
    screen.fill(WHITE)
    font = pygame.font.SysFont(None, 60)
    for i in range(rows):
        for j in range(cols):
            tile = board[i][j]
            rect = pygame.Rect(j*tile_size, i*tile_size, tile_size, tile_size)
            if tile != 0:
                pygame.draw.rect(screen, BLUE, rect, border_radius=15)  # Rounded tile
                pygame.draw.rect(screen, BLACK, rect, 3, border_radius=15)
                text = font.render(str(tile), True, WHITE)
                text_rect = text.get_rect(center=rect.center)
                screen.blit(text, text_rect)
            else:
                # Highlight blank tile
                pygame.draw.rect(screen, GRAY, rect, border_radius=15)
                pygame.draw.rect(screen, LIGHT_GRAY, rect, 3, border_radius=15)

    # Display moves
    move_font = pygame.font.SysFont(None, 40)
    move_text = move_font.render(f"Moves: {moves}", True, BLACK)
    screen.blit(move_text, (10, size + 10))

    # Display AI mode
    if ai_mode:
        algo_text = move_font.render("Mode: AI (A*)", True, BLACK)
        screen.blit(algo_text, (200, size + 10))

    pygame.display.update()

def find_zero():
    for i in range(rows):
        for j in range(cols):
            if board[i][j] == 0:
                return i, j

def move_tile(direction):
    i, j = find_zero()
    if direction == "up" and i < rows - 1:
        board[i][j], board[i+1][j] = board[i+1][j], board[i][j]
        return True
    elif direction == "down" and i > 0:
        board[i][j], board[i-1][j] = board[i-1][j], board[i][j]
        return True
    elif direction == "left" and j < cols - 1:
        board[i][j], board[i][j+1] = board[i][j+1], board[i][j]
        return True
    elif direction == "right" and j > 0:
        board[i][j], board[i][j-1] = board[i][j-1], board[i][j]
        return True
    return False

def shuffle_board():
    global board
    nums = list(range(9))
    random.shuffle(nums)
    board = [nums[i*3:(i+1)*3] for i in range(3)]

def reset_board():
    global board
    board = [[1, 2, 3],
             [4, 5, 6],
             [7, 8, 0]]

def check_solved():
    return board == [[1,2,3],[4,5,6],[7,8,0]]

def show_solved_popup():
    overlay = pygame.Surface((size, size))
    overlay.set_alpha(180)  # semi-transparent
    overlay.fill(WHITE)
    screen.blit(overlay, (0,0))
    
    font = pygame.font.SysFont(None, 60)
    text = font.render(f"🎉 Puzzle Solved in {moves} moves!", True, GREEN)
    text_rect = text.get_rect(center=(size//2, size//2))
    screen.blit(text, text_rect)
    pygame.display.update()
    pygame.time.wait(2000)

# --- AI (A*) FUNCTIONS ---
def flatten(board):
    return sum(board, [])

def manhattan(board):
    distance = 0
    for i in range(3):
        for j in range(3):
            val = board[i][j]
            if val != 0:
                target_x = (val - 1) // 3
                target_y = (val - 1) % 3
                distance += abs(i - target_x) + abs(j - target_y)
    return distance

def get_neighbors(board):
    neighbors = []
    i, j = find_zero()
    directions = [("up", (i+1, j)), ("down", (i-1, j)), ("left", (i, j+1)), ("right", (i, j-1))]
    for dir, (x, y) in directions:
        if 0 <= x < 3 and 0 <= y < 3:
            new_board = [row[:] for row in board]
            new_board[i][j], new_board[x][y] = new_board[x][y], new_board[i][j]
            neighbors.append((dir, new_board))
    return neighbors

def a_star_solver(start_board):
    open_set = []
    heapq.heappush(open_set, (manhattan(start_board), 0, start_board, []))
    visited = set()
    while open_set:
        _, cost, current, path = heapq.heappop(open_set)
        flat = tuple(flatten(current))
        if flat in visited:
            continue
        visited.add(flat)
        if current == [[1,2,3],[4,5,6],[7,8,0]]:
            return path
        for move, neighbor in get_neighbors(current):
            heapq.heappush(open_set, (cost + 1 + manhattan(neighbor), cost + 1, neighbor, path + [move]))
    return []

# --- MAIN LOOP ---
running = True
while running:
    draw_board()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                if move_tile("up"):
                    moves += 1
            elif event.key == pygame.K_DOWN:
                if move_tile("down"):
                    moves += 1
            elif event.key == pygame.K_LEFT:
                if move_tile("left"):
                    moves += 1
            elif event.key == pygame.K_RIGHT:
                if move_tile("right"):
                    moves += 1
            elif event.key == pygame.K_r:  # Restart
                reset_board()
                moves = 0
                ai_mode = False
            elif event.key == pygame.K_s:  # Shuffle
                shuffle_board()
                moves = 0
                ai_mode = False
            elif event.key == pygame.K_SPACE:  # AI Solve
                ai_mode = True
                ai_moves = a_star_solver(board)
                for move in ai_moves:
                    pygame.time.delay(300)
                    move_tile(move)
                    moves += 1
                    draw_board()
                ai_mode = False

    if check_solved():
        show_solved_popup()
        reset_board()
        moves = 0
        ai_mode = False
