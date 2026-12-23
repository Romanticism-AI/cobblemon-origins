package origins.partybond.root;

import java.util.IdentityHashMap;
import java.util.UUID;
import net.minecraft.class_1324;

/** OFF world-local exact temporary slow ledger; native tick/target custody must be supplied by a separate admitted host. */
final class NativeF023SlowLeaseBank {
    enum Result { APPLIED, REFUSED, KEPT, UNKNOWN, OFF }
    enum Source { F023_SILK_LINE,F014_WILL_O_WISP,F017_BUBBLE_BEAM,F028_POWDER_SCATTER,F031_SHADOW_SWIPE,F037_STRING,F037_REEL,F039_LOW_SWEEP,F048_COTTON_SPORE,F049_GREEN_POWDER,F050_NUZZLE,F057_STUN_SPORE,F058_VISCOUS_LENS,F059_FEATHER_WAKE,F059_TERRITORY_SWEEP,F062_VENOM_SILK,F063_ROCK_FURROW,F064_CLIFF_STRIKE,F065_TAILFLARE,F068_HEADLONG_CLAMP,F069_RUBBLE_FAN,CORRECTED_F069_RUBBLE_FAN,F070_CONSTRICT,F071_SCALDING_REST,F073_CAUTERIZING_SHOT,F078_PRESSURE_CHECK,F080_HOOF_SPARK,F088_BUBBLE_RING,F090_MUD_SLAP,F085_PIT_MARKER,F085_SAND_TOMB,F075_DUSK_PEN,F072_DUST_BANK,F076_SCREE_BELLOW,STAGE33_CLASS_REPLY }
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
    private final IdentityHashMap<class_1324,Entry> active=new IdentityHashMap<>(),cleanup=new IdentityHashMap<>();
    private boolean closed,busy;private int clock=-1;
    NativeF023SlowLeaseBank(boolean enabled,Object world,Authority authority){
        if(enabled&&(world==null||authority==null))throw new IllegalArgumentException("missing independent slow host");
        this.world=world;this.authority=authority;closed=!enabled;
    }
    private boolean thread(){return Thread.currentThread()==worker;}
    private void cleanupOwned(){
        for(var it=cleanup.values().iterator();it.hasNext();){
            var e=it.next();
            try{
                if(!NativeExactMovementSlow.owns(e.lease)){it.remove();continue;} // absent or foreign, never clear foreign
                NativeExactMovementSlow.remove(e.lease);
                if(!NativeExactMovementSlow.owns(e.lease))it.remove();
            }catch(RuntimeException|LinkageError uncertain){/* retain exact lease identity; a later cleanup-only native tick may retire it */}
        }
    }
    private void clear(){
        closed=true;cleanup.putAll(active);active.clear();cleanupOwned();
    }
    private boolean sweep(int tick){
        if(!authority.tick(world,tick)||tick<clock){clear();return false;}
        // Missed host callback is not evidence of uninterrupted expiry; retire rather than resume effects.
        if(clock>=0&&tick>clock+1){clear();return false;}
        clock=tick;
        for(var it=active.values().iterator();it.hasNext();){
            var e=it.next();
            if(!NativeExactMovementSlow.owns(e.lease)){clear();return false;}
            if(tick>=e.until||!authority.current(e.target,tick)){
                var r=NativeExactMovementSlow.remove(e.lease);it.remove();
                if(r!=NativeExactMovementSlow.Result.REMOVED){cleanup.put(e.target.attribute,e);clear();return false;}
            }
        }
        return true;
    }
    static boolean reviewed(Source source,int percent,int duration){
        return source==Source.F023_SILK_LINE&&(percent==15&&duration==40||percent==8&&duration==20)
            ||source==Source.F037_STRING&&(percent==22&&duration==40||percent==10&&duration==20)
            ||source==Source.F037_REEL&&percent==35&&duration==30
            ||source==Source.F039_LOW_SWEEP&&(percent==20&&duration==30||percent==10&&duration==20)
            ||source==Source.F048_COTTON_SPORE&&(percent==20&&duration==40||percent==10&&duration==20)
            ||source==Source.F049_GREEN_POWDER&&percent==15&&duration==20
            ||source==Source.F050_NUZZLE&&(percent==24&&duration==40||percent==12&&duration==20)
            ||source==Source.F057_STUN_SPORE&&(percent==30&&duration==40||percent==15&&duration==20)
            ||source==Source.F058_VISCOUS_LENS&&(percent==25&&duration==40||percent==10&&duration==20)
            ||source==Source.F014_WILL_O_WISP&&(percent==20&&duration==40||percent==10&&duration==20)
            ||source==Source.F017_BUBBLE_BEAM&&(percent==15&&duration==40||percent==8&&duration==20)
            ||source==Source.F028_POWDER_SCATTER&&(percent==20&&duration==40||percent==8&&duration==20)
            ||source==Source.F031_SHADOW_SWIPE&&percent==15&&duration==40
            ||source==Source.F059_FEATHER_WAKE&&(percent==20&&duration==40||percent==10&&duration==20)
            ||source==Source.F059_TERRITORY_SWEEP&&percent==15&&duration==20
            ||source==Source.F062_VENOM_SILK&&(percent==20&&duration==40||percent==10&&duration==20)
            ||source==Source.F063_ROCK_FURROW&&(percent==18&&duration==40||percent==8&&duration==20)
            ||source==Source.F064_CLIFF_STRIKE&&(percent==20&&duration==30||percent==10&&duration==15)
            ||source==Source.STAGE33_CLASS_REPLY&&percent==12&&duration==20
            ||source==Source.F076_SCREE_BELLOW&&(percent==25&&duration==40||percent==12&&duration==20)
            ||source==Source.F072_DUST_BANK&&(percent==25&&duration==40||percent==10&&duration==20)
            ||source==Source.F075_DUSK_PEN&&(percent==20&&duration==40||percent==10&&duration==20)
            ||source==Source.F085_PIT_MARKER&&(percent==20&&duration==30||percent==9&&duration==20)
            ||source==Source.F085_SAND_TOMB&&(percent==22&&duration==40||percent==10&&duration==20)
            ||source==Source.F090_MUD_SLAP&&(percent==12&&duration==20||percent==5&&duration==15)
            ||source==Source.F088_BUBBLE_RING&&(percent==20&&duration==30||percent==8&&duration==20)
            ||source==Source.F080_HOOF_SPARK&&(percent==18&&duration==30||percent==8&&duration==20)
            ||source==Source.F078_PRESSURE_CHECK&&(percent==25&&duration==40||percent==10&&duration==20)
            ||source==Source.F073_CAUTERIZING_SHOT&&(percent==30&&duration==40||percent==15&&duration==20)
            ||source==Source.F071_SCALDING_REST&&(percent==25&&duration==40||percent==10&&duration==20)
            ||source==Source.F070_CONSTRICT&&(percent==35&&duration==40||percent==15&&duration==20)
            ||(source==Source.F069_RUBBLE_FAN||source==Source.CORRECTED_F069_RUBBLE_FAN)&&(percent==25&&duration==40||percent==10&&duration==20)
            ||source==Source.F068_HEADLONG_CLAMP&&(percent==30&&duration==40||percent==15&&duration==20)
            ||source==Source.F065_TAILFLARE&&(percent==15&&duration==40||percent==7&&duration==20);
    }
    boolean canOffer(Source source,Target t,int percent,int duration,int tick){
        if(!thread()||closed||busy||t==null||!t.valid()||t.world!=world||tick<0||tick>Integer.MAX_VALUE-40||!reviewed(source,percent,duration))return false;
        busy=true;try{
            if(!sweep(tick)||!authority.current(t,tick))return false;
            var old=active.get(t.attribute);
            return old==null?t.attribute.method_6199(NativeExactMovementSlow.id())==null&&active.size()<1024:old.target.same(t)&&NativeExactMovementSlow.owns(old.lease);
        }catch(RuntimeException|LinkageError denied){clear();return false;}finally{busy=false;}
    }
    Result apply(Target t,int percent,int duration,int tick){return apply(Source.F023_SILK_LINE,t,percent,duration,tick);}
    Result apply(Source source,Target t,int percent,int duration,int tick){
        if(!thread()||closed||busy)return Result.OFF;
        if(t==null||!t.valid()||t.world!=world||tick<0||tick>Integer.MAX_VALUE-40
            ||!reviewed(source,percent,duration))return Result.REFUSED;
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
                if(r.result()==NativeExactMovementSlow.Result.UNKNOWN){
                    if(r.lease()!=null)cleanup.put(t.attribute,new Entry(t,r.lease(),tick+duration));
                    clear();return Result.UNKNOWN;
                }
                return Result.REFUSED;
            }
            active.put(t.attribute,new Entry(t,r.lease(),tick+duration));
            if(!authority.current(t,tick)||!authority.tick(world,tick)){clear();return Result.UNKNOWN;}
            return Result.APPLIED;
        }catch(RuntimeException|LinkageError error){clear();return Result.UNKNOWN;}
        finally{busy=false;}
    }
    boolean advance(int tick){
        if(!thread()||busy||tick<0)return false;busy=true;
        try{if(closed){cleanupOwned();return false;}return sweep(tick);}catch(RuntimeException|LinkageError error){clear();return false;}
        finally{busy=false;}
    }
    void close(){if(thread()&&!busy){if(closed)cleanupOwned();else clear();}}
}
