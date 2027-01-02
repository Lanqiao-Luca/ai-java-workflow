import java.util.HashMap;
import java.util.Map;

public final class MapMergeCounts {
    public static void main(String[] args) {
        Map<String, Integer> cubeCounts = new HashMap<>();

        int firstCount = cubeCounts.merge("amber", 2, Integer::sum);
        int combinedCount = cubeCounts.merge("amber", 3, Integer::sum);
        require(firstCount == 2 && combinedCount == 5 && cubeCounts.get("amber") == 5,
                "the first count and repeated count must both be recorded");

        cubeCounts.put("violet", null);
        int initializedCount = cubeCounts.merge("violet", 4, Integer::sum);
        require(initializedCount == 4 && cubeCounts.get("violet") == 4,
                "a null mapping must accept the incoming count without summing");

        Integer remaining = cubeCounts.merge("amber", -5, (current, delta) -> {
            int total = current + delta;
            return total == 0 ? null : total;
        });
        require(remaining == null && !cubeCounts.containsKey("amber"),
                "a null merge result must remove the mapping");
        require(cubeCounts.size() == 1 && cubeCounts.get("violet") == 4,
                "a correction must affect only the selected color");

        System.out.println("PASS: first count, repeated count, null mapping, and removal");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
