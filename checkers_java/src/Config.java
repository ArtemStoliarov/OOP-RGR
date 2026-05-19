import java.awt.Color;
import java.awt.Font;

public class Config {
    private static Config instance;

    public int BOARD_WIDTH = 800;
    public int BOARD_HEIGHT = 800;
    public int SIDEBAR_WIDTH = 250;
    public int WINDOW_WIDTH = BOARD_WIDTH + SIDEBAR_WIDTH;
    public int WINDOW_HEIGHT = BOARD_HEIGHT;

    public int ROWS = 8;
    public int COLS = 8;
    public int SQUARE_SIZE = BOARD_WIDTH / COLS;

    public int PADDING = 15;
    public int OUTLINE = 3;

    public Color RED = new Color(200, 33, 0);
    public Color WHITE = new Color(240, 240, 240);
    public Color BLACK = new Color(0, 0, 0);
    public Color GREEN = new Color(84, 136, 30);
    public Color GREY = new Color(50, 50, 50);
    public Color BUTTON_COLOR = new Color(70, 70, 70);
    public Color BUTTON_HOVER = new Color(100, 100, 100);
    public Color LAST_MOVE_COLOR = new Color(255, 255, 0, 100); // з альфа-каналом
    public Color CREAM = new Color(240, 230, 140);
    public Color GOLD = new Color(220, 200, 55);

    public Font MAIN_FONT = new Font("Arial", Font.BOLD, 30);
    public Font SMALL_FONT = new Font("Arial", Font.BOLD, 22);
    public Font RULES_FONT = new Font("Arial", Font.PLAIN, 20);

    private Config() {}

    public static Config getInstance() {
        if (instance == null) {
            instance = new Config();
        }
        return instance;
    }
}