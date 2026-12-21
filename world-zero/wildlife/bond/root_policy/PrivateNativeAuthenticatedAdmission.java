package origins.partybond.root;

import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateAuthenticatedSessionLedger.*;

/** OFF lifecycle-backed NativeRootBondEligibility.PrivateAdmission. No login, session service or lifecycle callback registration. */
final class PrivateNativeAuthenticatedAdmission implements NativeRootBondEligibility.PrivateAdmission {
    interface LifecycleAuthority{
        // The future private integration verifies these exact native lifecycle callback witnesses independently.
        // No public packet, item, command tag or captured player UUID authorizes these operations.
        boolean joined(MinecraftServer s,class_3244 handler,Object actualJoinWitness,int tick);
        boolean respawned(MinecraftServer s,class_3222 oldPlayer,class_3222 newPlayer,Object actualRespawnWitness,int tick);
        boolean changedWorld(MinecraftServer s,class_3222 player,class_3218 origin,class_3218 destination,Object actualWorldWitness,int tick);
        boolean disconnected(MinecraftServer s,class_3244 handler,Object actualDisconnectWitness,int tick);
        /** Same independently attested active save, encrypted native channel and accepted lifecycle seat at each query. */
        boolean stillAdmitted(MinecraftServer s,class_3218 world,class_3222 actor,class_3244 handler,int tick);
    }
    private final MinecraftServer server;private final LifecycleAuthority authority;
    private final PrivateAuthenticatedSessionLedger ledger;private boolean closed,busy;
    private PrivateNativeAuthenticatedAdmission(MinecraftServer s,LifecycleAuthority a){server=s;authority=a;ledger=new PrivateAuthenticatedSessionLedger(s!=null);}
    static PrivateNativeAuthenticatedAdmission candidateOnly(boolean on,MinecraftServer s,LifecycleAuthority a){
        if(!on)return new PrivateNativeAuthenticatedAdmission(null,null);
        if(s==null||a==null||!s.method_18854())throw new IllegalArgumentException("exact private admission lifecycle scope");
        return new PrivateNativeAuthenticatedAdmission(s,a);
    }
    private boolean live(int t){
        if(closed||server==null||!server.method_18854())return false;
        if(!server.method_3816()||!server.method_3860()||!server.method_3828()||!server.method_43500()||server.method_3724()){
            close();return false;
        }
        return server.method_3780()==t;
    }
    /** Private integration calls every native tick to retire a session registry if online/profile mode changes. */
    boolean tickAuth(int t){return live(t);}
    private Snapshot snapshot(class_3222 p,int t){
        if(!live(t)||p==null||!(p.method_37908() instanceof class_3218 w)||w.method_8503()!=server||p.method_31481()||!p.method_5805()
            ||p.field_13987==null||p.field_13987.method_32311()!=p||server.method_3760().method_14602(p.method_5667())!=p)return null;
        var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())
            ||!authority.stillAdmitted(server,w,p,p.field_13987,t))return null;
        return new Snapshot(server,w,p,p.field_13987,p.method_5667(),profile);
    }
    /** Genuine online dedicated JOIN observer only. Candidate provides no fabricated join event. */
    Session joined(class_3244 handler,Object witness,int t){
        if(!live(t)||busy||handler==null||witness==null)return null;
        busy=true;
        try{
            var p=handler.method_32311();var s=snapshot(p,t);
            if(s==null||s.connection()!=handler||!authority.joined(server,handler,witness,t)||!s.same(snapshot(p,t)))return null;
            return ledger.join(s,witness);
        }catch(RuntimeException|LinkageError uncertain){close();return null;}
        finally{busy=false;}
    }
    /** A valid native respawn preserves authenticated login identity but mints a new uninterrupted life token. */
    Session respawned(class_3222 oldPlayer,class_3222 newPlayer,class_3218 origin,Object witness,int t){
        if(!live(t)||busy||oldPlayer==null||newPlayer==null||origin==null||witness==null||oldPlayer==newPlayer)return null;
        busy=true;
        try{
            var replacement=snapshot(newPlayer,t);
            if(replacement==null||!oldPlayer.method_5667().equals(newPlayer.method_5667())||origin.method_8503()!=server
                ||!authority.respawned(server,oldPlayer,newPlayer,witness,t)||!replacement.same(snapshot(newPlayer,t)))return null;
            return ledger.transition(Transition.RESPAWN,oldPlayer,origin,replacement,witness);
        }catch(RuntimeException|LinkageError uncertain){close();return null;}
        finally{busy=false;}
    }
    Session changedWorld(class_3222 player,class_3218 origin,class_3218 destination,Object witness,int t){
        if(!live(t)||busy||player==null||origin==null||destination==null||origin==destination||witness==null)return null;
        busy=true;
        try{
            var replacement=snapshot(player,t);
            if(replacement==null||replacement.world()!=destination||origin.method_8503()!=server
                ||!authority.changedWorld(server,player,origin,destination,witness,t)||!replacement.same(snapshot(player,t)))return null;
            return ledger.transition(Transition.WORLD_CHANGE,player,origin,replacement,witness);
        }catch(RuntimeException|LinkageError uncertain){close();return null;}
        finally{busy=false;}
    }
    boolean disconnected(class_3244 handler,Object witness,int t){
        if(!live(t)||busy||handler==null||witness==null)return false;
        busy=true;
        try{
            return authority.disconnected(server,handler,witness,t)&&ledger.disconnectConnection(handler,witness);
        }catch(RuntimeException|LinkageError uncertain){close();return false;}
        finally{busy=false;}
    }
    /** Directly supplies the existing native root admission interface; stable only for exact native life/connection/world. */
    @Override public Object current(MinecraftServer s,class_3218 w,class_3222 actor,int t){
        if(!live(t)||busy||s!=server||w==null||actor==null)return null;
        busy=true;
        try{
            var exact=snapshot(actor,t);
            if(exact==null||exact.world()!=w){
                // A dead/removed old exact actor cannot regain its previous life token on this connection.
                ledger.invalidateActor(actor.method_5667(),actor);
                return null;
            }
            return ledger.current(exact);
        }catch(RuntimeException|LinkageError uncertain){close();return null;}
        finally{busy=false;}
    }
    /** Private integration owner claims one gate per current authenticated life. No caller-supplied admission token accepted.
     * The input authority must verify this same token and gate reference at every stage/dispatch. */
    boolean claimGate(class_3218 w,class_3222 actor,Object exactSession,Object gate,int t){
        var actual=current(server,w,actor,t);return actual==exactSession&&actual instanceof Session s&&ledger.claimGate(s,gate);
    }
    boolean exclusiveGate(class_3218 w,class_3222 actor,Object exactSession,Object gate,int t){
        var actual=current(server,w,actor,t);return actual==exactSession&&actual instanceof Session s&&ledger.exclusiveGate(s,gate);
    }
    void retireGate(class_3218 w,class_3222 actor,Object exactSession,Object gate,int t){
        var actual=current(server,w,actor,t);if(actual==exactSession&&actual instanceof Session s)ledger.retireGate(s,gate);
    }
    void close(){if(server!=null&&server.method_18854()){closed=true;ledger.close();}}
}
