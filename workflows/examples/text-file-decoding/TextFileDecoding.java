import java.io.IOException;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public final class TextFileDecoding {
    public static void main(String[] args) throws IOException {
        Path sample = Files.createTempFile("label-text-", ".txt");
        try {
            verifyValidUtf8(sample);
            verifyMalformedUtf8(sample);
            System.out.println("PASS: UTF-8 text, malformed-input rejection, replacement contrast");
        } finally {
            Files.deleteIfExists(sample);
        }
    }

    private static void verifyValidUtf8(Path sample) throws IOException {
        String label = "\u9752\u8272=teal\r\n";
        Files.writeString(sample, label, StandardCharsets.UTF_8);
        if (!label.equals(Files.readString(sample)) || !label.equals(readUtf8(sample))) {
            throw new AssertionError("Both reads must preserve the label and CRLF");
        }
    }

    private static void verifyMalformedUtf8(Path sample) throws IOException {
        byte[] malformed = {(byte) 0xC3, 0x28};
        Files.write(sample, malformed);
        requireDecodingError(sample);

        String withReplacement = new String(Files.readAllBytes(sample), StandardCharsets.UTF_8);
        if (!withReplacement.equals("\uFFFD(")) {
            throw new AssertionError("The permissive decoder must replace the malformed byte");
        }
    }

    private static String readUtf8(Path path) throws IOException {
        return Files.readString(path, StandardCharsets.UTF_8);
    }

    private static void requireDecodingError(Path path) throws IOException {
        try {
            readUtf8(path);
        } catch (CharacterCodingException expected) {
            return;
        }
        throw new AssertionError("Strict read must reject malformed UTF-8");
    }
}
