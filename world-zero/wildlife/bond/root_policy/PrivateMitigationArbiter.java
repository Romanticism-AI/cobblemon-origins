package origins.partybond.root;

import java.util.IdentityHashMap;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;

/** OFF shared single original damage frame. Never combines independently proposed root reductions. */
final class PrivateMitigationArbiter {
    enum Root { F014_FLASH_FIRE,F016_SHELL_GUARD,F018_RALTS_WARD,F019_BRAVE_STANCE,F024_SNOW_HOLLOW,F033_IRON_BRACE,F076_DIRT_BRACE,SOUTH_SUPPORT_WARD,F086_FLASH_FIRE,F088_WATER_ABSORB,STAGE33_CLASS_GUARD,SOUTH_BASIC_WEAKEN,F084_HEARTH_STANCE,F077_GRAIN_DOT,STAGE33_CORRECTED_GUARDIAN,F041_CORRECTED_DUSKULL,F055_CORRECTED_THREAD_GUARD,F033_CORRECTED_ARON }
    interface Writer {
        Root root();
        float before(Object originalSource,float stock,int tick);
        /** Always pair the original normal return even if the selected writer returned unchanged stock. */
        void after(Object originalSource,int tick);
        void revoke();
    }
    record Frame(Object server,Object world,Object actor,Object session,Object life,Object profile,Object room,
                 Object source,Object operation,UUID event,int tick,List<Writer> claims){
        Frame{if(claims!=null)claims=List.copyOf(claims);}
        boolean valid(){return server!=null&&world!=null&&actor!=null&&session!=null&&life!=null&&profile!=null&&room!=null
            &&source!=null&&operation!=null&&event!=null&&!event.equals(new UUID(0,0))&&tick>=0&&claims!=null
            &&claims.size()<=Root.values().length&&claims.stream().allMatch(w->w!=null&&w.root()!=null);}
        boolean same(Frame f){
            if(f==null||!valid()||!f.valid()||server!=f.server||world!=f.world||actor!=f.actor||session!=f.session||life!=f.life
                ||profile!=f.profile||room!=f.room||source!=f.source||operation!=f.operation||!event.equals(f.event)||tick!=f.tick||claims.size()!=f.claims.size())return false;
            for(int i=0;i<claims.size();i++)if(claims.get(i)!=f.claims.get(i)||claims.get(i).root()!=f.claims.get(i).root())return false;
            return true;
        }
    }
    enum Entry { OFF, INVALID, REPLAY, STOCK, CONFLICT, SELECTED }
    private final Thread worker=Thread.currentThread();
    private final IdentityHashMap<Object,Boolean> seenActions=new IdentityHashMap<>();
    private final HashSet<UUID> seenEvents=new HashSet<>();
    private final boolean enabled;
    private Frame active;private Writer selected;private Root selectedRoot;
    private boolean offered,closed,busy;private int clock=-1;
    PrivateMitigationArbiter(boolean enabled){this.enabled=enabled;}
    private boolean usable(){return enabled&&!closed&&Thread.currentThread()==worker;}
    Entry head(Frame frame){
        if(!usable())return Entry.OFF;
        if(busy||active!=null){close();return Entry.OFF;}
        if(frame==null||!frame.valid()||frame.tick<clock)return Entry.INVALID;
        if(seenActions.containsKey(frame.operation)||seenEvents.contains(frame.event))return Entry.REPLAY;
        if(seenActions.size()>=65536){close();return Entry.OFF;}
        seenActions.put(frame.operation,Boolean.TRUE);seenEvents.add(frame.event);clock=frame.tick;
        active=frame;
        if(frame.claims.size()>1)return Entry.CONFLICT;
        if(frame.claims.isEmpty())return Entry.STOCK;
        selected=frame.claims.getFirst();selectedRoot=selected.root();return Entry.SELECTED;
    }
    float operand(Frame frame,float stock){
        if(!usable()||active==null)return stock;
        if(busy||offered||!active.same(frame)||selected!=null&&selected.root()!=selectedRoot){close();return stock;}
        if(!Float.isFinite(stock)||stock<0){close();return stock;}
        offered=true;
        if(selected==null)return stock; // conflict or no claim, inert
        var original=active;var writer=selected;busy=true;
        try{
            float out=writer.before(original.source,stock,original.tick);
            if(!usable()||active!=original||selected!=writer||!Float.isFinite(out)||out<0||out>stock){close();return stock;}
            return out;
        }catch(RuntimeException|LinkageError uncertain){close();return stock;}
        finally{busy=false;}
    }
    /** Return means the original frame was paired, NOT proof of mitigation or native health change. */
    boolean finish(Frame frame){
        if(!usable()||active==null)return false;
        if(busy||!active.same(frame)||selected!=null&&selected.root()!=selectedRoot){close();return false;}
        var original=active;var writer=selected;busy=true;
        try{
            if(offered&&writer!=null)writer.after(original.source,original.tick);
            return usable()&&active==original&&selected==writer;
        }catch(RuntimeException|LinkageError uncertain){close();return false;}
        finally{active=null;selected=null;selectedRoot=null;offered=false;busy=false;}
    }
    void close(){
        if(Thread.currentThread()!=worker||closed)return;
        closed=true;var writer=selected;selected=null;selectedRoot=null;active=null;offered=false;
        if(writer!=null)try{writer.revoke();}catch(RuntimeException|LinkageError ignored){/* already closed */}
    }
    boolean closed(){return closed||!enabled;}
}
