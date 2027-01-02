import java.util.Arrays;
import java.util.Objects;

public final class ByteArraySnapshot {
    private final byte[] bytes;

    public ByteArraySnapshot(byte[] bytes) {
        Objects.requireNonNull(bytes, "bytes");
        this.bytes = Arrays.copyOf(bytes, bytes.length);
    }

    public byte[] getBytes() {
        return Arrays.copyOf(bytes, bytes.length);
    }

    public static void main(String[] args) {
        byte[] pixels = {18, 54, 91};
        byte[] expected = {18, 54, 91};
        ByteArraySnapshot snapshot = new ByteArraySnapshot(pixels);
        require(Arrays.equals(expected, snapshot.getBytes()),
                "The snapshot must keep the initial byte order and length");

        pixels[0] = 42;
        require(Arrays.equals(expected, snapshot.getBytes()),
                "Mutating the input must not change the snapshot");

        byte[] read = snapshot.getBytes();
        read[1] = 0;
        require(Arrays.equals(expected, snapshot.getBytes()),
                "Mutating a returned array must not change the snapshot");

        require(new ByteArraySnapshot(new byte[0]).getBytes().length == 0,
                "An empty input must stay empty");
        verifyNullRejected();

        System.out.println("PASS: byte order and length, both copy boundaries, empty and null input");
    }

    private static void verifyNullRejected() {
        try {
            new ByteArraySnapshot(null);
            throw new AssertionError("A null input must be rejected");
        } catch (NullPointerException expected) {
            // The constructor requires an array reference.
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
