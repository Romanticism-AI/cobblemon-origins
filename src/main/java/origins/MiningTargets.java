package origins;

import java.util.*;

/** Tracks the last attempted node per player, including unsuccessful attempts. */
final class MiningTargets<K> {
    private final Map<UUID,K> targets = new HashMap<>();
    private final Map<K,Vein> nodes;

    MiningTargets(Map<K,Vein> nodes) { this.nodes = nodes; }

    void aim(UUID player, K target) {
        K previous = targets.put(player, target);
        if (previous!=null && !previous.equals(target))
            nodes.computeIfPresent(previous, (pos, node) -> node.release(player));
    }

    void disconnect(UUID player) {
        K previous = targets.remove(player);
        if (previous!=null) nodes.computeIfPresent(previous, (pos, node) -> node.release(player));
    }
}
