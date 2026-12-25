import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

public class ResourceClosing {
    private static final class Resource implements AutoCloseable {
        private final String name;
        private final List<String> closed;
        private final IOException closeFailure;

        Resource(String name, List<String> closed, IOException closeFailure) {
            this.name = name;
            this.closed = closed;
            this.closeFailure = closeFailure;
        }

        @Override
        public void close() throws IOException {
            closed.add(name);
            if (closeFailure != null) {
                throw closeFailure;
            }
        }
    }

    private static Resource openIndex(List<String> closed, IOException openFailure, IOException closeFailure)
            throws IOException {
        if (openFailure != null) {
            throw openFailure;
        }
        return new Resource("index", closed, closeFailure);
    }

    private static IOException runRead(
            List<String> closed, IOException openFailure, IOException readFailure, IOException closeFailure) {
        try (Resource document = new Resource("document", closed, null);
             Resource index = openIndex(closed, openFailure, closeFailure)) {
            if (readFailure != null) {
                throw readFailure;
            }
        } catch (IOException failure) {
            return failure;
        }
        throw new AssertionError("Expected the synthetic operation to fail");
    }

    public static void main(String[] args) {
        IOException readFailure = new IOException("Synthetic read failure");
        IOException closeFailure = new IOException("Synthetic close failure");
        IOException openFailure = new IOException("Synthetic open failure");

        List<String> closed = new ArrayList<>();
        IOException primary = runRead(closed, null, readFailure, closeFailure);
        require(primary == readFailure, "The read failure remains primary");
        require(List.of(primary.getSuppressed()).equals(List.of(closeFailure)),
                "The close failure is retained");
        require(closed.equals(List.of("index", "document")), "Resources close in reverse order");

        closed.clear();
        require(runRead(closed, null, null, closeFailure) == closeFailure, "A close-only failure propagates");
        require(closed.equals(List.of("index", "document")), "The other resource still closes");

        closed.clear();
        require(runRead(closed, openFailure, null, null) == openFailure, "The index open failure propagates");
        require(closed.equals(List.of("document")), "Only the opened resource closes");

        System.out.println("PASS: reverse closing order, suppressed failure and partial initialization");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
