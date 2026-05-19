import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Rectangle;

public class Button {
    private Config cfg = Config.getInstance();
    public Rectangle rect;
    public String text;
    public Runnable action;
    public boolean isHover;
    public Font font;

    public Button(int x, int y, int width, int height, String text, Font font, Runnable action) {
        this.rect = new Rectangle(x, y, width, height);
        this.text = text;
        this.font = font;
        this.action = action;
        this.isHover = false;
    }

    public void draw(Graphics2D g2d) {
        g2d.setColor(isHover ? cfg.BUTTON_HOVER : cfg.BUTTON_COLOR);
        g2d.fillRoundRect(rect.x, rect.y, rect.width, rect.height, 10, 10);

        g2d.setColor(cfg.WHITE);
        g2d.setStroke(new java.awt.BasicStroke(2));
        g2d.drawRoundRect(rect.x, rect.y, rect.width, rect.height, 10, 10);

        g2d.setFont(font);
        FontMetrics fm = g2d.getFontMetrics();
        int textX = rect.x + (rect.width - fm.stringWidth(text)) / 2;
        int textY = rect.y + ((rect.height - fm.getHeight()) / 2) + fm.getAscent();
        g2d.drawString(text, textX, textY);
    }

    public void checkHover(Point pos) {
        this.isHover = rect.contains(pos);
    }

    public void click(Point pos) {
        if (rect.contains(pos) && action != null) {
            action.run();
        }
    }
}