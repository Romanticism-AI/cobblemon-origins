package origins.gustbreak;

import java.util.UUID;

/** One actual synchronous add frame; ordinary chunk loads are not insertion evidence. */
public final class GustbreakInsertionCorrelation {
    public record Expected(Object world,Object entity,Object pokemon,UUID e,UUID p,long savedTick) {}
    private final Thread owner=Thread.currentThread();
    private Expected trying;
    private boolean sawLoad,poisoned;
    public boolean begin(Expected e){
        if(Thread.currentThread()!=owner||trying!=null||e==null||e.world==null||e.entity==null||e.pokemon==null
            ||e.e==null||e.p==null||e.savedTick<0)return false;
        trying=e;sawLoad=false;poisoned=false;
        return true;
    }
    public void loaded(Object w,Object e,Object p,UUID entity,UUID pokemon,long tick) {
        if(Thread.currentThread()!=owner||trying==null)return;
        if(trying.entity!=e&&!trying.e.equals(entity)&&!trying.p.equals(pokemon))return;
        if(sawLoad||e!=trying.entity||p!=trying.pokemon||w!=trying.world||!trying.e.equals(entity)
            ||!trying.p.equals(pokemon)||tick!=trying.savedTick){poisoned=true;return;}
        sawLoad=true;
    }
    public void unloaded(Object w,Object e){
        if(Thread.currentThread()==owner&&trying!=null&&e==trying.entity)poisoned=true;
    }
    public boolean finish(Expected e,boolean returnedTrue,boolean stillOriginal){
        if(Thread.currentThread()!=owner||trying==null)return false;
        boolean matched=e==trying&&returnedTrue&&stillOriginal&&sawLoad&&!poisoned;
        trying=null;sawLoad=false;poisoned=false;
        return matched;
    }
}
