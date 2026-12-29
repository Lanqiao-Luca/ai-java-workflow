import java.util.Collections;
import java.util.Map;
import java.util.Optional;

public final class OptionalMapping {
    private static final Map<String, String> LABELS = Collections.singletonMap("AM", "Amber");

    public static void main(String[] args) {
        verifyNullableMapping();
        verifyOptionalMapping();
        verifyEmptyInputSkipsMapping();
        verifyInvalidOptionalResultIsRejected();
        System.out.println("PASS: nullable map, flattening, skipped mappers, invalid null result");
    }

    private static void verifyNullableMapping() {
        require(Optional.of("AM").map(LABELS::get).equals(Optional.of("Amber")),
                "map must wrap the found label");
        require(Optional.of("XX").map(LABELS::get).equals(Optional.empty()),
                "map must convert a null lookup result to empty");
    }

    private static void verifyOptionalMapping() {
        require(Optional.of("AM").flatMap(OptionalMapping::findLabel).equals(Optional.of("Amber")),
                "flatMap must return the found label in a single Optional");
        require(Optional.of("XX").flatMap(OptionalMapping::findLabel).equals(Optional.empty()),
                "flatMap must preserve an explicitly empty lookup result");
    }

    private static void verifyEmptyInputSkipsMapping() {
        Optional<String> absentCode = Optional.empty();
        require(absentCode.map(code -> {
            throw new AssertionError("map called the mapper on empty input");
        }).equals(Optional.empty()), "map must preserve empty input");
        require(absentCode.flatMap(code -> {
            throw new AssertionError("flatMap called the mapper on empty input");
        }).equals(Optional.empty()), "flatMap must preserve empty input");
    }

    private static void verifyInvalidOptionalResultIsRejected() {
        try {
            Optional.of("AM").flatMap(code -> null);
        } catch (NullPointerException expected) {
            return;
        }
        throw new AssertionError("flatMap must reject a null Optional result");
    }

    private static Optional<String> findLabel(String code) {
        return Optional.ofNullable(LABELS.get(code));
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
