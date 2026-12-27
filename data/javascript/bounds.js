// keyword rosetta fact-channel plant: javascript / scarcity bounds (gitgalaxy#11519)
// decoy comment: setTimeout(fn, 999);
export function probeScarcityBounds(maxPool) {
  const cfg = {
    maxPoolSize: maxPool,
    maxQueueSize: 64,
    maxRetries: 3,
    maxIterations: 20,
  };
  setTimeout(onExpire, 300);
  setInterval(onTick, 1000);
  const decoy = "setTimeout(fn, 500) maxRetries: 9";
  return { cfg, decoy };
}
