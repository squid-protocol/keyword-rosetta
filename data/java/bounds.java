// keyword rosetta fact-channel plant: java / scarcity bounds (gitgalaxy#11519)
// decoy comment: Executors.newFixedThreadPool(99);
class BoundsProbe {
    static final int MAX_RETRIES = 3;
    static final int MAX_ITERATIONS = 20;

    void probeScarcityBounds(int maxPool) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(maxPool);
        BlockingQueue<String> q = new ArrayBlockingQueue<>(64);
        client.connectTimeout(Duration.ofMillis(200));
        scheduler.scheduleAtFixedRate(task, 0, 15, TimeUnit.SECONDS);
        String decoy = "new Semaphore(16); MAX_RETRIES = 9;";
    }
}
