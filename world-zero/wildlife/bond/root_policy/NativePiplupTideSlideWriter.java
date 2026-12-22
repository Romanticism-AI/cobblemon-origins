package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.class_1934;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;

/** OFF exact F017 native writer. No registration, grant, cooldown reset, velocity or damage effects. */
final class NativePiplupTideSlideWriter {
    private static final String CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Affinity { WATER, OTHER }
    record Scope(Object session,Object life,Object profile,Object activeBond,UUID piplup,Affinity affinity,
                 Object room,Box signedLeash,boolean movementFree,boolean exclusiveWriter) {
        boolean valid(){return session!=null&&life!=null&&profile!=null&&activeBond!=null&&piplup!=null
            &&!piplup.equals(new UUID(0,0))&&affinity==Affinity.WATER&&room!=null&&signedLeash!=null
            &&signedLeash.valid()&&movementFree&&exclusiveWriter;}
        boolean same(Scope b){return b!=null&&valid()&&b.valid()&&session==b.session&&life==b.life&&profile==b.profile
            &&activeBond==b.activeBond&&piplup.equals(b.piplup)&&affinity==b.affinity&&room==b.room&&signedLeash.equals(b.signedLeash);}
    }
    interface Authority {
        /** Independent server-owned authenticated Bond, earned profile, signed room, root/mount/knockback/control state
         * and exclusive positional-writer lease. Neither an incoming packet nor a client claim is authority. */
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int tick);
        /** Exact same supervised server-originated cast cue/direction at admission and the scheduled completion. */
        boolean accepted(Scope scope,Object immutableOperation,Input direction,int tick,boolean completion);
    }
    private record Witness(Scope scope,Frame frame,NativeTeleportReceipt.State transport) {}
    private record Cast(long sequence,Object input,Input direction,int due,Scope scope,NativeTeleportReceipt.State transport) {}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 player;
    private final NativeRootBondEligibility eligibility;
    private final Authority authority;
    private final TideSlidePolicy state;private final NativeTeleportReceipt transport;private final PiplupCooldownLedger ledger;
    private Cast pending;private Landing landing;
    private long serial;
    private boolean busy,retired;
    private NativePiplupTideSlideWriter(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,NativeTeleportReceipt transport,PiplupCooldownLedger ledger){
        server=s;world=w;player=p;eligibility=e;authority=a;this.transport=transport;this.ledger=ledger;state=new TideSlidePolicy(s!=null);
    }
    static NativePiplupTideSlideWriter candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,
            NativeRootBondEligibility.PrivateAdmission admission,Authority a,Path roots,Path catalog)throws IOException {
        if(!on)return new NativePiplupTideSlideWriter(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admission==null||a==null||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||p.method_37908()!=w)throw new IllegalArgumentException("exact private Tide Slide scope");
        if(!CATALOG.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F017 Stage II");
        return new NativePiplupTideSlideWriter(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),a,NativeTeleportReceipt.exact(),null);
    }
    static NativePiplupTideSlideWriter correctedCandidate(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admission,Authority a,Path roots,Path catalog,PiplupCooldownLedger ledger,UUID worldId)throws IOException{
        if(s==null||w==null||p==null||admission==null||a==null||roots==null||catalog==null||ledger==null||!ledger.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!CATALOG.equals(RootBondPolicy.digest(catalog)))throw new IOException("exact F017 durable slide scope");
        return new NativePiplupTideSlideWriter(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),a,NativeTeleportReceipt.exact(),ledger);
    }
    static final class Landing{
        private final NativePiplupTideSlideWriter owner;private final Scope scope;private final Object connection;private final V position;private final NativeTeleportReceipt.State issued;private final int tick;
        private Landing(NativePiplupTideSlideWriter owner,Scope scope,Object connection,V position,NativeTeleportReceipt.State issued,int tick){this.owner=owner;this.scope=scope;this.connection=connection;this.position=position;this.issued=issued;this.tick=tick;}
        int tick(){return tick;}
    }
    boolean boundLedger(PiplupCooldownLedger exact){return exact!=null&&ledger==exact;}
    Landing acknowledgedLanding(Scope exact,int tick){
        if(!live(tick)||busy||landing==null)return null;var l=landing;var current=authority.current(server,world,player,tick);
        if(tick>=l.tick+40||l.connection!=player.field_13987||!l.scope.same(exact)||!l.scope.same(current)){landing=null;return null;}
        var transportNow=transport.read(player.field_13987);
        return NativeTeleportReceipt.acknowledged(l.issued,transportNow)?l:null;
    }
    boolean consumeLanding(Scope scope,Landing exact,int tick){
        if(exact==null||exact.owner!=this||exact!=landing||acknowledgedLanding(scope,tick)!=exact)return false;landing=null;return true;
    }
    private boolean live(int tick){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==tick
        &&player.method_37908()==world&&player.method_24828()&&!player.method_5765()&&!player.method_5799()
        &&player.method_5805()&&!player.method_31481()&&player.field_13974.method_14257()==class_1934.field_9216
        &&player.field_13987!=null&&player.field_13987.method_32311()==player
        &&server.method_3760().method_14602(player.method_5667())==player;}
    private Witness witness(int tick,Object input,Input direction,boolean completion,Scope expected,NativeTeleportReceipt.State expectedTransport){
        if(!live(tick)||input==null||direction==null||direction==Input.SHORE_BRAKE)return null;
        var first=authority.current(server,world,player,tick);
        if(first==null||!first.valid()||expected!=null&&!expected.same(first)||!authority.accepted(first,input,direction,tick,completion))return null;
        var owned=eligibility.observe(world,player,tick,first.piplup);
        if(!NativePiplupTideSlide.f017(owned.decision(),owned.role(),owned.ownership())||owned.ownership().session()!=first.session)return null;
        var second=authority.current(server,world,player,tick);
        if(!first.same(second)||!authority.accepted(second,input,direction,tick,completion)||!live(tick))return null;
        var transportState=transport.read(player.field_13987);
        if(!NativeTeleportReceipt.idle(transportState)||expectedTransport!=null&&!NativeTeleportReceipt.sameIdle(expectedTransport,transportState))return null;
        var v=player.method_19538();var b=player.method_5829();
        var frame=new Frame(owned.ownership(),second.room,second.signedLeash,new V(v.method_10216(),v.method_10214(),v.method_10215()),
            player.method_36454(),new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324));
        return frame.valid(tick)?new Witness(second,frame,transportState):null;
    }
    Result begin(Object accepted,int tick,Input direction){
        if(!live(tick)||busy||serial==Long.MAX_VALUE)return Result.OFF;
        if(pending!=null&&tick<=pending.due)return Result.BUSY;
        if(pending!=null)pending=null; // stale callback may never land
        busy=true;
        try{
            var w=witness(tick,accepted,direction,false,null,null);
            if(w==null)return Result.INVALID;
            if(ledger!=null&&!ledger.ready(player.method_5667(),PiplupCooldownLedger.Lane.SLIDE,world.method_8510()))return Result.COOLDOWN_ACTIVE;
            long id=++serial;
            var result=state.begin(id,tick,direction,w.frame);
            if(result==Result.CASTING)pending=new Cast(id,accepted,direction,tick+CAST,w.scope,w.transport);
            return result;
        }catch(IOException|RuntimeException|LinkageError ambiguous){revoke();return Result.OFF;}
        finally{busy=false;}
    }
    Result finish(Object accepted,int tick){
        if(!live(tick)||busy)return Result.OFF;
        var cast=pending;
        if(cast==null||cast.input!=accepted)return Result.REPLAY;
        if(tick<cast.due)return Result.WAIT;
        pending=null; // completion ownership consumed before any observer or write
        busy=true;
        try{
            var result=state.finish(cast.sequence,tick,new Attempt(){
                public Frame current(){var w=witness(tick,accepted,cast.direction,true,cast.scope,cast.transport);return w==null?null:w.frame;}
                public Ground ground(){return NativePiplupTideSlide.nativeGround(world,player);}
                public boolean commit(Frame expected,TideSlidePolicy.Path path){
                    var again=current();
                    if(again==null||!expected.sameCast(again)||!path.equals(sweep(again,cast.direction,ground())))return false;
                    // Reconfirm complete native witness after collision reads, then exactly one stock position write.
                    var last=current();
                    if(last==null||!again.sameCast(last)||!live(tick))return false;
                    var prior=transport.read(player.field_13987);if(!NativeTeleportReceipt.sameIdle(cast.transport,prior))return false;
                    var dest=path.arrival();
                    if(ledger!=null){try{long now=world.method_8510();var cd=ledger.reserve(player.method_5667(),cast.scope.piplup,PiplupCooldownLedger.Lane.SLIDE,now);if(cd==null||!ledger.retains(cd,now))return false;}catch(IOException unavailable){throw new IllegalStateException(unavailable);}}
                    player.method_5859(dest.x(),dest.y(),dest.z());
                    var observed=player.method_19538();var sent=transport.read(player.field_13987);
                    if(player.method_37908()!=world||!arrived(dest,new V(observed.method_10216(),observed.method_10214(),observed.method_10215()))
                        ||!NativeTeleportReceipt.issued(prior,sent,dest))
                        throw new IllegalStateException("ambiguous Tide Slide native readback");
                    landing=new Landing(NativePiplupTideSlideWriter.this,cast.scope,player.field_13987,dest,sent,tick);return true;
                }
            });
            if(result==Result.OFF)revoke();
            return result;
        }catch(RuntimeException|LinkageError ambiguous){revoke();return Result.OFF;}
        finally{busy=false;}
    }
    static boolean arrived(V expected,V observed){return expected!=null&&observed!=null&&expected.valid()&&observed.valid()
        &&Math.abs(expected.x()-observed.x())<=1e-8&&Math.abs(expected.y()-observed.y())<=1e-8&&Math.abs(expected.z()-observed.z())<=1e-8;}
    boolean recovering(int tick){return live(tick)&&state.recovering(tick);}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&player==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;landing=null;state.revoke();}}
}
