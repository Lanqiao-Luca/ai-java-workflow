import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;

public class ClockBoundary {
    private static boolean isReservationActive(Instant expiresAt, Clock clock) {
        return clock.instant().isBefore(expiresAt);
    }

    public static void main(String[] args) {
        Instant expiresAt = Instant.parse("2030-01-01T20:00:00Z");
        Clock before = Clock.fixed(expiresAt.minusMillis(1), ZoneOffset.UTC);
        Clock atDeadline = Clock.fixed(expiresAt, ZoneOffset.UTC);
        Clock after = Clock.fixed(expiresAt.plusMillis(1), ZoneOffset.UTC);

        require(isReservationActive(expiresAt, before), "Reservation is active before the deadline");
        require(!isReservationActive(expiresAt, atDeadline), "Reservation expires at the deadline");
        require(!isReservationActive(expiresAt, after), "Reservation stays expired after the deadline");

        Clock eastOfUtc = atDeadline.withZone(ZoneOffset.ofHours(8));
        require(eastOfUtc.instant().equals(atDeadline.instant()), "Both clocks use the same instant");
        require(LocalDate.now(atDeadline).equals(LocalDate.of(2030, 1, 1)), "UTC is still January 1");
        require(LocalDate.now(eastOfUtc).equals(LocalDate.of(2030, 1, 2)), "UTC+08:00 is January 2");

        System.out.println("PASS: before, at and after the deadline, and calendar dates in two offsets");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
