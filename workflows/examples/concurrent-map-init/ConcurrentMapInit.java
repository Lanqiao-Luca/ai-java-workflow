import java.util.concurrent.Callable;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Function;

public final class ConcurrentMapInit {
    private static final long TIMEOUT_SECONDS = 5;

    public static void main(String[] args) throws Exception {
        verifyConcurrentSuccess();
        verifyNullLeavesKeyAbsent();
        verifyExceptionLeavesKeyAbsent();
        System.out.println("PASS: shared initialization, null result, failed initialization");
    }

    private static void verifyConcurrentSuccess() throws Exception {
        ConcurrentHashMap<String, Integer> values = new ConcurrentHashMap<>();
        AtomicInteger initializations = new AtomicInteger();
        Function<String, Integer> initialize = key -> {
            initializations.incrementAndGet();
            return 7;
        };
        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        Callable<Integer> lookup = () -> {
            ready.countDown();
            require(start.await(TIMEOUT_SECONDS, TimeUnit.SECONDS), "Worker timed out before start");
            return values.computeIfAbsent("beacon", initialize);
        };

        ExecutorService executor = Executors.newFixedThreadPool(2);
        try {
            Future<Integer> first = executor.submit(lookup);
            Future<Integer> second = executor.submit(lookup);
            require(ready.await(TIMEOUT_SECONDS, TimeUnit.SECONDS), "Workers did not become ready");
            start.countDown();
            require(Integer.valueOf(7).equals(first.get(TIMEOUT_SECONDS, TimeUnit.SECONDS)),
                    "First lookup must return the initialized value");
            require(Integer.valueOf(7).equals(second.get(TIMEOUT_SECONDS, TimeUnit.SECONDS)),
                    "Second lookup must return the initialized value");
            require(initializations.get() == 1, "The shared value must be computed once");
            require(Integer.valueOf(7).equals(values.get("beacon")), "The map must retain the value");
        } finally {
            executor.shutdownNow();
        }
    }

    private static void verifyNullLeavesKeyAbsent() {
        ConcurrentHashMap<String, Integer> values = new ConcurrentHashMap<>();
        require(values.computeIfAbsent("trail", key -> null) == null, "A null result must be returned");
        require(!values.containsKey("trail"), "A null result must leave the key absent");
        require(values.computeIfAbsent("trail", key -> 3) == 3, "A later call can initialize the key");
    }

    private static void verifyExceptionLeavesKeyAbsent() {
        ConcurrentHashMap<String, Integer> values = new ConcurrentHashMap<>();
        IllegalStateException failure = new IllegalStateException("Fictional value is unavailable");
        try {
            values.computeIfAbsent("ridge", key -> {
                throw failure;
            });
            throw new AssertionError("Initialization must propagate the failure");
        } catch (IllegalStateException actual) {
            require(actual == failure, "Initialization must propagate the original failure");
        }
        require(!values.containsKey("ridge"), "A failed initializer must leave the key absent");
        require(values.computeIfAbsent("ridge", key -> 5) == 5, "A later call can initialize the key");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
