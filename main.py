import pygame
import chess
import sys

pygame.init()

SIZE   = 560
CELL   = SIZE // 8
PANEL  = 200
WHITE  = (240, 217, 181)
BROWN  = (181, 136, 99)
SEL    = (100, 200, 100, 160)
LAST   = (200, 200, 100, 120)
BG     = (30, 30, 40)
TEXT_C = (220, 220, 220)

PIECES = {}

def load_pieces():
    import urllib.request, os, tempfile
    piece_chars = {
        chess.Piece(chess.PAWN,   chess.WHITE): '♙',
        chess.Piece(chess.KNIGHT, chess.WHITE): '♘',
        chess.Piece(chess.BISHOP, chess.WHITE): '♗',
        chess.Piece(chess.ROOK,   chess.WHITE): '♖',
        chess.Piece(chess.QUEEN,  chess.WHITE): '♕',
        chess.Piece(chess.KING,   chess.WHITE): '♔',
        chess.Piece(chess.PAWN,   chess.BLACK): '♟',
        chess.Piece(chess.KNIGHT, chess.BLACK): '♞',
        chess.Piece(chess.BISHOP, chess.BLACK): '♝',
        chess.Piece(chess.ROOK,   chess.BLACK): '♜',
        chess.Piece(chess.QUEEN,  chess.BLACK): '♛',
        chess.Piece(chess.KING,   chess.BLACK): '♚',
    }
    font = pygame.font.SysFont("segoeuisymbol,symbola,dejavusans", CELL - 8, bold=True)
    for piece, ch in piece_chars.items():
        surf = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
        color = (255,255,255) if piece.color == chess.WHITE else (20,20,20)
        shadow = (80,80,80) if piece.color == chess.WHITE else (200,200,200)
        text = font.render(ch, True, shadow)
        surf.blit(text, (2, 2))
        text = font.render(ch, True, color)
        surf.blit(text, (0, 0))
        PIECES[piece] = surf

def sq_to_xy(sq, flipped=False):
    col = chess.square_file(sq)
    row = 7 - chess.square_rank(sq)
    if flipped:
        col, row = 7 - col, 7 - row
    return col * CELL, row * CELL

def xy_to_sq(x, y, flipped=False):
    col = x // CELL
    row = y // CELL
    if flipped:
        col, row = 7 - col, 7 - row
    return chess.square(col, 7 - row)

def draw_board(screen, board, selected, last_move, flipped):
    for r in range(8):
        for c in range(8):
            color = WHITE if (r + c) % 2 == 0 else BROWN
            pygame.draw.rect(screen, color, (c*CELL, r*CELL, CELL, CELL))

    if last_move:
        for sq in [last_move.from_square, last_move.to_square]:
            x, y = sq_to_xy(sq, flipped)
            s = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
            s.fill(LAST)
            screen.blit(s, (x, y))

    if selected is not None:
        x, y = sq_to_xy(selected, flipped)
        s = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
        s.fill(SEL)
        screen.blit(s, (x, y))
        for move in board.legal_moves:
            if move.from_square == selected:
                tx, ty = sq_to_xy(move.to_square, flipped)
                dot = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
                pygame.draw.circle(dot, (50,200,50,120), (CELL//2, CELL//2), CELL//5)
                screen.blit(dot, (tx, ty))

    for sq in chess.SQUARES:
        piece = board.piece_at(sq)
        if piece and piece in PIECES:
            x, y = sq_to_xy(sq, flipped)
            screen.blit(PIECES[piece], (x, y))

def draw_panel(screen, board, font, small):
    px = SIZE + 10
    pygame.draw.rect(screen, BG, (SIZE, 0, PANEL, SIZE))
    turn  = "White" if board.turn == chess.WHITE else "Black"
    color = (240,240,240) if board.turn == chess.WHITE else (120,120,120)
    screen.blit(font.render("CHESS", True, TEXT_C), (px, 10))
    screen.blit(small.render(f"Turn: {turn}", True, color), (px, 55))
    if board.is_check():
        screen.blit(small.render("CHECK!", True, (220,50,50)), (px, 80))
    screen.blit(small.render("F  - flip board", True, TEXT_C), (px, 130))
    screen.blit(small.render("U  - undo move", True, TEXT_C), (px, 155))
    screen.blit(small.render("R  - new game", True, TEXT_C), (px, 180))

def main():
    screen = pygame.display.set_mode((SIZE + PANEL, SIZE))
    pygame.display.set_caption("Chess")
    clock  = pygame.time.Clock()
    font   = pygame.font.SysFont("monospace", 28, bold=True)
    small  = pygame.font.SysFont("monospace", 18)

    load_pieces()

    board     = chess.Board()
    selected  = None
    last_move = None
    flipped   = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f: flipped = not flipped
                if event.key == pygame.K_r:
                    board = chess.Board(); selected = None; last_move = None
                if event.key == pygame.K_u and board.move_stack:
                    board.pop(); selected = None; last_move = board.peek() if board.move_stack else None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                x, y = event.pos
                if x < SIZE:
                    sq = xy_to_sq(x, y, flipped)
                    if selected is None:
                        piece = board.piece_at(sq)
                        if piece and piece.color == board.turn:
                            selected = sq
                    else:
                        move = chess.Move(selected, sq)
                        # Pawn promotion auto-queen
                        if board.piece_at(selected) and board.piece_at(selected).piece_type == chess.PAWN:
                            if (board.turn == chess.WHITE and chess.square_rank(sq) == 7) or \
                               (board.turn == chess.BLACK and chess.square_rank(sq) == 0):
                                move = chess.Move(selected, sq, promotion=chess.QUEEN)
                        if move in board.legal_moves:
                            board.push(move)
                            last_move = move
                            selected  = None
                            if board.is_checkmate():
                                winner = "Black" if board.turn == chess.WHITE else "White"
                                pygame.display.flip()
                                pygame.time.wait(300)
                                screen.blit(font.render(f"{winner} wins!", True, (50,220,50)),
                                            (SIZE//2-90, SIZE//2-20))
                                pygame.display.flip()
                                pygame.time.wait(3000)
                                board = chess.Board(); last_move = None
                        else:
                            piece = board.piece_at(sq)
                            selected = sq if (piece and piece.color == board.turn) else None

        screen.fill((50, 50, 60))
        draw_board(screen, board, selected, last_move, flipped)
        draw_panel(screen, board, font, small)
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
