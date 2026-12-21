import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.Consumer;

public class ExceptionBoundary {
    @FunctionalInterface
    private interface BookmarkStore {
        Optional<String> find(String key) throws IOException;
    }

    private static final class BookmarkReadFailed extends RuntimeException {
        BookmarkReadFailed(IOException cause) {
            super("Bookmark read failed", cause);
        }
    }

    private static Optional<String> findBookmark(BookmarkStore store, String key) {
        try {
            return store.find(key);
        } catch (IOException cause) {
            throw new BookmarkReadFailed(cause);
        }
    }

    private static String lookup(BookmarkStore store, String key, Consumer<String> recordEvent) {
        try {
            return findBookmark(store, key).map(label -> "FOUND " + label).orElse("NOT_FOUND");
        } catch (BookmarkReadFailed failure) {
            recordEvent.accept("BOOKMARK_READ_FAILED");
            return "READ_FAILED";
        }
    }

    public static void main(String[] args) {
        List<String> events = new ArrayList<>();
        require(lookup(key -> Optional.of("Reading"), "one", events::add).equals("FOUND Reading"),
                "Found item must be returned");
        require(lookup(key -> Optional.empty(), "missing", events::add).equals("NOT_FOUND"),
                "A missing item is a normal result");
        require(events.isEmpty(), "Success and absence must not emit failure events");

        IOException cause = new IOException("Synthetic storage details");
        BookmarkStore unavailable = key -> { throw cause; };
        try {
            findBookmark(unavailable, "one");
            throw new AssertionError("Expected a read failure");
        } catch (BookmarkReadFailed failure) {
            require(failure.getCause() == cause, "The application error preserves the original cause");
        }

        require(lookup(unavailable, "one", events::add).equals("READ_FAILED"),
                "A read failure must have a distinct public outcome");
        require(events.equals(List.of("BOOKMARK_READ_FAILED")), "Exactly one safe event is recorded");
        System.out.println("PASS: success, absence, cause preservation and one failure event");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
