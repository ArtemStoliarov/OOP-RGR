import javax.swing.JPanel;
import java.awt.Color;
import java.awt.FontMetrics;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.RenderingHints;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Game extends JPanel {
    private Config cfg = Config.getInstance();
    private Board board;
    private Color turn;
    private Map<Point, List<Piece>> validMoves;
    private Piece selected;
    private boolean gameOver;
    private String winnerText;
    private boolean showRules;

    private Button btnResign;
    private Button btnRules;
    private Button btnRestart;

    public Game() {
        reset();

        btnResign = new Button(cfg.BOARD_WIDTH + 25, 200, 200, 50, "ЗДАТИСЯ", cfg.MAIN_FONT, this::resign);
        btnRules = new Button(cfg.BOARD_WIDTH + 25, 300, 200, 50, "ПРАВИЛА", cfg.MAIN_FONT, this::toggleRules);
        btnRestart = new Button(cfg.BOARD_WIDTH + 25, 400, 200, 50, "РЕСТАРТ", cfg.MAIN_FONT, this::reset);

        addMouseListener(new MouseAdapter() {
            @Override
            public void mousePressed(MouseEvent e) {
                handleClick(e.getPoint());
            }
        });

        addMouseMotionListener(new MouseAdapter() {
            @Override
            public void mouseMoved(MouseEvent e) {
                Point p = e.getPoint();
                btnResign.checkHover(p);
                btnRules.checkHover(p);
                btnRestart.checkHover(p);
                repaint();
            }
        });
    }

    public void reset() {
        board = new Board();
        turn = cfg.RED;
        validMoves = new HashMap<>();
        selected = null;
        gameOver = false;
        winnerText = "";
        showRules = false;
        repaint();
    }

    private void handleClick(Point pos) {
        if (showRules) {
            btnRules.click(pos);
            repaint();
            return;
        }

        if (pos.x > cfg.BOARD_WIDTH) {
            if (!gameOver) btnResign.click(pos);
            else btnRestart.click(pos);
            btnRules.click(pos);
            repaint();
            return;
        }

        if (!gameOver) {
            int row = pos.y / cfg.SQUARE_SIZE;
            int col = pos.x / cfg.SQUARE_SIZE;
            select(row, col);
            repaint();
        }
    }

    private void select(int row, int col) {
        if (gameOver) return;
        Point p = new Point(row, col);

        if (selected != null) {
            boolean result = movePiece(row, col);
            if (!result) {
                selected = null;
                select(row, col);
            }
        }

        Piece piece = board.getPiece(row, col);
        if (piece != null && piece.color.equals(turn)) {
            Map<Point, List<Piece>> moves = board.getValidMoves(piece);
            if (board.hasAvailableJumps(turn)) {
                Map<Point, List<Piece>> captureMoves = new HashMap<>();
                for (Map.Entry<Point, List<Piece>> entry : moves.entrySet()) {
                    if (!entry.getValue().isEmpty()) {
                        captureMoves.put(entry.getKey(), entry.getValue());
                    }
                }
                moves = captureMoves;
                if (moves.isEmpty()) return;
            }
            selected = piece;
            validMoves = moves;
        }
    }

    private boolean movePiece(int row, int col) {
        Piece targetPiece = board.getPiece(row, col);
        Point targetPoint = new Point(row, col);

        if (selected != null && targetPiece == null && validMoves.containsKey(targetPoint)) {
            board.move(selected, row, col);
            List<Piece> skipped = validMoves.get(targetPoint);

            if (skipped != null && !skipped.isEmpty()) {
                board.remove(skipped);
                selected.move(row, col);

                Map<Point, List<Piece>> nextMoves = board.getValidMoves(selected);
                Map<Point, List<Piece>> nextCaptures = new HashMap<>();
                for (Map.Entry<Point, List<Piece>> entry : nextMoves.entrySet()) {
                    if (!entry.getValue().isEmpty()) {
                        nextCaptures.put(entry.getKey(), entry.getValue());
                    }
                }

                if (!nextCaptures.isEmpty()) {
                    validMoves = nextCaptures;
                    return true;
                }
            }
            changeTurn();
            return true;
        }
        return false;
    }

    private void changeTurn() {
        validMoves.clear();
        selected = null;
        turn = turn.equals(cfg.WHITE) ? cfg.RED : cfg.WHITE;

        String winner = board.winner();
        if (winner == null && !board.hasValidMoves(turn)) {
            winner = turn.equals(cfg.RED) ? "БІЛІ" : "ЧЕРВОНІ";
        }

        if (winner != null) {
            gameOver = true;
            winnerText = "ПЕРЕМІГ: " + winner + "!";
        }
    }

    private void resign() {
        if (!gameOver) {
            gameOver = true;
            String loser = turn.equals(cfg.RED) ? "ЧЕРВОНІ" : "БІЛІ";
            String winner = turn.equals(cfg.RED) ? "БІЛІ" : "ЧЕРВОНІ";
            winnerText = loser + " здалися. " + winner + " виграли!";
        }
    }

    private void toggleRules() {
        showRules = !showRules;
    }

    @Override
    protected void paintComponent(Graphics g) {
        super.paintComponent(g);
        Graphics2D g2d = (Graphics2D) g;
        g2d.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);

        board.draw(g2d);

        if (selected != null) {
            selected.drawHighlight(g2d);
        }

        drawValidMoves(g2d);
        drawSidebar(g2d);

        if (gameOver) drawGameOver(g2d);
        if (showRules) drawRulesOverlay(g2d);
    }

    private void drawValidMoves(Graphics2D g2d) {
        g2d.setColor(cfg.GOLD);
        for (Point p : validMoves.keySet()) {
            int cx = p.y * cfg.SQUARE_SIZE + cfg.SQUARE_SIZE / 2;
            int cy = p.x * cfg.SQUARE_SIZE + cfg.SQUARE_SIZE / 2;
            g2d.fillOval(cx - 15, cy - 15, 30, 30);
        }
    }

    private void drawSidebar(Graphics2D g2d) {
        g2d.setColor(cfg.GREY);
        g2d.fillRect(cfg.BOARD_WIDTH, 0, cfg.SIDEBAR_WIDTH, cfg.BOARD_HEIGHT);

        g2d.setColor(cfg.WHITE);
        g2d.drawLine(cfg.BOARD_WIDTH, 0, cfg.BOARD_WIDTH, cfg.BOARD_HEIGHT);

        String turnTxt = turn.equals(cfg.RED) ? "ЧЕРВОНІ" : "БІЛІ";
        g2d.setFont(cfg.MAIN_FONT);
        g2d.drawString("ХІД: " + turnTxt, cfg.BOARD_WIDTH + 20, 50);

        g2d.setFont(cfg.SMALL_FONT);
        g2d.setColor(cfg.RED);
        g2d.drawString("Червоні: " + board.redLeft, cfg.BOARD_WIDTH + 20, 100);
        g2d.setColor(cfg.WHITE);
        g2d.drawString("Білі: " + board.whiteLeft, cfg.BOARD_WIDTH + 20, 130);

        if (!gameOver) btnResign.draw(g2d);
        else btnRestart.draw(g2d);
        btnRules.draw(g2d);
    }

    private void drawGameOver(Graphics2D g2d) {
        g2d.setColor(new Color(0, 0, 0, 180));
        g2d.fillRect(0, 0, cfg.BOARD_WIDTH, cfg.BOARD_HEIGHT);

        g2d.setColor(cfg.GOLD);
        g2d.setFont(cfg.MAIN_FONT);
        FontMetrics fm = g2d.getFontMetrics();

        String[] words = winnerText.split("\\.");
        int yOffset = 0;
        for (String line : words) {
            String trimmed = line.trim();
            if (!trimmed.isEmpty()) {
                int x = (cfg.BOARD_WIDTH - fm.stringWidth(trimmed)) / 2;
                int y = cfg.BOARD_HEIGHT / 2 + yOffset;
                g2d.drawString(trimmed, x, y);
                yOffset += 50;
            }
        }
    }

    private void drawRulesOverlay(Graphics2D g2d) {
        g2d.setColor(new Color(0, 0, 0, 230));
        g2d.fillRect(0, 0, cfg.BOARD_WIDTH, cfg.BOARD_HEIGHT);

        String[] rules = {
                "ПРАВИЛА (Бразильські шашки):", "- Дошка 8x8, клітинки 1-32", "- Шашки ходять вперед на одну клітинку",
                "- Шашка, що дійшла до кінця, стає дамкою", "- Дамки ходять на всю діагональ",
                "- Бити обов'язково", "- Можна бити назад", "", "Натисніть 'ПРАВИЛА' щоб закрити"
        };

        g2d.setColor(cfg.WHITE);
        g2d.setFont(cfg.RULES_FONT);
        int startY = 150;
        for (String line : rules) {
            g2d.drawString(line, 50, startY);
            startY += 40;
        }
    }
}