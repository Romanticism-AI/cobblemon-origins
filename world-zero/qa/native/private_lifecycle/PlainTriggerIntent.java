package origins.qa.lifecycle;

import java.util.IdentityHashMap;
import java.util.Optional;
import static origins.qa.lifecycle.ArrivalClassSnapshot.*;

/** Closed trigger vocabulary and pure binding policy. No packets, commands or journal writes. */
final class PlainTriggerIntent {
    enum Action {
        ARRIVAL_MENU(Window.ARCHIVE_UNBOUND,"owca_input",1),
        ARRIVAL_ARTICUNO(Window.ARCHIVE_UNBOUND,"owca_input",10),
        ARRIVAL_ZAPDOS(Window.ARCHIVE_UNBOUND,"owca_input",20),
        ARRIVAL_MOLTRES(Window.ARCHIVE_UNBOUND,"owca_input",30),
        CLASS_MENU(Window.HOME_CLASS_COURT,"owpa_pick",10),
        CLASS_WARRIOR(Window.HOME_CLASS_COURT,"owpa_pick",1),
        CLASS_ROGUE(Window.HOME_CLASS_COURT,"owpa_pick",2),
        CLASS_HUNTER(Window.HOME_CLASS_COURT,"owpa_pick",3),
        CLASS_MAGE(Window.HOME_CLASS_COURT,"owpa_pick",4),
        CLASS_PRIEST(Window.HOME_CLASS_COURT,"owpa_pick",5),
        RESERVED_GUARDIAN_ATTEMPT(Window.HOME_CLASS_COURT,"owpa_pick",6);
        final Window window;
        final String command;
        Action(Window window,String objective,int integer) {
            this.window=window; this.command="trigger "+objective+" set "+integer;
        }
    }
    /** No normalization: only exact protocol spelling, never user-provided data in a result. */
    static Action classify(String command) {
        if(command==null || command.length()>25) return null;
        for(var approved:Action.values()) if(approved.command.equals(command)) return approved;
        return null;
    }
    record Dispatch(Object executor,Object server,Object world,Object actor,Object handler,Object packet,int elapsedTick,
                    long worldTime,Session admitted,Scope scope,boolean authenticPlainExecutor) {
        boolean same(Dispatch other) {
            return other!=null && executor!=null && server!=null && world!=null && actor!=null && handler!=null
                && packet!=null && authenticPlainExecutor && other.authenticPlainExecutor && admitted!=null && scope!=null
                && executor==other.executor && server==other.server && world==other.world && actor==other.actor
                && handler==other.handler && packet==other.packet && elapsedTick>=0 && elapsedTick==other.elapsedTick
                && worldTime>=0 && worldTime==other.worldTime && admitted.equals(other.admitted) && scope.equals(other.scope);
        }
    }
    /** Native instance identities, not exported by the literal input witness. */
    static final class Lineage {
        private final Dispatch dispatch;
        private boolean claimed,retired;
        private Lineage(Dispatch dispatch) { this.dispatch=dispatch; }
        synchronized boolean context(Object server,Object world,Object actor,Object handler) {
            return !retired&&dispatch.server==server && dispatch.world==world && dispatch.actor==actor && dispatch.handler==handler;
        }
        synchronized boolean frame(Object executor,Object packet,long worldTime) {
            return !retired&&dispatch.executor==executor && dispatch.packet==packet && dispatch.worldTime==worldTime;
        }
        synchronized boolean claimOnce() {
            if(claimed||retired) return false;
            claimed=true;
            return true;
        }
        synchronized void retire(){retired=true;}
        @Override public String toString() { return "[private command lineage]"; }
    }
    record Intent(Session session,int elapsedTick,Scope scope,Action action,Lineage lineage) {
        String canonicalCommand() { return action.command; }
    }
    private final IdentityHashMap<Object,Boolean> seen=new IdentityHashMap<>();
    private Object ownerServer;
    private int lastTick=-1;

    /** One particular packet can produce at most one local read-only observation per tick.
     * Multiple distinct packet objects remain multiple attempts, never merged as successes. */
    synchronized Optional<Intent> accept(Action action,int expectedTick,Dispatch pre,Dispatch post) {
        if(action==null || pre==null || !pre.same(post) || action.window!=pre.scope.window()
                || pre.elapsedTick!=expectedTick || pre.elapsedTick<lastTick || (ownerServer!=null && pre.server!=ownerServer))
            return Optional.empty();
        if((pre.scope.realm()==Realm.ARCHIVE)!=(action.window==Window.ARCHIVE_UNBOUND)) return Optional.empty();
        if(pre.elapsedTick!=lastTick) { seen.clear(); lastTick=pre.elapsedTick; }
        ownerServer=pre.server;
        if(seen.size()>=16 || seen.putIfAbsent(pre.packet,Boolean.TRUE)!=null) return Optional.empty();
        return Optional.of(new Intent(pre.admitted,pre.elapsedTick,pre.scope,action,new Lineage(pre)));
    }
}
