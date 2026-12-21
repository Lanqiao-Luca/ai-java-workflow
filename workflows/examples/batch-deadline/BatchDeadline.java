import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CancellationException;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

public class BatchDeadline {
    private static List<String> outcomes(List<String> keys, List<Future<String>> futures)
            throws InterruptedException {
        List<String> results = new ArrayList<>();
        for (int index = 0; index < futures.size(); index++) {
            String key = keys.get(index);
            try {
                results.add(key + " SUCCESS " + futures.get(index).get());
            } catch (CancellationException cancelled) {
                results.add(key + " CANCELLED");
            } catch (ExecutionException failed) {
                results.add(key + " FAILED " + failed.getCause().getClass().getSimpleName());
            }
        }
        return results;
    }

    public static void main(String[] args) throws InterruptedException {
        CountDownLatch release = new CountDownLatch(1);
        List<Callable<String>> tasks = List.of(
                () -> {
                    release.await();
                    return "Slow bookmark";
                },
                () -> "Reference",
                () -> { throw new IOException("Synthetic read failure"); });
        List<String> keys = List.of("slow", "ready", "failed");
        ExecutorService workers = Executors.newFixedThreadPool(2);
        List<String> results;
        try {
            results = outcomes(keys, workers.invokeAll(tasks, 1500, TimeUnit.MILLISECONDS));
        } finally {
            release.countDown();
            workers.shutdownNow();
            if (!workers.awaitTermination(5, TimeUnit.SECONDS)) {
                throw new AssertionError("The example workers did not stop");
            }
        }

        List<String> expected = List.of(
                "slow CANCELLED", "ready SUCCESS Reference", "failed FAILED IOException");
        if (!results.equals(expected)) {
            throw new AssertionError("Unexpected results " + results);
        }
        System.out.println("PASS: shared timeout, exact input order, and three distinct outcomes");
    }
}
