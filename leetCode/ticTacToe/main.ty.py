def has_won(board, piece, winning_condition) -> bool:
    col_len = len(board)
    row_len = len(board[0])

    for x in range(0, row_len):
        piece_count = 0
        for y in range(0, col_len):
            if board[x][y] == piece:
                piece_count += 1
                if piece_count >= winning_condition:
                    return True
            else:
                piece_count = 0

    for y in range(0, col_len):
        piece_count = 0
        for x in range(0, row_len):
            if board[x][y] == piece:
                piece_count += 1
                if piece_count >= winning_condition:
                    return True
            else:
                piece_count = 0

    for x in range(0, row_len):
        for y in range(0, col_len):
            temp_x = x
            temp_y = y
            piece_count = 0
            checked_pieces = 0
            while temp_x < row_len and temp_y < col_len and checked_pieces < winning_condition:
                if board[temp_x][temp_y] == piece:
                    piece_count += 1

                temp_x += 1
                temp_y += 1
                checked_pieces += 1

            if piece_count >= winning_condition:
                return True

    for x in range(0, row_len):
        for y in range(col_len - 1, -1, -1):
            temp_x = x
            temp_y = y
            piece_count = 0
            checked_pieces = 0
            while temp_x >= row_len and temp_y >= 0 and checked_pieces < winning_condition:
                if board[temp_x][temp_y] == piece:
                    piece_count += 1

                temp_x += 1
                temp_y -= 1
                checked_pieces += 1

            if piece_count >= winning_condition:
                return True

    return False


def has_won_one_loop(board, piece, winning_condition) -> bool:
    DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]
    row_len = len(board)
    col_len = len(board[0])

    for x in range(0, row_len):
        for y in range(0, col_len):
            if board[x][y] == piece:
                for temp_x, temp_y in DIRECTIONS:
                    piece_count = 1
                    curr_x, curr_y = x + temp_x, y + temp_y
                    while 0 <= curr_x < row_len and 0 <= curr_y < col_len and piece_count < winning_condition:
                        if board[curr_x][curr_y] != piece:
                            break

                        piece_count += 1
                        curr_x, curr_y = curr_x + temp_x, curr_y + temp_y

                    if piece_count == winning_condition:
                        return True

    return False


if __name__ == '__main__':
    board = [
        ["X", "O", "X"],
        ["O", "X", "O"],
        [".", ".", "."],
    ]

    result = has_won_one_loop(board, "X", 3)
    print(result)
