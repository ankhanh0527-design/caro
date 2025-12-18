from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

BOARD_SIZE = 64


def evaluate_position(board, r, c, p):
    """Tính điểm tiềm năng của ô (r, c) cho người chơi p"""
    total_points = 0
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    opp = 3 - p

    for dr, dc in directions:
        line = []
        # Lấy dãy 9 ô xung quanh ô đang xét
        for i in range(-4, 5):
            nr, nc = r + dr * i, c + dc * i
            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                line.append(board[nr][nc])
            else:
                line.append(-1)  # Cạnh bàn cờ

        # Logic chấm điểm: Ưu tiên tạo dãy hoặc chặn đối thủ
        str_line = "".join([str(x) for x in line])
        target = str(p) * 4
        block = str(opp) * 4

        if target in str_line: total_points += 10000  # Sắp thắng
        if block in str_line: total_points += 8000  # Phải chặn ngay
        if (str(p) * 3) in str_line: total_points += 500

    return total_points


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/ai_move', methods=['POST'])
def ai_move():
    data = request.json
    board = data['board']
    best_score = -1
    best_move = None

    # AI quét tìm nước đi có điểm cao nhất
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == 0:
                # Chỉ xét ô có quân cờ lân cận để tối ưu tốc độ
                has_neighbor = False
                for dr in range(-1, 2):
                    for dc in range(-1, 2):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board[nr][nc] != 0:
                            has_neighbor = True;
                            break

                if has_neighbor:
                    # Điểm = Tấn công + Phòng thủ
                    score = evaluate_position(board, r, c, 2) * 1.2 + evaluate_position(board, r, c, 1)
                    if score > best_score:
                        best_score, best_move = score, (r, c)

    return jsonify({'r': best_move[0], 'c': best_move[1]}) if best_move else jsonify({'r': 32, 'c': 32})


if __name__ == '__main__':
    # Đổi thành 0.0.0.0 để mọi thiết bị trong Wi-Fi có thể vào
    app.run(debug=True, host='0.0.0.0', port=5002)