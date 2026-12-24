package origins.partybond.root;

import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F089 pure directional line-crossing evaluator; independent motion
 * source must first prove native swept grounded movement for each segment.
 * Stage II finite 6-block horizontal line including its endpoints. Reaching
 * the line is not a crossing; a later exact continuous departure across it
 * completes the crossing. Teleport/replacement/gap is never motion evidence. */
final class OnixDirectionalCrossing {
    static final int LIFE=120,CAST=8,COOLDOWN=240;
    static final int DAMAGE=55,THREAT=180,ROCK_HEAD_PERCENT=18;
    private static final double EPS=1e-8;
    record Line(V a,V b){
        boolean valid(){return a!=null&&b!=null&&a.valid()&&b.valid()&&a.y()==b.y()&&Math.abs(a.distance2(b)-36)<EPS;}
        int side(V p){
            double cross=(b.x()-a.x())*(p.z()-a.z())-(b.z()-a.z())*(p.x()-a.x());
            return Math.abs(cross)<=EPS?0:cross>0?1:-1;
        }
        boolean vertical(V p){return Math.abs(p.y()-a.y())<=.5;}
        boolean within(V p){
            double along=((p.x()-a.x())*(b.x()-a.x())+(p.z()-a.z())*(b.z()-a.z()))/36;
            return along>=-EPS&&along<=1+EPS;
        }
        boolean enters(V from,V to){
            if(!valid()||from==null||to==null||!from.valid()||!to.valid()||!vertical(from)||!vertical(to)||side(from)!=-1||side(to)!=1)return false;
            double dx=b.x()-a.x(),dz=b.z()-a.z(),u=dx*(from.z()-a.z())-dz*(from.x()-a.x()),v=dx*(to.z()-a.z())-dz*(to.x()-a.x());
            double t=u/(u-v);return t>0&&t<1&&within(new V(from.x()+t*(to.x()-from.x()),a.y(),from.z()+t*(to.z()-from.z())));
        }
    }
    record Segment(Object exactNativeMotion,UUID entity,UUID pokemon,Object originalEntity,Object room,long tick,V from,V to,boolean nativeSweptGrounded){
        boolean valid(){
            return exactNativeMotion!=null&&entity!=null&&pokemon!=null&&!entity.equals(new UUID(0,0))&&!pokemon.equals(new UUID(0,0))&&!entity.equals(pokemon)&&originalEntity!=null&&room!=null&&tick>=0&&from!=null&&to!=null&&from.valid()&&to.valid()&&nativeSweptGrounded&&from.distance2(to)>0;
        }
    }
    private record Touch(long tick,V point,Object actor,Object room,UUID pokemon){}
    private final Line line;private final Object room;private final long armed,expires;
    private final Map<UUID,Touch> touching=new HashMap<>();private final Set<UUID> crossed=new HashSet<>(),convertedPokemon=new HashSet<>();
    private final Set<Object> seen=Collections.newSetFromMap(new IdentityHashMap<>());
    private long latest=-1;private boolean closed;
    OnixDirectionalCrossing(Line l,Object exactRoom,long armed){
        if(l==null||!l.valid()||exactRoom==null||armed<0||armed>Long.MAX_VALUE-LIFE)throw new IllegalArgumentException("reviewed exact line");
        line=l;room=exactRoom;this.armed=armed;expires=armed+LIFE;
    }
    /** Only one positive crossing per actual entity/Pokémon lifetime, even
     * if a caller incorrectly presents an alias identity. A consumed native
     * movement object is never replayed. Open line-end is not infinite. */
    boolean observe(Segment move){
        if(closed||move==null||!move.valid()||move.room!=room||move.tick<armed||move.tick>=expires||latest>=0&&move.tick<latest)return false;
        if(seen.size()>=8192||crossed.size()>=4096||touching.size()>=4096){closed=true;touching.clear();return false;}
        latest=move.tick;
        touching.values().removeIf(x->move.tick-x.tick>1);
        if(crossed.contains(move.entity)||convertedPokemon.contains(move.pokemon)||!seen.add(move.exactNativeMotion))return false;
        if(!line.vertical(move.from)||!line.vertical(move.to)){touching.remove(move.entity);return false;}
        var old=touching.remove(move.entity);
        boolean contiguous=old!=null&&move.tick==old.tick+1&&old.point.equals(move.from)&&old.actor==move.originalEntity&&old.room==move.room&&old.pokemon.equals(move.pokemon);
        int before=line.side(move.from),after=line.side(move.to);
        boolean hit=line.enters(move.from,move.to)||contiguous&&before==0&&line.within(move.from)&&after==1;
        if(hit){crossed.add(move.entity);convertedPokemon.add(move.pokemon);return true;}
        if(after==0&&line.within(move.to)&&(before==-1||contiguous&&before==0&&line.within(move.from)))touching.put(move.entity,new Touch(move.tick,move.to,move.originalEntity,move.room,move.pokemon));
        return false;
    }
    /** Native-only adapter obtains the original opaque stock movement object
     * and an exact current read, rather than a caller-provided boolean.
     * Production host must separately bind actual selected owner/line cast. */
    boolean observeNative(NativeOnixGroundedStockMotion reader,int tick){
        if(reader==null)return false;
        var p=reader.actual(tick);
        if(p==null||reader.actual(tick)!=p||p.tick()!=tick)return false;
        var from=p.from();var to=p.to();
        return observe(new Segment(p.operation(),p.entity(),p.pokemon(),p.target(),p.room(),tick,new V(from.x(),from.y(),from.z()),new V(to.x(),to.y(),to.z()),true));
    }
    void close(){closed=true;touching.clear();seen.clear();crossed.clear();convertedPokemon.clear();}
}
