let gameData = {
    bestMoves: localStorage.getItem('bestMoves') ? parseInt(localStorage.getItem('bestMoves')) : null,
    gamesPlayed: localStorage.getItem('gamesPlayed') ? parseInt(localStorage.getItem('gamesPlayed')) : 0
};

// Initialize game board on page load
document.addEventListener('DOMContentLoaded', function() {
    updateBoardDisplay();
    updateStats();
});

function updateBoardDisplay() {
    fetch('/api/game/state')
        .then(response => response.json())
        .then(data => {
            const board = data.board;
            const gameBoard = document.getElementById('gameBoard');
            gameBoard.innerHTML = '';
            
            for (let i = 0; i < 3; i++) {
                for (let j = 0; j < 3; j++) {
                    const tile = board[i][j];
                    const button = document.createElement('button');
                    button.className = 'tile ' + (tile === 0 ? 'empty' : '');
                    button.textContent = tile === 0 ? '' : tile;
                    button.dataset.row = i;
                    button.dataset.col = j;
                    
                    if (tile !== 0) {
                        button.onclick = () => clickTile(i, j);
                    }
                    
                    gameBoard.appendChild(button);
                }
            }
            
            document.getElementById('moveCount').textContent = data.moves;
            document.getElementById('statMoves').textContent = data.moves;
        });
}

function startNewGame() {
    fetch('/api/game/shuffle', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            gameData.gamesPlayed++;
            localStorage.setItem('gamesPlayed', gameData.gamesPlayed);
            updateBoardDisplay();
            updateGameStatus('Game started! Shuffle the puzzle and start playing.');
            updateStats();
        });
}

function shuffleBoard() {
    fetch('/api/game/shuffle', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            updateBoardDisplay();
            updateGameStatus('Board shuffled! Now try to solve the puzzle.');
        });
}

function clickTile(row, col) {
    fetch('/api/game/click', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ row, col })
    })
    .then(response => response.json())
    .then(data => {
        if (data.moved) {
            updateBoardDisplay();
            
            if (data.solved) {
                showSolvedModal(data.moves);
                if (!gameData.bestMoves || data.moves < gameData.bestMoves) {
                    gameData.bestMoves = data.moves;
                    localStorage.setItem('bestMoves', gameData.bestMoves);
                }
                updateStats();
            }
        }
    })
    .catch(err => console.error('Error:', err));
}

function solveGame() {
    document.getElementById('solveBtn').disabled = true;
    document.getElementById('solveBtn').textContent = '🤔 Solving...';
    updateGameStatus('AI is solving... Please wait.');
    
    fetch('/api/game/solve', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            updateBoardDisplay();
            updateGameStatus(`Puzzle solved by AI in ${data.steps} moves!`);
            document.getElementById('solveBtn').disabled = false;
            document.getElementById('solveBtn').textContent = '🤖 AI Solve';
        })
        .catch(err => {
            console.error('Error:', err);
            document.getElementById('solveBtn').disabled = false;
            document.getElementById('solveBtn').textContent = '🤖 AI Solve';
        });
}

function resetGame() {
    fetch('/api/game/reset', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            updateBoardDisplay();
            updateGameStatus('Game reset. Click "New Game" to start.');
        });
}

function updateGameStatus(message) {
    document.getElementById('gameStatus').innerHTML = `<p>${message}</p>`;
}

function updateStats() {
    document.getElementById('bestMoves').textContent = gameData.bestMoves ? gameData.bestMoves : '-';
    document.getElementById('gamesPlayed').textContent = gameData.gamesPlayed;
}

function showSolvedModal(moves) {
    const modal = document.getElementById('solvedModal');
    const message = document.getElementById('solvedMessage');
    message.textContent = `Congratulations! You solved the puzzle in ${moves} moves! 🎉`;
    modal.classList.add('show');
}

function closeSolvedModal() {
    document.getElementById('solvedModal').classList.remove('show');
    startNewGame();
}

// Keyboard controls
document.addEventListener('keydown', function(event) {
    if (event.key === 'ArrowUp') {
        event.preventDefault();
        fetch('/api/game/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ direction: 'up' })
        }).then(response => response.json()).then(data => {
            if (data.moved) updateBoardDisplay();
            if (data.solved) showSolvedModal(data.moves);
        });
    } else if (event.key === 'ArrowDown') {
        event.preventDefault();
        fetch('/api/game/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ direction: 'down' })
        }).then(response => response.json()).then(data => {
            if (data.moved) updateBoardDisplay();
            if (data.solved) showSolvedModal(data.moves);
        });
    } else if (event.key === 'ArrowLeft') {
        event.preventDefault();
        fetch('/api/game/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ direction: 'left' })
        }).then(response => response.json()).then(data => {
            if (data.moved) updateBoardDisplay();
            if (data.solved) showSolvedModal(data.moves);
        });
    } else if (event.key === 'ArrowRight') {
        event.preventDefault();
        fetch('/api/game/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ direction: 'right' })
        }).then(response => response.json()).then(data => {
            if (data.moved) updateBoardDisplay();
            if (data.solved) showSolvedModal(data.moves);
        });
    }
});
