package origins.partybond.root;
import java.util.*;
import origins.partybond.root.SolosisPressureBook.Key;
/** Exact per-cast two-pulse target mask; only positive actual first hit suppresses second, aliases always refuse. */
final class TaillowTwinMask{
    enum Prior{NEW,MISS,HIT,ALIAS}
    private record Entry(Key key,boolean hit){}
    private final Map<UUID,Entry> entities=new HashMap<>(),pokemon=new HashMap<>();
    Prior prior(Key k){if(k==null||!k.valid())return Prior.ALIAS;var a=entities.get(k.entity());var b=pokemon.get(k.pokemon());if(a==null&&b==null)return Prior.NEW;if(a==null||a!=b||!a.key.same(k))return Prior.ALIAS;return a.hit?Prior.HIT:Prior.MISS;}
    boolean settle(Key k,boolean hit){var prior=prior(k);if(prior==Prior.ALIAS||prior==Prior.HIT||prior==Prior.NEW&&entities.size()>=256)return false;var e=new Entry(k,hit);entities.put(k.entity(),e);pokemon.put(k.pokemon(),e);return true;}
}
