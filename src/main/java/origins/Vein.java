package origins;

import java.util.UUID;
import java.util.Objects;

/** A node is updated only after the inventory transaction succeeds. Times are server ticks. */
public record Vein(int tier, long readyAt, UUID owner, int hits, long last) {
    public Vein {
        if (tier < 1 || tier > 3 || readyAt < 0 || hits < 0 || hits >= tier+2 || last < 0
                || (owner == null) != (hits == 0))
            throw new IllegalArgumentException("Nodo inválido");
    }
    public Vein(int tier, long readyAt) { this(tier, readyAt, null, 0, 0); }

    public Vein release(UUID id) { return id.equals(owner) ? new Vein(tier, readyAt) : this; }

    public Vein hit(UUID id, long tick, Adventure.Miner miner) {
        Objects.requireNonNull(id);
        Adventure.check(tick >= readyAt, "Veta agotada");
        miner.eligible(tier);
        boolean reserved = owner != null && tick - last < 60;
        Adventure.check(!reserved || owner.equals(id), "Otro jugador inició la extracción");
        Adventure.check(!reserved || tick - last >= 8, "Espera al siguiente golpe");
        int progress = reserved ? hits+1 : 1;
        if (progress == tier+2) return new Vein(tier, Math.addExact(tick, 600L*tier));
        return new Vein(tier, readyAt, id, progress, tick);
    }
}
