package origins.partybond.root;

import java.util.IdentityHashMap;
import java.util.UUID;
import net.minecraft.class_1324;

/** OFF world-local exact temporary slow ledger; native tick/target custody must be supplied by a separate admitted host. */
final class NativeF023SlowLeaseBank {
    enum Result { APPLIED, REFUSED, KEPT, UNKNOWN, OFF }
    record Target(Object world,Object entity,UUID uuid,Object room,class_1324 attribute,boolean eligible){
        boolean valid(){return world!=null&&entity!=null&&uuid!=null&&!uuid.equals(new UUID(0,0))&&room!=null&&attribute!=null&&eligible;}
        boolean same(Target t){return t!=null&&valid()&&t.valid()&&world==t.world&&entity==t.entity&&uuid.equals(t.uuid)&&room==t.room&&attribute==t.attribute;}
    }
    interface Authority {
        /** Independent same loaded actual entity, same room, alive and eligible; callback must be current native host tick. */
        boolean current(Target target,int tick);
        boolean tick(Object world,int tick);
    }
    private record Entry(Target target,NativeExactMovementSlow.Lease lease,int until){}
    private final Thread worker=Thread.currentThread();
    private final Object world;private final Authority authority;
    private final IdentityHashMap<class_1324,Entry> active=new IdentityHashMap<>();
    private boolean closed,busy;private int clock=-1;
    NativeF023SlowLeaseBank(boolean enabled,Object world,Authority authority){
        if(enabled&&(world==null||authority==null))throw new IllegalArgumentException("missing independent slow host");
        this.world=world;this.authority=authority;closed=!enabled;
    }
    private boolean thread(){return Thread.currentThread()==worker;}
    private void clear(){
        for(var e:active.values())NativeExactMovementSlow.remove(e.lease);
        active.clear();closed=true;
    }
    private boolean sweep(int tick){
        if(!authority.tick(world,tick)||tick<clock){clear();return false;}
        // Missed host callback is not evidence of uninterrupted expiry; retire rather than resume effects.
        if(clock>=0&&tick>clock+1){clear();return false;}
        clock=tick;
        for(var it=active.values().iterator();it.hasNext();){
            var e=it.next();
            if(tick>=e.until||!authority.current(e.target,tick)){
                var r=NativeExactMovementSlow.remove(e.lease);it.remove();
                if(r!=NativeExactMovementSlow.Result.REMOVED){clear();return false;}
            }
        }
        return true;
    }
    Result apply(Target t,int percent,int duration,int tick){
        if(!thread()||closed||busy)return Result.OFF;
        if(t==null||!t.valid()||t.world!=world||tick<0||tick>Integer.MAX_VALUE-40
            ||!((percent==15&&duration==40)||(percent==8&&duration==20)))return Result.REFUSED;
        busy=true;
        try{
            if(!sweep(tick))return Result.UNKNOWN;
            if(!authority.current(t,tick))return Result.REFUSED;
            var old=active.get(t.attribute);
            if(old!=null){
                if(!old.target.same(t)){clear();return Result.UNKNOWN;}
                // Strongest only; equal or weaker crossings never refresh the existing effect.
                if(old.lease.percent()>=percent)return Result.KEPT;
                if(NativeExactMovementSlow.remove(old.lease)!=NativeExactMovementSlow.Result.REMOVED){clear();return Result.UNKNOWN;}
                active.remove(t.attribute);
            }
            if(active.size()>=1024||!authority.current(t,tick))return Result.REFUSED;
            var r=NativeExactMovementSlow.add(t.attribute,percent);
            if(r.result()!=NativeExactMovementSlow.Result.APPLIED){
                if(r.result()==NativeExactMovementSlow.Result.UNKNOWN){clear();return Result.UNKNOWN;}
                return Result.REFUSED;
            }
            active.put(t.attribute,new Entry(t,r.lease(),tick+duration));
            if(!authority.current(t,tick)||!authority.tick(world,tick)){clear();return Result.UNKNOWN;}
            return Result.APPLIED;
        }catch(RuntimeException|LinkageError error){clear();return Result.UNKNOWN;}
        finally{busy=false;}
    }
    boolean advance(int tick){
        if(!thread()||closed||busy||tick<0)return false;busy=true;
        try{return sweep(tick);}catch(RuntimeException|LinkageError error){clear();return false;}
        finally{busy=false;}
    }
    void close(){if(thread()&&!closed&&!busy)clear();}
}
