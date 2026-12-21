import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.stream.Collectors;

public class CollectionSnapshot {
    private static final class Bookmark {
        private String label;

        Bookmark(String label) {
            this.label = label;
        }
    }

    private static List<String> snapshotLabels(List<Bookmark> source) {
        return source.stream()
                .map(bookmark -> bookmark.label)
                .collect(Collectors.toUnmodifiableList());
    }

    public static void main(String[] args) {
        Bookmark first = new Bookmark("Read later");
        List<Bookmark> source = new ArrayList<>(List.of(first));
        List<Bookmark> view = Collections.unmodifiableList(source);
        List<Bookmark> shallowCopy = List.copyOf(source);
        List<String> labels = snapshotLabels(source);

        source.add(new Bookmark("Reference"));
        require(view.size() == 2, "The view follows source membership");
        require(shallowCopy.size() == 1, "The shallow copy preserves membership");

        first.label = "Read today";
        require(shallowCopy.get(0).label.equals("Read today"), "The shallow copy shares its element");
        require(labels.equals(List.of("Read later")), "The value snapshot keeps the original label");

        try {
            labels.add("Mutable result");
            throw new AssertionError("The result allowed mutation");
        } catch (UnsupportedOperationException expected) {
            System.out.println("PASS: source membership, element mutation and immutable output");
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
