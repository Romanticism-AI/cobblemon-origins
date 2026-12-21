package origins.partybond.root;

import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.UUID;

/** Private in-memory join/life/gate ledger. Only native independently proven lifecycle events may call it. */
final class PrivateAuthenticatedSessionLedger {
    enum Transition { RESPAWN, WORLD_CHANGE }
    record Snapshot(Object server,Object world,Object actor,Object connection,UUID account,Object nativeProfile){
        boolean valid(){return server!=null&&world!=null&&actor!=null&&connection!=null&&account!=null&&!account.equals(new UUID(0,0))&&nativeProfile!=null;}
        boolean same(Snapshot s){return s!=null&&valid()&&s.valid()&&server==s.server&&world==s.world&&actor==s.actor&&connection==s.connection
            &&account.equals(s.account)&&nativeProfile==s.nativeProfile;}
    }
    static final class Session{
        private final Snapshot snapshot;private final Object login;private final Object life=new Object();private final UUID receiptSession=UUID.randomUUID();
        private Session(Snapshot s,Object l){snapshot=s;login=l;}
        Snapshot snapshot(){return snapshot;} Object login(){return login;} Object life(){return life;} UUID receiptSession(){return receiptSession;}
    }
    private static final class Login{
        final Object login=new Object();Snapshot last;Session current;Object gate;boolean gateRetired;
        Login(Snapshot s){last=s;current=new Session(s,login);}
        void invalidate(){current=null;gate=null;gateRetired=true;}
        void replace(Snapshot s){last=s;current=new Session(s,login);gate=null;gateRetired=false;}
    }
    private final Thread worker=Thread.currentThread();private final boolean enabled;private boolean closed;
    private final HashMap<UUID,Login> accounts=new HashMap<>();private final IdentityHashMap<Object,Boolean> usedEvents=new IdentityHashMap<>(),usedConnections=new IdentityHashMap<>();
    PrivateAuthenticatedSessionLedger(boolean on){enabled=on;}
    private boolean active(){return enabled&&!closed&&Thread.currentThread()==worker;}
    private boolean event(Object e){if(e==null||usedEvents.containsKey(e)||usedEvents.size()>=65536)return false;usedEvents.put(e,Boolean.TRUE);return true;}
    /** Independently proven actual authentication JOIN. Repeat cannot regenerate a revoked life token. */
    Session join(Snapshot s,Object evidence){
        if(!active()||s==null||!s.valid()||evidence==null)return null;
        var prior=accounts.get(s.account);
        if(prior!=null)return prior.last.same(s)?prior.current:null;
        if(accounts.size()>=1024||usedConnections.containsKey(s.connection)||!event(evidence))return null;
        usedConnections.put(s.connection,Boolean.TRUE);var l=new Login(s);accounts.put(s.account,l);return l.current;
    }
    Session current(Snapshot s){
        if(!active()||s==null||!s.valid())return null;
        var l=accounts.get(s.account);if(l==null||l.current==null)return null;
        // A different connection/actor cannot steal or tombstone the existing account lease.
        if(l.last.connection!=s.connection||l.last.actor!=s.actor)return null;
        if(!l.last.same(s)){l.invalidate();return null;}
        return l.current;
    }
    void invalidate(UUID account,Object actor,Object connection){
        if(!active())return;var l=accounts.get(account);if(l!=null&&l.last.actor==actor&&l.last.connection==connection)l.invalidate();
    }
    void invalidateActor(UUID account,Object exactActor){
        if(!active())return;var l=accounts.get(account);if(l!=null&&l.last.actor==exactActor)l.invalidate();
    }
    /** Same authenticated login, but new world/life session only after independent exact native lifecycle event. */
    Session transition(Transition reason,Object oldActor,Object oldWorld,Snapshot replacement,Object evidence){
        if(!active()||reason==null||oldActor==null||oldWorld==null||replacement==null||!replacement.valid())return null;
        var l=accounts.get(replacement.account);
        if(l==null||l.last.actor!=oldActor||l.last.world!=oldWorld||l.last.server!=replacement.server||l.last.connection!=replacement.connection)return null;
        if(reason==Transition.RESPAWN&&replacement.actor==oldActor||reason==Transition.WORLD_CHANGE&&(replacement.actor!=oldActor||replacement.world==oldWorld))return null;
        if(!event(evidence))return null;
        l.replace(replacement);return l.current;
    }
    boolean disconnect(UUID account,Object exactConnection,Object evidence){
        if(!active()||account==null||exactConnection==null)return false;
        var l=accounts.get(account);if(l==null||l.last.connection!=exactConnection||!event(evidence))return false;
        l.invalidate();accounts.remove(account);return true;
    }
    /** Exact authenticated connection is sufficient on verified disconnect, even when native handler no longer has a player. */
    boolean disconnectConnection(Object exactConnection,Object evidence){
        if(!active()||exactConnection==null)return false;
        UUID account=null;
        for(var entry:accounts.entrySet())if(entry.getValue().last.connection==exactConnection){
            if(account!=null)return false;account=entry.getKey();
        }
        return account!=null&&disconnect(account,exactConnection,evidence);
    }
    boolean claimGate(Session session,Object identity){
        if(!active()||session==null||identity==null)return false;
        var l=accounts.get(session.snapshot.account);if(l==null||l.current!=session||l.gateRetired)return false;
        if(l.gate!=null)return l.gate==identity;l.gate=identity;return true;
    }
    boolean exclusiveGate(Session session,Object identity){
        if(!active()||session==null||identity==null)return false;
        var l=accounts.get(session.snapshot.account);return l!=null&&l.current==session&&!l.gateRetired&&l.gate==identity;
    }
    void retireGate(Session session,Object identity){
        if(!exclusiveGate(session,identity))return;var l=accounts.get(session.snapshot.account);l.gate=null;l.gateRetired=true;
    }
    void close(){if(Thread.currentThread()==worker){closed=true;accounts.clear();}}
}
