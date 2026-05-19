import javax.swing.JFrame;
import javax.swing.SwingUtilities;

public class Main {
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            Config cfg = Config.getInstance();

            JFrame frame = new JFrame("Бразильські Шашки (Java Edition)");
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.setSize(cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT + 35); // +35 для компенсації рамки вікна ОС
            frame.setResizable(false);
            frame.setLocationRelativeTo(null);

            Game game = new Game();
            frame.add(game);

            frame.setVisible(true);
        });
    }
}