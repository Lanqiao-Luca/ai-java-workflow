import java.util.concurrent.CountDownLatch;

public final class ThreadInterruption {
    public static void main(String[] args) throws InterruptedException {
        awaitReady(new CountDownLatch(0));
        propagatesInterruption();
        restoresInterruptionWhenTranslating();
        System.out.println("PASS: ready wait, interruption propagation, interrupt flag restoration");
    }

    private static void awaitReady(CountDownLatch ready) throws InterruptedException {
        ready.await();
    }

    private static void awaitWithoutCheckedException(CountDownLatch ready) {
        try {
            awaitReady(ready);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Readiness wait interrupted", interrupted);
        }
    }

    private static void propagatesInterruption() {
        Thread.currentThread().interrupt();
        try {
            awaitReady(new CountDownLatch(0));
            throw new AssertionError("Interrupted wait must not report readiness");
        } catch (InterruptedException expected) {
            require(!Thread.currentThread().isInterrupted(), "Latch should clear the flag when it throws");
        } finally {
            Thread.interrupted();
        }
    }

    private static void restoresInterruptionWhenTranslating() {
        Thread.currentThread().interrupt();
        try {
            awaitWithoutCheckedException(new CountDownLatch(0));
            throw new AssertionError("Translated interruption must not report readiness");
        } catch (IllegalStateException failure) {
            require(failure.getCause() instanceof InterruptedException, "Original interruption must remain the cause");
            require(Thread.currentThread().isInterrupted(), "Thread interrupt flag must be restored");
        } finally {
            Thread.interrupted();
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
