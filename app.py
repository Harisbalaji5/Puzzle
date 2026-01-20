from flask import Flask, render_template, request, jsonify
import random
import heapq
import json

app = Flask(__name__)

# Game state
game_state = {
    'board': [[1, 2, 3], [4, 5, 6], [7, 8, 0]],
    'moves': 0,
    'solving': False,
    'game_active': False
}

# --- GAME FUNCTIONS ---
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

def find_zero(board):
    for i in range(3):
        for j in range(3):
            if board[i][j] == 0:
                return i, j

def get_neighbors(board):
    neighbors = []
    i, j = find_zero(board)
    directions = [("up", (i+1, j)), ("down", (i-1, j)), ("left", (i, j+1)), ("right", (i, j-1))]
    for dir_name, (x, y) in directions:
        if 0 <= x < 3 and 0 <= y < 3:
            new_board = [row[:] for row in board]
            new_board[i][j], new_board[x][y] = new_board[x][y], new_board[i][j]
            neighbors.append((dir_name, new_board))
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
        if current == [[1, 2, 3], [4, 5, 6], [7, 8, 0]]:
            return path
        for move, neighbor in get_neighbors(current):
            heapq.heappush(open_set, (cost + 1 + manhattan(neighbor), cost + 1, neighbor, path + [move]))
    return []

def move_tile(board, direction):
    i, j = find_zero(board)
    new_board = [row[:] for row in board]
    
    if direction == "up" and i < 2:
        new_board[i][j], new_board[i+1][j] = new_board[i+1][j], new_board[i][j]
        return new_board, True
    elif direction == "down" and i > 0:
        new_board[i][j], new_board[i-1][j] = new_board[i-1][j], new_board[i][j]
        return new_board, True
    elif direction == "left" and j < 2:
        new_board[i][j], new_board[i][j+1] = new_board[i][j+1], new_board[i][j]
        return new_board, True
    elif direction == "right" and j > 0:
        new_board[i][j], new_board[i][j-1] = new_board[i][j-1], new_board[i][j]
        return new_board, True
    
    return new_board, False

def check_solved(board):
    return board == [[1, 2, 3], [4, 5, 6], [7, 8, 0]]

# --- ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/game/state', methods=['GET'])
def get_state():
    return jsonify(game_state)

@app.route('/api/game/start', methods=['POST'])
def start_game():
    game_state['board'] = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]
    game_state['moves'] = 0
    game_state['game_active'] = True
    return jsonify({'status': 'started', 'board': game_state['board']})

@app.route('/api/game/shuffle', methods=['POST'])
def shuffle():
    nums = list(range(9))
    random.shuffle(nums)
    game_state['board'] = [nums[i*3:(i+1)*3] for i in range(3)]
    game_state['moves'] = 0
    game_state['game_active'] = True
    return jsonify({'status': 'shuffled', 'board': game_state['board']})

@app.route('/api/game/move', methods=['POST'])
def move():
    data = request.get_json()
    direction = data.get('direction')
    
    new_board, moved = move_tile(game_state['board'], direction)
    
    if moved:
        game_state['board'] = new_board
        game_state['moves'] += 1
    
    solved = check_solved(new_board)
    
    return jsonify({
        'board': game_state['board'],
        'moves': game_state['moves'],
        'solved': solved,
        'moved': moved
    })

@app.route('/api/game/click', methods=['POST'])
def click_tile():
    data = request.get_json()
    row = data.get('row')
    col = data.get('col')
    
    zero_i, zero_j = find_zero(game_state['board'])
    
    # Determine direction based on tile clicked
    if zero_i == row and zero_j + 1 == col:
        direction = "right"
    elif zero_i == row and zero_j - 1 == col:
        direction = "left"
    elif zero_i + 1 == row and zero_j == col:
        direction = "down"
    elif zero_i - 1 == row and zero_j == col:
        direction = "up"
    else:
        return jsonify({'error': 'Invalid move'}), 400
    
    new_board, moved = move_tile(game_state['board'], direction)
    
    if moved:
        game_state['board'] = new_board
        game_state['moves'] += 1
    
    solved = check_solved(new_board)
    
    return jsonify({
        'board': game_state['board'],
        'moves': game_state['moves'],
        'solved': solved,
        'moved': moved
    })

@app.route('/api/game/solve', methods=['POST'])
def solve():
    if game_state['solving']:
        return jsonify({'error': 'Already solving'}), 400
    
    game_state['solving'] = True
    solution = a_star_solver(game_state['board'])
    
    # Apply all moves
    for move_dir in solution:
        game_state['board'], _ = move_tile(game_state['board'], move_dir)
        game_state['moves'] += 1
    
    game_state['solving'] = False
    
    return jsonify({
        'board': game_state['board'],
        'moves': game_state['moves'],
        'solved': True,
        'steps': len(solution)
    })

@app.route('/api/game/reset', methods=['POST'])
def reset():
    game_state['board'] = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]
    game_state['moves'] = 0
    game_state['solving'] = False
    game_state['game_active'] = False
    return jsonify({'status': 'reset'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
