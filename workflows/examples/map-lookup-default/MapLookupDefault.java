import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

public final class MapLookupDefault {
    private static final String DEFAULT_LABEL = "Untitled";

    public static void main(String[] args) {
        Map<String, String> labels = new HashMap<>();
        labels.put("header", "Trail guide");
        labels.put("footer", null);

        verify(labels, "sidebar", false, null, DEFAULT_LABEL, DEFAULT_LABEL);
        verify(labels, "footer", true, null, null, DEFAULT_LABEL);
        verify(labels, "header", true, "Trail guide", "Trail guide", "Trail guide");

        System.out.println("PASS: missing key, explicit null, and assigned label");
    }

    private static String fallbackForNull(Map<String, String> labels, String key) {
        String label = labels.get(key);
        return label == null ? DEFAULT_LABEL : label;
    }

    private static void verify(Map<String, String> labels, String key, boolean present,
            String storedLabel, String missingFallbackResult, String nullFallbackResult) {
        require(labels.containsKey(key) == present, key + ": mapping presence");
        require(Objects.equals(labels.get(key), storedLabel), key + ": get");
        require(Objects.equals(labels.getOrDefault(key, DEFAULT_LABEL), missingFallbackResult),
                key + ": fallback only for missing key");
        require(Objects.equals(fallbackForNull(labels, key), nullFallbackResult),
                key + ": fallback for missing or null label");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
