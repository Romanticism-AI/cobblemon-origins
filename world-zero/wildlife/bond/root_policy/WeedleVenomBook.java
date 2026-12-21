package origins.partybond.root;
import java.util.*;
import java.util.function.Predicate;
import origins.partybond.root.SolosisPressureBook.Key;
/** Exact own max3 shared duration, one or all doses atomically consumed from same native identity. */
final class WeedleVenomBook{
    record Dose(Key key,int count,int expires){}
    private final Map<UUID,Dose> rows=new HashMap<>();
    Dose read(Key k){if(k==null||!k.valid())return null;var d=rows.get(k.entity());return d!=null&&d.key.same(k)?d:null;}
    boolean alias(Key k){if(k==null||!k.valid())return true;if(rows.containsKey(k.entity())&&read(k)==null)return true;for(var d:rows.values())if(d.key.pokemon().equals(k.pokemon())&&!d.key.same(k))return true;return false;}
    boolean canGrant(Key k){return !alias(k)&&(read(k)!=null||rows.size()<256);}
    boolean grant(Key k,int t){if(!canGrant(k)||t<0||t>Integer.MAX_VALUE-140)return false;var d=read(k);rows.put(k.entity(),new Dose(k,Math.min(3,d==null||t>=d.expires?1:d.count+1),t+140));return true;}
    int consume(Dose d,int amount,int t){if(d==null||amount<1||amount>d.count||t<0||t>=d.expires||rows.get(d.key.entity())!=d)return -1;
        if(amount==d.count)rows.remove(d.key.entity());else rows.put(d.key.entity(),new Dose(d.key,d.count-amount,d.expires));return amount;}
    void remove(Key k){var d=read(k);if(d!=null)rows.remove(k.entity(),d);}
    void purge(int t,Predicate<Dose> invalid){rows.values().removeIf(d->t>=d.expires||invalid.test(d));}
    int size(){return rows.size();}void clear(){rows.clear();}
}
