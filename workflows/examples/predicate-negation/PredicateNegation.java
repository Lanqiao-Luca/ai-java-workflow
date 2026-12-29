import java.util.Arrays;
import java.util.List;
import java.util.Objects;
import java.util.function.Predicate;
import java.util.stream.Collectors;

public final class PredicateNegation {
    public static void main(String[] args) {
        Predicate<String> isEmpty = String::isEmpty;
        Predicate<String> keepNonEmpty = Predicate.not(String::isEmpty);
        require(!keepNonEmpty.test(""), "Negation must reject an empty label");
        require(keepNonEmpty.test("indigo"), "Negation must accept a nonempty label");

        List<String> labels = Arrays.asList(null, "indigo", "", " ", null, "amber");
        List<String> expected = Arrays.asList("indigo", " ", "amber");
        List<String> filtered = retainLabels(labels, keepNonEmpty);
        require(filtered.equals(expected), "Filtering must keep nonempty labels in order");
        require(filtered.equals(retainLabels(labels, isEmpty.negate())),
                "Both negation forms must return the same labels");

        System.out.println("PASS: negation, null handling and encounter order, equivalent predicates");
    }

    private static List<String> retainLabels(List<String> labels, Predicate<String> filter) {
        return labels.stream()
                .filter(Objects::nonNull)
                .filter(filter)
                .collect(Collectors.toList());
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
