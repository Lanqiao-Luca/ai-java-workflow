import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

public final class StreamListMutability {
    public static void main(String[] args) {
        List<String> tags = Arrays.asList("poetry", "", "history");
        List<String> snapshot = tags.stream()
                .filter(tag -> !tag.isEmpty())
                .toList();
        List<String> editable = tags.stream()
                .filter(tag -> !tag.isEmpty())
                .collect(Collectors.toCollection(ArrayList::new));

        List<String> expected = Arrays.asList("poetry", "history");
        require(snapshot.equals(expected) && editable.equals(expected),
                "both results should follow encounter order");

        verifyAppendRejected(snapshot);
        editable.add("atlas");
        require(editable.equals(Arrays.asList("poetry", "history", "atlas")),
                "the explicitly editable list should keep the appended tag");
        require(snapshot.equals(expected), "the snapshot should keep its original tags");

        System.out.println("PASS stream list order and append behavior");
    }

    private static void verifyAppendRejected(List<String> snapshot) {
        try {
            snapshot.add("atlas");
        } catch (UnsupportedOperationException expected) {
            return;
        }
        throw new AssertionError("Stream.toList should reject append");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
