import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

public final class ArrayListView {
    public static void main(String[] args) {
        sharesArraySlots();
        copiesIntoResizableList();
        boxesPrimitiveElements();
        System.out.println("PASS: fixed-size view, resizable copy, primitive array conversion");
    }

    private static void sharesArraySlots() {
        String[] labels = {"amber", "teal"};
        List<String> view = Arrays.asList(labels);

        view.set(0, "gold");
        require(labels[0].equals("gold"), "List replacement should reach the array");
        labels[1] = "mint";
        require(view.equals(List.of("gold", "mint")), "Array replacement should reach the list");
        expectUnsupported(() -> view.add("plum"));
        expectUnsupported(() -> view.remove(0));
        require(view.equals(List.of("gold", "mint")), "Rejected changes should leave both values");
    }

    private static void copiesIntoResizableList() {
        String[] labels = {"amber", "teal"};
        List<String> editable = new ArrayList<>(Arrays.asList(labels));

        labels[1] = "mint";
        require(editable.equals(List.of("amber", "teal")), "Copy must keep the original array slots");
        editable.set(0, "gold");
        editable.remove(1);
        editable.add("plum");
        require(editable.equals(List.of("gold", "plum")), "Copy should support edits");
        require(Arrays.equals(labels, new String[]{"amber", "mint"}), "Edits must stay in the copy");
    }

    private static void boxesPrimitiveElements() {
        int[] positions = {2, 4};
        List<int[]> wrapped = Arrays.asList(positions);
        require(wrapped.size() == 1 && wrapped.get(0) == positions, "The only element is the array");

        List<Integer> boxed = Arrays.stream(positions)
                .boxed()
                .collect(Collectors.toCollection(ArrayList::new));
        boxed.add(6);
        require(boxed.equals(List.of(2, 4, 6)), "Boxing should preserve the element order");
    }

    private static void expectUnsupported(Runnable operation) {
        try {
            operation.run();
        } catch (UnsupportedOperationException expected) {
            return;
        }
        throw new AssertionError("Expected UnsupportedOperationException");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
