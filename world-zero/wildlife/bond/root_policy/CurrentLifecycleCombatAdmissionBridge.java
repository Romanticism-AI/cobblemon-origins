package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CombatLifecycleEvidence;

/** Actual typed bridge from current private QA lifecycle callbacks to combat admission. OFF, never registers a listener. */
public final class CurrentLifecycleCombatAdmissionBridge implements CombatLifecycleEvidence.Observer,PrivateNativeAuthenticatedAdmission.LifecycleAuthority {
    public interface LifeTransitionAuthority{
        /** Future independently attested genuine Fabric respawn/world transition, not a synthetic callback. */
        boolean respawned(MinecraftServer s,class_3222 oldPlayer,class_3222 newPlayer,Object witness,int tick);
        boolean changedWorld(MinecraftServer s,class_3222 player,class_3218 oldWorld,class_3218 newWorld,Object witness,int tick);
    }
    private final MinecraftServer server;private final LifeTransitionAuthority transitions;private final String geometry;private final String archive;
    private final PrivateNativeAuthenticatedAdmission admission;private CombatLifecycleEvidence evidence;private boolean retired,ticking;private int lastCombatTick=-1;
    private record GateSeat(class_3218 world,class_3222 actor,class_3244 connection,Object session,PrivateNativeCombatInputGate gate){}
    private final Map<UUID,GateSeat> combatGates=new LinkedHashMap<>();
    private final ServerTickEvents.EndTick endTick=this::tickCombatGates;
    private CurrentLifecycleCombatAdmissionBridge(MinecraftServer s,LifeTransitionAuthority transitions,String geometry){this(s,transitions,geometry,"");}
    private CurrentLifecycleCombatAdmissionBridge(MinecraftServer s,LifeTransitionAuthority transitions,String geometry,String archive){
        server=s;this.transitions=transitions;this.geometry=geometry;this.archive=archive;admission=PrivateNativeAuthenticatedAdmission.candidateOnly(s!=null,s,this);
    }
    public static CurrentLifecycleCombatAdmissionBridge candidateOnly(boolean on,MinecraftServer server,LifeTransitionAuthority transitions){
        if(!on)return new CurrentLifecycleCombatAdmissionBridge(null,null,"");
        if(server==null||!server.method_18854())throw new IllegalArgumentException("exact private current lifecycle scope");
        return new CurrentLifecycleCombatAdmissionBridge(server,transitions,"7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95");
    }
    public static CurrentLifecycleCombatAdmissionBridge expandedCandidateOnly(boolean on,MinecraftServer server,LifeTransitionAuthority transitions){
        if(!on)return new CurrentLifecycleCombatAdmissionBridge(null,null,"");
        if(server==null||!server.method_18854())throw new IllegalArgumentException("exact expanded private scope");
        return new CurrentLifecycleCombatAdmissionBridge(server,transitions,"bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c");
    }
    public static CurrentLifecycleCombatAdmissionBridge successorCandidateOnly(boolean on,MinecraftServer server,LifeTransitionAuthority transitions){
        if(!on)return new CurrentLifecycleCombatAdmissionBridge(null,null,"");
        if(server==null||!server.method_18854())throw new IllegalArgumentException("exact successor private scope");
        return new CurrentLifecycleCombatAdmissionBridge(server,transitions,"860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06");
    }
    public static CurrentLifecycleCombatAdmissionBridge regionalCandidateOnly(boolean on,MinecraftServer server,LifeTransitionAuthority transitions){
        if(!on)return new CurrentLifecycleCombatAdmissionBridge(null,null,"");
        if(server==null||!server.method_18854())throw new IllegalArgumentException("exact regional private scope");
        return new CurrentLifecycleCombatAdmissionBridge(server,transitions,"02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7");
    }
    public static CurrentLifecycleCombatAdmissionBridge lateCommercialCandidateOnly(boolean on,MinecraftServer server,LifeTransitionAuthority transitions){
        if(!on)return new CurrentLifecycleCombatAdmissionBridge(null,null,"");
        if(server==null||!server.method_18854())throw new IllegalArgumentException("exact late commercial private scope");
        return new CurrentLifecycleCombatAdmissionBridge(server,transitions,"31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9","94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260");
    }
    public static CurrentLifecycleCombatAdmissionBridge lateWorkshopCandidateOnly(boolean on,MinecraftServer server,LifeTransitionAuthority transitions){
        if(!on)return new CurrentLifecycleCombatAdmissionBridge(null,null,"");
        if(server==null||!server.method_18854())throw new IllegalArgumentException("exact late workshop private scope");
        return new CurrentLifecycleCombatAdmissionBridge(server,transitions,"31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9","e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913");
    }
    /** Bind once to the exact CurrentCombatCallbacks.evidence returned by the reviewed current factory, before any callback.
     * This is composition of unregistered candidates, not an event-registration API. */
    public boolean bindEvidence(CombatLifecycleEvidence proof){
        if(server==null||retired||!server.method_18854()||proof==null||!proof.isCurrentFactory()||!proof.boundTo(server)||!geometry.equals(proof.geometry())||!archive.isEmpty()&&!archive.equals(proof.archive())||evidence!=null)return false;
        evidence=proof;return true;
    }
    private boolean live(MinecraftServer s,int t){return server!=null&&!retired&&s==server&&server.method_18854()&&server.method_3780()==t&&evidence!=null;}
    @Override public void joined(CombatLifecycleEvidence source,MinecraftServer s,class_3244 handler,Object witness,int tick){
        if(!live(s,tick)||source!=evidence||!source.verifyJoin(s,handler,witness,tick))return;
        admission.joined(handler,witness,tick);
    }
    @Override public void disconnected(CombatLifecycleEvidence source,MinecraftServer s,class_3244 handler,Object witness,int tick){
        if(!live(s,tick)||source!=evidence||!source.verifyDisconnect(s,handler,witness,tick))return;
        var p=handler.method_32311();if(p!=null){var old=combatGates.get(p.method_5667());if(old!=null&&old.actor==p&&old.connection==handler)retireCombatGate(p.method_5667());}
        admission.disconnected(handler,witness,tick);
    }
    @Override public boolean joined(MinecraftServer s,class_3244 handler,Object witness,int t){
        return live(s,t)&&evidence.verifyJoin(s,handler,witness,t);
    }
    @Override public boolean disconnected(MinecraftServer s,class_3244 handler,Object witness,int t){
        return live(s,t)&&evidence.verifyDisconnect(s,handler,witness,t);
    }
    @Override public boolean stillAdmitted(MinecraftServer s,class_3218 w,class_3222 p,class_3244 handler,int t){
        return live(s,t)&&evidence.current(s,w,p,handler,t);
    }
    @Override public boolean respawned(MinecraftServer s,class_3222 oldPlayer,class_3222 newPlayer,Object witness,int t){
        return live(s,t)&&transitions!=null&&newPlayer!=null&&newPlayer.method_37908() instanceof class_3218 w
            &&transitions.respawned(s,oldPlayer,newPlayer,witness,t)&&evidence.current(s,w,newPlayer,newPlayer.field_13987,t);
    }
    @Override public boolean changedWorld(MinecraftServer s,class_3222 p,class_3218 oldWorld,class_3218 newWorld,Object witness,int t){
        return live(s,t)&&transitions!=null&&p!=null&&transitions.changedWorld(s,p,oldWorld,newWorld,witness,t)
            &&evidence.current(s,newWorld,p,p.field_13987,t);
    }
    PrivateAuthenticatedSessionLedger.Session verifiedRespawn(class_3222 oldPlayer,class_3222 newPlayer,class_3218 oldWorld,Object proof,int tick){
        var exact=live(server,tick)?admission.respawned(oldPlayer,newPlayer,oldWorld,proof,tick):null;
        if(exact!=null&&oldPlayer!=null){var old=combatGates.get(oldPlayer.method_5667());if(old!=null&&old.actor==oldPlayer&&old.world==oldWorld)retireCombatGate(oldPlayer.method_5667());}return exact;
    }
    PrivateAuthenticatedSessionLedger.Session verifiedWorldChange(class_3222 player,class_3218 oldWorld,class_3218 newWorld,Object proof,int tick){
        var exact=live(server,tick)?admission.changedWorld(player,oldWorld,newWorld,proof,tick):null;
        if(exact!=null&&player!=null){var old=combatGates.get(player.method_5667());if(old!=null&&old.actor==player&&old.world==oldWorld)retireCombatGate(player.method_5667());}return exact;
    }
    private static final String ARCHIVE31="94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260";
    private static final String ARCHIVE32="e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913";
    /** Read-only exact stage bound to same native evidence; 31 and 32 cannot substitute despite identical geometry. */
    private boolean plainBound(MinecraftServer s,CombatLifecycleEvidence proof,String exactArchive){
        return server!=null&&!retired&&s==server&&server.method_18854()&&proof!=null&&proof==evidence&&exactArchive.equals(archive)
            &&exactArchive.equals(proof.archive())&&"31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9".equals(geometry)
            &&proof.isCurrentFactory()&&proof.boundTo(server);
    }
    public boolean latePlainBound(MinecraftServer s,CombatLifecycleEvidence proof){return plainBound(s,proof,ARCHIVE31);}
    public boolean lateWorkshopPlainBound(MinecraftServer s,CombatLifecycleEvidence proof){return plainBound(s,proof,ARCHIVE32);}
    private Object plainSession(MinecraftServer s,CombatLifecycleEvidence proof,class_3218 w,class_3222 p,class_3244 h,int t,String exactArchive){
        if(!plainBound(s,proof,exactArchive)||!live(s,t)||w==null||p==null||h==null||p.field_13987!=h||h.method_32311()!=p||!proof.current(s,w,p,h,t))return null;
        return admission.current(s,w,p,t);
    }
    public Object latePlainSession(MinecraftServer s,CombatLifecycleEvidence proof,class_3218 w,class_3222 p,class_3244 h,int t){return plainSession(s,proof,w,p,h,t,ARCHIVE31);}
    public Object lateWorkshopPlainSession(MinecraftServer s,CombatLifecycleEvidence proof,class_3218 w,class_3222 p,class_3244 h,int t){return plainSession(s,proof,w,p,h,t,ARCHIVE32);}
    /** Non-secret per-real-admitted-life UUID, never minted from a packet/score or exposed outside exact 32 scope. */
    public java.util.UUID lateWorkshopPlainSessionId(MinecraftServer s,CombatLifecycleEvidence proof,class_3218 w,class_3222 p,class_3244 h,int t){
        var current=lateWorkshopPlainSession(s,proof,w,p,h,t);
        return current instanceof PrivateAuthenticatedSessionLedger.Session exact?exact.receiptSession():null;
    }
    NativeRootBondEligibility.PrivateAdmission admission(){return admission;}
    /** Native input gate uses the very same callback-backed admission; native party/root proof is reread inside the gate. */
    PrivateNativeCombatInputGate inputGate(boolean on,class_3218 w,class_3222 p,PrivateNativeCombatInputGate.Authority authority,Path roots)throws IOException{
        if(!on)return PrivateNativeCombatInputGate.candidateOnly(false,null,null,null,null,null,null);
        if(server==null||retired||evidence==null||!server.method_18854())throw new IOException("current lifecycle evidence not bound");
        return PrivateNativeCombatInputGate.candidateOnly(true,server,w,p,admission,authority,roots);
    }
    boolean claimGate(class_3218 w,class_3222 p,Object session,Object gate,int tick){return live(server,tick)&&admission.claimGate(w,p,session,gate,tick);}
    boolean exclusiveGate(class_3218 w,class_3222 p,Object session,Object gate,int tick){return live(server,tick)&&admission.exclusiveGate(w,p,session,gate,tick);}
    /** Concrete gate composition only after the same callback-backed admission has granted its exclusive owner lease. */
    boolean retainCombatGate(class_3218 w,class_3222 p,Object exactSession,PrivateNativeCombatInputGate gate,int t){
        if(!live(server,t)||ticking||w==null||p==null||exactSession==null||gate==null||!gate.boundTo(server,w,p)||p.field_13987==null||!evidence.current(server,w,p,p.field_13987,t)||admission.current(server,w,p,t)!=exactSession||!admission.exclusiveGate(w,p,exactSession,gate.identity(),t))return false;
        var id=p.method_5667();var existing=combatGates.get(id);
        if(existing!=null)return existing.actor==p&&existing.world==w&&existing.connection==p.field_13987&&existing.session==exactSession&&existing.gate==gate;
        if(combatGates.size()>=64)return false;combatGates.put(id,new GateSeat(w,p,p.field_13987,exactSession,gate));return true;
    }
    private void retireCombatGate(UUID id){var old=combatGates.remove(id);if(old!=null)old.gate.close();}
    /** The existing reviewed host can register this actual Fabric END_SERVER_TICK callback after explicit activation.
     * This factory does not register a listener, bypass admission or synthesize a native accepted input. */
    public ServerTickEvents.EndTick combatEndTickCandidate(){return endTick;}
    private void tickCombatGates(MinecraftServer s){
        if(s==null||s!=server||!s.method_18854()||ticking)return;int t=s.method_3780();
        if(!live(s,t)||!admission.tickAuth(t)||lastCombatTick>=0&&(t<lastCombatTick||t>lastCombatTick+1)){
            for(var id:List.copyOf(combatGates.keySet()))retireCombatGate(id);lastCombatTick=t;return;}
        if(t==lastCombatTick)return;lastCombatTick=t;ticking=true;
        try{for(var entry:List.copyOf(combatGates.entrySet())){var a=entry.getValue();
            if(!a.gate.boundTo(s,a.world,a.actor)||a.actor.field_13987!=a.connection||!evidence.current(s,a.world,a.actor,a.connection,t)||admission.current(s,a.world,a.actor,t)!=a.session||!admission.exclusiveGate(a.world,a.actor,a.session,a.gate.identity(),t)){retireCombatGate(entry.getKey());continue;}
            a.gate.advance(t);
            if(!a.gate.boundTo(s,a.world,a.actor))retireCombatGate(entry.getKey());
        }}catch(RuntimeException|LinkageError ex){for(var id:List.copyOf(combatGates.keySet()))retireCombatGate(id);}
        finally{ticking=false;}
    }
    boolean tickAuth(int tick){return live(server,tick)&&admission.tickAuth(tick);}
    void close(){if(server!=null&&server.method_18854()){retired=true;for(var id:List.copyOf(combatGates.keySet()))retireCombatGate(id);admission.close();evidence=null;}}
}
