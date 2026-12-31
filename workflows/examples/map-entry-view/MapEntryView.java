import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class MapEntryView {
    public static void main(String[] args) {
        Map<String, Integer> sessionMinutes = new LinkedHashMap<>();
        sessionMinutes.put("Sketching", 10);
        sessionMinutes.put("Folding", 20);

        List<String> visited = new ArrayList<>();
        for (Map.Entry<String, Integer> entry : sessionMinutes.entrySet()) {
            String session = entry.getKey();
            int minutes = entry.getValue();
            visited.add(session + "=" + minutes);
            if ("Sketching".equals(session)) {
                int previous = entry.setValue(15);
                require(previous == minutes, "setValue should return the original duration");
            }
        }

        require(visited.equals(Arrays.asList("Sketching=10", "Folding=20")),
                "entries should provide matching keys and durations in insertion order");
        require(Integer.valueOf(15).equals(sessionMinutes.get("Sketching")),
                "entry update should reach the original map");
        require(Integer.valueOf(20).equals(sessionMinutes.get("Folding")),
                "entry update should affect only the selected session");
        verifyReadOnlyEntry(sessionMinutes);

        System.out.println("PASS: entry traversal, write-through update, and read-only rejection");
    }

    private static void verifyReadOnlyEntry(Map<String, Integer> sessionMinutes) {
        Map<String, Integer> readOnly = Collections.unmodifiableMap(sessionMinutes);
        Map.Entry<String, Integer> entry = readOnly.entrySet().iterator().next();
        try {
            entry.setValue(25);
        } catch (UnsupportedOperationException expected) {
            require(Integer.valueOf(15).equals(sessionMinutes.get("Sketching")),
                    "the rejected update should preserve the stored duration");
            return;
        }
        throw new AssertionError("the read-only entry should reject the update");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
