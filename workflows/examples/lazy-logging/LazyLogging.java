import java.util.ArrayList;
import java.util.List;
import java.util.logging.Handler;
import java.util.logging.Level;
import java.util.logging.LogRecord;
import java.util.logging.Logger;

public final class LazyLogging {
    private int evaluations;

    public static void main(String[] args) {
        new LazyLogging().run();
    }

    private void run() {
        List<String> messages = new ArrayList<>();
        Logger logger = Logger.getAnonymousLogger();
        logger.setUseParentHandlers(false);
        logger.addHandler(new Handler() {
            @Override
            public void publish(LogRecord record) {
                messages.add(record.getMessage());
            }

            @Override
            public void flush() {}

            @Override
            public void close() {}
        });
        logger.setLevel(Level.INFO);

        logger.log(Level.FINE, "{0}", summarize());
        require(evaluations == 1 && messages.isEmpty(), "Eager argument was evaluated without logging");

        logger.fine(this::summarize);
        require(evaluations == 1 && messages.isEmpty(), "Disabled supplier must not evaluate");

        logger.setLevel(Level.FINE);
        logger.fine(this::summarize);
        require(evaluations == 2 && messages.equals(List.of("tiles=7")),
                "Enabled supplier must evaluate once and publish the summary");
        System.out.println("PASS: eager argument, disabled supplier, enabled supplier");
    }

    private String summarize() {
        evaluations++;
        return "tiles=7";
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
