import java.util.ArrayList;
import java.util.List;

public final class SubListRange {
    public static void main(String[] args) {
        verifyHalfOpenView();
        verifyRangeRemoval();
        verifyIndependentCopy();
        System.out.println("PASS: half-open view, range removal, independent copy");
    }

    private static void verifyHalfOpenView() {
        List<String> labels = new ArrayList<>(List.of("oak", "elm", "ash", "fir"));
        List<String> middle = labels.subList(1, 3);
        require(middle.equals(List.of("elm", "ash")), "The end index must be excluded");

        middle.set(0, "beech");
        require(labels.get(1).equals("beech"), "A view replacement must update the source");

        labels.set(2, "pine");
        require(middle.get(1).equals("pine"), "A source replacement must be visible in the view");
    }

    private static void verifyRangeRemoval() {
        List<String> labels = new ArrayList<>(List.of("oak", "elm", "ash", "fir"));
        labels.subList(1, 3).clear();
        require(labels.equals(List.of("oak", "fir")), "Only elements in the selected range must be removed");
    }

    private static void verifyIndependentCopy() {
        List<String> labels = new ArrayList<>(List.of("oak", "elm", "ash", "fir"));
        List<String> saved = new ArrayList<>(labels.subList(1, 3));

        labels.remove(1);
        require(saved.equals(List.of("elm", "ash")), "The copy must survive source removal");

        saved.add("pine");
        require(saved.equals(List.of("elm", "ash", "pine")), "The copy must allow independent additions");
        require(labels.equals(List.of("oak", "ash", "fir")), "An addition to the copy must leave the source alone");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
