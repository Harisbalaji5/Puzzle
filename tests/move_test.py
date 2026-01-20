import urllib.request
import json
import sys
import time

BASE = 'http://127.0.0.1:5000'

def post(path, data=None):
    url = BASE + path
    body = json.dumps(data).encode() if data is not None else b''
    req = urllib.request.Request(url, data=body, headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=5) as f:
        return json.load(f)

def get(path):
    url = BASE + path
    with urllib.request.urlopen(url, timeout=5) as f:
        return json.load(f)

if __name__ == '__main__':
    try:
        print('POST /api/game/shuffle')
        r = post('/api/game/shuffle')
        print(json.dumps(r, indent=2))

        time.sleep(0.25)
        state = get('/api/game/state')
        print('\nSTATE BEFORE:')
        print(json.dumps(state, indent=2))

        board = state.get('board')
        zi = zj = None
        for i in range(3):
            for j in range(3):
                if board[i][j] == 0:
                    zi, zj = i, j
                    break
            if zi is not None:
                break

        print(f"zero at: {zi},{zj}")

        # pick a valid adjacent tile
        candidates = [(zi, zj-1),(zi, zj+1),(zi-1, zj),(zi+1, zj)]
        target = None
        for ni, nj in candidates:
            if 0 <= ni < 3 and 0 <= nj < 3:
                target = (ni, nj)
                break

        if target is None:
            print('No adjacent tile to click')
            sys.exit(2)

        print(f"POST /api/game/click -> row={target[0]} col={target[1]}")
        resp = post('/api/game/click', {'row': target[0], 'col': target[1]})
        print(json.dumps(resp, indent=2))

        time.sleep(0.15)
        newstate = get('/api/game/state')
        print('\nSTATE AFTER:')
        print(json.dumps(newstate, indent=2))

    except Exception as e:
        print('TEST ERROR:', e)
        sys.exit(1)
