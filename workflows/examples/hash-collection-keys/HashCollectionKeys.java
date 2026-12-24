import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

public class HashCollectionKeys {
    private static final class ShelfSlot {
        private final int shelf;
        private final int slot;

        ShelfSlot(int shelf, int slot) {
            this.shelf = shelf;
            this.slot = slot;
        }

        @Override
        public boolean equals(Object other) {
            if (!(other instanceof ShelfSlot)) {
                return false;
            }
            ShelfSlot key = (ShelfSlot) other;
            return shelf == key.shelf && slot == key.slot;
        }

        @Override
        public int hashCode() {
            return 31 * shelf + slot;
        }
    }

    public static void main(String[] args) {
        ShelfSlot first = new ShelfSlot(1, 32);
        ShelfSlot equivalent = new ShelfSlot(1, 32);
        ShelfSlot collision = new ShelfSlot(2, 1);

        require(first.equals(equivalent) && first.hashCode() == equivalent.hashCode(),
                "Equal keys share a hash code");
        require(first.hashCode() == collision.hashCode() && !first.equals(collision),
                "Different slots can share a hash code");

        Set<ShelfSlot> occupied = new HashSet<>();
        require(occupied.add(first), "A new slot is recorded");
        require(occupied.contains(equivalent), "An equivalent key can find the slot");
        require(!occupied.add(equivalent) && occupied.size() == 1, "An equivalent key is deduplicated");
        require(occupied.add(collision) && occupied.size() == 2, "A distinct slot survives a collision");

        Map<ShelfSlot, String> titles = new HashMap<>();
        titles.put(first, "Island Notes");
        require("Island Notes".equals(titles.get(equivalent)), "The equivalent key reads the original title");
        titles.put(equivalent, "Garden Atlas");
        require(titles.size() == 1 && "Garden Atlas".equals(titles.get(first)), "An update keeps the same slot");
        titles.put(collision, "Railway Sketches");
        require(titles.size() == 2
                && "Garden Atlas".equals(titles.get(first))
                && "Railway Sketches".equals(titles.get(collision)), "Colliding keys retain separate titles");

        System.out.println("PASS: equivalent keys, deduplication, updates and collision isolation");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
