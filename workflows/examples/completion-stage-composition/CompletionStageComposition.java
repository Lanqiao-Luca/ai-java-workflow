import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.function.Function;

public final class CompletionStageComposition {
    public static void main(String[] args) {
        verifyCompletionOrder();
        verifyFirstStageFailure();
        verifySecondStageFailure();
        System.out.println("PASS: dependent result, completion order, and failures");
    }

    private static void verifyCompletionOrder() {
        CompletableFuture<String> bookCode = new CompletableFuture<>();
        CompletableFuture<String> title = new CompletableFuture<>();
        Function<String, CompletableFuture<String>> findTitle = code -> {
            require("B-17".equals(code), "title lookup must receive the book code");
            return title;
        };
        CompletableFuture<String> displayCode = bookCode.thenApply(code -> "Book " + code);
        CompletableFuture<CompletableFuture<String>> nestedTitle = bookCode.thenApply(findTitle);
        CompletableFuture<String> composedTitle = bookCode.thenCompose(findTitle);

        require(!displayCode.isDone() && !nestedTitle.isDone() && !composedTitle.isDone(),
                "the dependents must wait for the book code");
        bookCode.complete("B-17");

        require(displayCode.isDone() && "Book B-17".equals(displayCode.join()),
                "thenApply must produce the mapped code");
        require(nestedTitle.isDone() && nestedTitle.join() == title,
                "the nested outer future must complete with the inner future");
        require(!title.isDone() && !composedTitle.isDone(),
                "the composed result must wait for the title");

        title.complete("Paper Skies");
        require(composedTitle.isDone() && "Paper Skies".equals(composedTitle.join()),
                "the composed result must contain the title");
    }

    private static void verifyFirstStageFailure() {
        CompletableFuture<String> bookCode = new CompletableFuture<>();
        CompletableFuture<String> composedTitle = bookCode.thenCompose(code -> {
            throw new AssertionError("title lookup should be skipped after a failed book lookup");
        });
        IllegalStateException failure = new IllegalStateException("book lookup failed");
        bookCode.completeExceptionally(failure);

        expectFailure(composedTitle, failure);
    }

    private static void verifySecondStageFailure() {
        CompletableFuture<String> bookCode = CompletableFuture.completedFuture("B-17");
        CompletableFuture<String> title = new CompletableFuture<>();
        CompletableFuture<String> composedTitle = bookCode.thenCompose(code -> title);
        IllegalStateException failure = new IllegalStateException("title lookup failed");
        title.completeExceptionally(failure);

        expectFailure(composedTitle, failure);
    }

    private static void expectFailure(CompletableFuture<String> future, Throwable expectedCause) {
        require(future.isCompletedExceptionally(), "the composed result must complete exceptionally");
        try {
            future.join();
        } catch (CompletionException e) {
            require(e.getCause() == expectedCause, "the original failure must be retained");
            return;
        }
        throw new AssertionError("joining a failed result should throw");
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
