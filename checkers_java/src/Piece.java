import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Graphics2D;

public class Piece {
    private Config cfg = Config.getInstance();
    public int row, col;
    public Color color;
    public boolean isKing;
    public int x, y;

    public Piece(int row, int col, Color color) {
        this.row = row;
        this.col = col;
        this.color = color;
        this.isKing = false;
        calcPos();
    }

    public void calcPos() {
        this.x = cfg.SQUARE_SIZE * col + cfg.SQUARE_SIZE / 2;
        this.y = cfg.SQUARE_SIZE * row + cfg.SQUARE_SIZE / 2;
    }

    public void makeKing() {
        this.isKing = true;
    }

    public void draw(Graphics2D g2d) {
        int radius = cfg.SQUARE_SIZE / 2 - cfg.PADDING;

        // Outline
        g2d.setColor(cfg.BLACK);
        g2d.fillOval(x - radius - cfg.OUTLINE, y - radius - cfg.OUTLINE, (radius + cfg.OUTLINE) * 2, (radius + cfg.OUTLINE) * 2);

        // Piece
        g2d.setColor(this.color);
        g2d.fillOval(x - radius, y - radius, radius * 2, radius * 2);

        if (this.isKing) {
            int crownRadius = (int)(radius / 2.5);
            g2d.setColor(cfg.GOLD);
            g2d.fillOval(x - crownRadius, y - crownRadius, crownRadius * 2, crownRadius * 2);
        }
    }

    public void drawHighlight(Graphics2D g2d) {
        int radius = cfg.SQUARE_SIZE / 2 - cfg.PADDING + cfg.OUTLINE;
        g2d.setColor(cfg.GOLD);
        g2d.setStroke(new BasicStroke(5));
        g2d.drawOval(x - radius, y - radius, radius * 2, radius * 2);
        g2d.setStroke(new BasicStroke(1));
    }

    public void move(int row, int col) {
        this.row = row;
        this.col = col;
        calcPos();
    }
}