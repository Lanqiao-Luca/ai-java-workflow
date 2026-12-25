import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

public final class IteratorRemoval {
    public static void main(String[] args) {
        removesAdjacentDrafts();
        requiresNextBeforeEachRemoval();
        rejectsRemovalFromUnmodifiableList();
        System.out.println("PASS: adjacent drafts, iterator state, unsupported removal");
    }

    private static void removesAdjacentDrafts() {
        List<String> labels = new ArrayList<>(
                List.of("intro", "draft-blue", "draft-green", "credits"));
        Iterator<String> iterator = labels.iterator();
        while (iterator.hasNext()) {
            if (iterator.next().startsWith("draft-")) {
                iterator.remove();
            }
        }
        if (!labels.equals(List.of("intro", "credits"))) {
            throw new AssertionError("Expected to keep intro and credits in order: " + labels);
        }
    }

    private static void requiresNextBeforeEachRemoval() {
        List<String> labels = new ArrayList<>(List.of("draft-blue", "credits"));
        Iterator<String> iterator = labels.iterator();
        expectThrows(IllegalStateException.class, iterator::remove);
        iterator.next();
        iterator.remove();
        expectThrows(IllegalStateException.class, iterator::remove);
        if (!labels.equals(List.of("credits"))) {
            throw new AssertionError("Exactly one label should be removed: " + labels);
        }
    }

    private static void rejectsRemovalFromUnmodifiableList() {
        Iterator<String> iterator = List.of("draft-blue").iterator();
        iterator.next();
        expectThrows(UnsupportedOperationException.class, iterator::remove);
    }

    private static void expectThrows(Class<? extends RuntimeException> expected, Runnable action) {
        try {
            action.run();
        } catch (RuntimeException error) {
            if (expected.isInstance(error)) {
                return;
            }
            throw new AssertionError("Expected " + expected.getSimpleName(), error);
        }
        throw new AssertionError("Expected " + expected.getSimpleName());
    }
}
