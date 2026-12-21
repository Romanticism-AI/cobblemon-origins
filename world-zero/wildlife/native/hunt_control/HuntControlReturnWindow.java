package origins.hunt.control;

import java.util.HashMap;
import java.util.UUID;

/** Small private in-memory recovery fence: no effect, no spawn, no permission.
 * Closing the controller releases shared ownership immediately; re-admission
 * of the same original is a fresh native review after a finite saved-clock wait. */
public final class HuntControlReturnWindow {
    private static final int MAX=256;
    private record Original(UUID world,UUID entity,UUID pokemon){
        boolean valid(){return id(world)&&id(entity)&&id(pokemon);}
        boolean aliases(Original x){return world.equals(x.world)
            &&(entity.equals(x.entity)||entity.equals(x.pokemon)||pokemon.equals(x.pokemon)||pokemon.equals(x.entity));}
    }
    private final HashMap<Original,Long> until=new HashMap<>();
    private static boolean id(UUID x){return x!=null&&(x.getLeastSignificantBits()!=0||x.getMostSignificantBits()!=0);}
    public synchronized boolean available(UUID world,UUID entity,UUID pokemon,long tick){
        Original key=new Original(world,entity,pokemon);
        if(!key.valid()||tick<0||tick>Long.MAX_VALUE-600)return false;
        prune(world,tick);
        return until.size()<MAX&&until.keySet().stream().noneMatch(key::aliases);
    }
    /** Called before an independently authorized telegraph/effect. A failed
     * delivery may conservatively reserve this short window; it cannot grant anything. */
    public synchronized boolean reserve(UUID world,UUID entity,UUID pokemon,long tick,int duration){
        Original key=new Original(world,entity,pokemon);
        if(!key.valid()||tick<0||tick>Long.MAX_VALUE-600||duration<1||duration>600)return false;
        prune(world,tick);
        if(until.size()>=MAX&&!until.containsKey(key))return false;
        if(until.keySet().stream().anyMatch(x->!x.equals(key)&&key.aliases(x)))return false;
        until.merge(key,tick+duration,Math::max);
        return true;
    }
    /** Other worlds have independent saved clocks and may not prune this one. */
    private void prune(UUID world,long tick){until.entrySet().removeIf(x->x.getKey().world.equals(world)&&x.getValue()<=tick);}
}
