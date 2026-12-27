public final class BlankString {
    public static void main(String[] args) {
        checkLabel("missing", null, false);
        checkLabel("empty", "", false);
        checkLabel("ASCII whitespace", " \t", false);
        checkLabel("ideographic space", "\u3000", false);
        checkLabel("non-breaking space", "\u00A0", true);
        checkLabel("color label", "amber", true);

        String ideographicSpace = "\u3000";
        if (ideographicSpace.trim().isEmpty()) {
            throw new AssertionError("trim should leave the ideographic space");
        }
        System.out.println("PASS: six label cases and the trim comparison");
    }

    private static boolean acceptsLabel(String label) {
        return label != null && !label.isBlank();
    }

    private static void checkLabel(String caseName, String label, boolean expected) {
        boolean accepted = acceptsLabel(label);
        if (accepted != expected) {
            throw new AssertionError(caseName + ": expected acceptance " + expected + ", got " + accepted);
        }
    }
}
