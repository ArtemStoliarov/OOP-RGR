import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.Point;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Board {
    private Config cfg = Config.getInstance();
    private Piece[][] board;
    public int redLeft = 12;
    public int whiteLeft = 12;
    private int[] lastMove = null; // from_r, from_c, to_r, to_c

    public Board() {
        board = new Piece[cfg.ROWS][cfg.COLS];
        createBoard();
    }

    private void createBoard() {
        for (int row = 0; row < cfg.ROWS; row++) {
            for (int col = 0; col < cfg.COLS; col++) {
                if (col % 2 == ((row + 1) % 2)) {
                    if (row < 3) {
                        board[row][col] = new Piece(row, col, cfg.RED);
                    } else if (row > 4) {
                        board[row][col] = new Piece(row, col, cfg.WHITE);
                    }
                }
            }
        }
    }

    public void draw(Graphics2D g2d) {
        g2d.setColor(cfg.GREEN);
        g2d.fillRect(0, 0, cfg.BOARD_WIDTH, cfg.BOARD_HEIGHT);

        int squareNum = 1;
        for (int row = 0; row < cfg.ROWS; row++) {
            for (int col = 0; col < cfg.COLS; col++) {
                if ((row % 2 == 0 && col % 2 == 0) || (row % 2 != 0 && col % 2 != 0)) {
                    g2d.setColor(cfg.CREAM);
                    g2d.fillRect(col * cfg.SQUARE_SIZE, row * cfg.SQUARE_SIZE, cfg.SQUARE_SIZE, cfg.SQUARE_SIZE);
                } else {
                    g2d.setColor(new Color(150, 100, 50));
                    g2d.setFont(cfg.SMALL_FONT);
                    g2d.drawString(String.valueOf(squareNum), col * cfg.SQUARE_SIZE + 5, row * cfg.SQUARE_SIZE + 20);
                    squareNum++;
                }
            }
        }

        drawLastMove(g2d);

        for (int row = 0; row < cfg.ROWS; row++) {
            for (int col = 0; col < cfg.COLS; col++) {
                if (board[row][col] != null) {
                    board[row][col].draw(g2d);
                }
            }
        }
    }

    private void drawLastMove(Graphics2D g2d) {
        if (lastMove != null) {
            g2d.setColor(cfg.LAST_MOVE_COLOR);
            g2d.fillRect(lastMove[1] * cfg.SQUARE_SIZE, lastMove[0] * cfg.SQUARE_SIZE, cfg.SQUARE_SIZE, cfg.SQUARE_SIZE);
            g2d.fillRect(lastMove[3] * cfg.SQUARE_SIZE, lastMove[2] * cfg.SQUARE_SIZE, cfg.SQUARE_SIZE, cfg.SQUARE_SIZE);
        }
    }

    public void move(Piece piece, int row, int col) {
        lastMove = new int[]{piece.row, piece.col, row, col};
        board[piece.row][piece.col] = null;
        board[row][col] = piece;
        piece.move(row, col);

        if ((row == 0 && piece.color.equals(cfg.WHITE)) || (row == cfg.ROWS - 1 && piece.color.equals(cfg.RED))) {
            piece.makeKing();
        }
    }

    public Piece getPiece(int row, int col) {
        if (row < 0 || row >= cfg.ROWS || col < 0 || col >= cfg.COLS) return null;
        return board[row][col];
    }

    public void remove(List<Piece> pieces) {
        for (Piece p : pieces) {
            if (p != null) {
                board[p.row][p.col] = null;
                if (p.color.equals(cfg.RED)) redLeft--;
                else whiteLeft--;
            }
        }
    }

    public String winner() {
        if (redLeft <= 0) return "БІЛІ";
        if (whiteLeft <= 0) return "ЧЕРВОНІ";
        return null;
    }

    public boolean hasAvailableJumps(Color color) {
        for (int row = 0; row < cfg.ROWS; row++) {
            for (int col = 0; col < cfg.COLS; col++) {
                Piece piece = board[row][col];
                if (piece != null && piece.color.equals(color)) {
                    Map<Point, List<Piece>> moves = getValidMoves(piece);
                    for (List<Piece> skipped : moves.values()) {
                        if (!skipped.isEmpty()) return true;
                    }
                }
            }
        }
        return false;
    }

    public boolean hasValidMoves(Color color) {
        for (int row = 0; row < cfg.ROWS; row++) {
            for (int col = 0; col < cfg.COLS; col++) {
                Piece piece = board[row][col];
                if (piece != null && piece.color.equals(color)) {
                    if (!getValidMoves(piece).isEmpty()) return true;
                }
            }
        }
        return false;
    }

    public Map<Point, List<Piece>> getValidMoves(Piece piece) {
        Map<Point, List<Piece>> moves = new HashMap<>();
        int row = piece.row;
        int col = piece.col;

        if (piece.isKing) {
            moves.putAll(getKingMoves(piece, row, col, -1, -1));
            moves.putAll(getKingMoves(piece, row, col, -1, 1));
            moves.putAll(getKingMoves(piece, row, col, 1, -1));
            moves.putAll(getKingMoves(piece, row, col, 1, 1));
            moves.putAll(getKingCaptures(piece, row, col, new ArrayList<>()));
        } else {
            int[] moveRows = piece.color.equals(cfg.RED) ? new int[]{1} : new int[]{-1};
            for (int rStep : moveRows) {
                for (int cStep : new int[]{-1, 1}) {
                    int newR = row + rStep;
                    int newC = col + cStep;
                    if (newR >= 0 && newR < cfg.ROWS && newC >= 0 && newC < cfg.COLS) {
                        if (board[newR][newC] == null) {
                            moves.put(new Point(newR, newC), new ArrayList<>());
                        }
                    }
                }
            }
            moves.putAll(getPawnCaptures(piece, row, col, new ArrayList<>()));
        }

        // Обов'язкове максимальне биття
        int maxSkipped = 0;
        for (List<Piece> skipped : moves.values()) {
            if (skipped.size() > maxSkipped) maxSkipped = skipped.size();
        }

        Map<Point, List<Piece>> finalMoves = new HashMap<>();
        if (maxSkipped > 0) {
            for (Map.Entry<Point, List<Piece>> entry : moves.entrySet()) {
                if (entry.getValue().size() == maxSkipped) {
                    finalMoves.put(entry.getKey(), entry.getValue());
                }
            }
            return finalMoves;
        }

        return moves;
    }

    private Map<Point, List<Piece>> getKingMoves(Piece piece, int row, int col, int dr, int dc) {
        Map<Point, List<Piece>> moves = new HashMap<>();
        int curR = row + dr;
        int curC = col + dc;
        while (curR >= 0 && curR < cfg.ROWS && curC >= 0 && curC < cfg.COLS) {
            if (board[curR][curC] == null) {
                moves.put(new Point(curR, curC), new ArrayList<>());
            } else {
                break;
            }
            curR += dr;
            curC += dc;
        }
        return moves;
    }

    private Map<Point, List<Piece>> getKingCaptures(Piece piece, int row, int col, List<Piece> skippedBase) {
        Map<Point, List<Piece>> moves = new HashMap<>();
        int[][] dirs = {{-1, -1}, {-1, 1}, {1, -1}, {1, 1}};

        for (int[] dir : dirs) {
            int dr = dir[0], dc = dir[1];
            int curR = row + dr, curC = col + dc;
            Piece skippedInDir = null;

            while (curR >= 0 && curR < cfg.ROWS && curC >= 0 && curC < cfg.COLS) {
                Piece target = board[curR][curC];
                if (target != null) {
                    if (target.color.equals(piece.color) || skippedBase.contains(target)) break;
                    else {
                        if (skippedInDir == null) skippedInDir = target;
                        else break;
                    }
                } else {
                    if (skippedInDir != null) {
                        List<Piece> newSkipped = new ArrayList<>(skippedBase);
                        newSkipped.add(skippedInDir);
                        Point p = new Point(curR, curC);

                        if (!moves.containsKey(p) || newSkipped.size() > moves.get(p).size()) {
                            moves.put(p, newSkipped);
                        }

                        Map<Point, List<Piece>> further = getKingCaptures(piece, curR, curC, newSkipped);
                        for (Map.Entry<Point, List<Piece>> e : further.entrySet()) {
                            if (!moves.containsKey(e.getKey()) || e.getValue().size() > moves.get(e.getKey()).size()) {
                                moves.put(e.getKey(), e.getValue());
                            }
                        }
                    }
                }
                curR += dr;
                curC += dc;
            }
        }
        return moves;
    }

    private Map<Point, List<Piece>> getPawnCaptures(Piece piece, int row, int col, List<Piece> skippedBase) {
        Map<Point, List<Piece>> moves = new HashMap<>();
        int[][] dirs = {{-1, -1}, {-1, 1}, {1, -1}, {1, 1}};
        for (int[] dir : dirs) {
            int dr = dir[0], dc = dir[1];
            int midR = row + dr, midC = col + dc;
            int endR = row + 2 * dr, endC = col + 2 * dc;
            if (endR >= 0 && endR < cfg.ROWS && endC >= 0 && endC < cfg.COLS) {
                Piece midPiece = board[midR][midC];
                Piece endPiece = board[endR][endC];
                if (midPiece != null && !midPiece.color.equals(piece.color) && endPiece == null) {
                    if (skippedBase.contains(midPiece)) continue;
                    List<Piece> newSkipped = new ArrayList<>(skippedBase);
                    newSkipped.add(midPiece);
                    Point p = new Point(endR, endC);

                    if (!moves.containsKey(p) || newSkipped.size() > moves.get(p).size()) {
                        moves.put(p, newSkipped);
                    }

                    Map<Point, List<Piece>> further = getPawnCaptures(piece, endR, endC, newSkipped);
                    for (Map.Entry<Point, List<Piece>> e : further.entrySet()) {
                        if (!moves.containsKey(e.getKey()) || e.getValue().size() > moves.get(e.getKey()).size()) {
                            moves.put(e.getKey(), e.getValue());
                        }
                    }
                }
            }
        }
        return moves;
    }
}