package origins.nativeproof.ashenegg;

import java.util.*;

/** Small, read-only proof candidate. No authority to seal an egg or grant anything. */
final class AshenEggWitness {
    static final String SITE="ashencrown", REALM="moltres";
    static final Cell DAIS=new Cell(204,162,2147);
    static final Cell BASE=new Cell(204,161,2147);
    static final List<Cell> PADS=List.of(new Cell(201,161,2146),new Cell(201,161,2148));
    static final List<String> FLOORS=List.of("minecraft:obsidian","minecraft:blackstone");
    record Cell(int x,int y,int z) {}
    // Constructor values originate from the future reviewed, server-owned
    // victory store. A click never selects the run, winner or faction.
    record Victory(UUID deployment,String run,UUID guardian,UUID nativeBattle,UUID faction,
                   List<UUID> owners,int ticket,int group,long acceptedWorldTick,long expiresWorldTick) {
        Victory {
            owners=List.copyOf(owners);
            if (!valid(deployment)||run==null||!run.matches("[0-9a-f]{32}")
                    ||!valid(guardian)||!valid(nativeBattle)||!valid(faction)
                    ||owners.size()!=2||owners.stream().anyMatch(x -> !valid(x))||
                    owners.getFirst().equals(owners.getLast()) || ticket<1 || group<1
                    ||acceptedWorldTick<0 || expiresWorldTick<=acceptedWorldTick
                    ||expiresWorldTick-acceptedWorldTick>1200)
                throw new IllegalArgumentException("not an exact two-seat Ashen Crown observation window");
        }
        private static boolean valid(UUID id){return id!=null&&(id.getMostSignificantBits()!=0||id.getLeastSignificantBits()!=0);}
        int seat(UUID owner){return owners.indexOf(owner);}
        boolean current(long tick){return acceptedWorldTick<=tick&&tick<expiresWorldTick;}
    }
    record Sample(Victory victory,UUID owner,int role,long observedWorldTick,Cell feet,Cell hit) {}
    record Seen(Victory authoritative,UUID actor,long worldTick,Cell pad,Cell packetHit,Cell serverFirstHit,
                boolean authenticated,boolean exactWorld,boolean adventureGrounded,boolean canonicalSeat,
                boolean loadedFingerprints,boolean emptyMainHand,boolean identicalFace) {}
    private final Victory pinned;
    private final Sample[] seen=new Sample[2];
    private boolean retired;
    private long newestTick=-1;
    AshenEggWitness(Victory victory){pinned=Objects.requireNonNull(victory);}
    Optional<Sample> inspect(Seen e) {
        if (retired || e==null || !pinned.equals(e.authoritative()) || !pinned.current(e.worldTick())
                ||e.worldTick()<newestTick || !e.authenticated() || !e.exactWorld() ||
                !e.adventureGrounded() || !e.canonicalSeat() || !e.loadedFingerprints() ||
                !e.emptyMainHand() || !e.identicalFace() || !DAIS.equals(e.packetHit()) || !DAIS.equals(e.serverFirstHit()))
            return Optional.empty();
        int seat=pinned.seat(e.actor());
        if(seat<0 || !PADS.get(seat).equals(e.pad()) || seen[seat]!=null) return Optional.empty();
        newestTick=e.worldTick();
        var s=new Sample(pinned,e.actor(),seat+1,e.worldTick(),e.pad(),DAIS);
        seen[seat]=s; // At most two immutable observations; not a ritual completion.
        return Optional.of(s);
    }
    List<Sample> samples(){
        if(retired)return List.of();
        return Arrays.stream(seen).filter(Objects::nonNull).toList();
    }
    void retire(){retired=true;Arrays.fill(seen,null);}
}
