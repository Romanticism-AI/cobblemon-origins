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

/** OFF F022 exact native lateral retreat. Server move and client-protocol acknowledgement distinguished. */
final class NativeSneaselShadowOut {
    private static final String CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Affinity { DARK,ICE,OTHER }
    record Scope(Object session,Object life,Object profile,Object bond,UUID sneasel,Object room,Box leash,Affinity affinity,
                 boolean movementFree,boolean exclusiveWriter){
        boolean identity(){return session!=null&&life!=null&&profile!=null&&bond!=null&&sneasel!=null&&!sneasel.equals(new UUID(0,0))
            &&room!=null&&leash!=null&&leash.valid()&&(affinity==Affinity.DARK||affinity==Affinity.ICE);}
        boolean allowed(){return identity()&&movementFree&&exclusiveWriter;}
        boolean same(Scope s){return s!=null&&identity()&&s.identity()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&sneasel.equals(s.sneasel)&&room==s.room&&leash.equals(s.leash)&&affinity==s.affinity;}
    }
    interface Authority{
        /** Independently authenticated actual Dark/Ice Rogue root, exact room/leash, no root/fall/control/knockback, exclusive movement writer. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 actor,int tick);
        boolean accepted(Scope s,Object exactCue,Input direction,int tick,boolean completion);
    }
    private record Witness(Scope scope,Frame frame,NativeTeleportReceipt.State transport){}
    private record Cast(Object cue,long serial,Input direction,int due,Scope scope,NativeTeleportReceipt.State before){}
    private record Flight(Scope scope,NativeTeleportReceipt.State sent,int tick){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final NativeTeleportReceipt transport;
    private final SneaselShadowOut policy;private final Object receiptEvaluator=new Object();
    private Cast pending;private Flight flight;private SneaselKeenEye.Escape settled;private Scope settledScope;private long serial;private boolean busy,retired;
    private NativeSneaselShadowOut(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,NativeTeleportReceipt receipt){
        server=s;world=w;actor=p;eligibility=e;authority=a;transport=receipt;policy=new SneaselShadowOut(s!=null);
    }
    static NativeSneaselShadowOut candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,
            NativeRootBondEligibility.PrivateAdmission admitted,Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeSneaselShadowOut(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IllegalArgumentException("exact private F022 scope");
        if(!CATALOG.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F022 Stage II");
        return new NativeSneaselShadowOut(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,NativeTeleportReceipt.exact());
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world
        &&actor.method_5805()&&!actor.method_31481()&&actor.field_13974.method_14257()==class_1934.field_9216
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private NativeRootBondEligibility.Observation rooted(Scope s,int t){
        if(!live(t)||s==null||!s.identity())return null;
        var o=eligibility.observe(world,actor,t,s.sneasel);
        return o.role()==PlayerClass.ROGUE&&"F022".equals(o.decision().family())&&o.decision().reason()==Reason.BASE_ELIGIBLE
            &&o.ownership()!=null&&o.ownership().session()==s.session?o:null;
    }
    private Witness witness(Object cue,Input direction,int t,boolean completion,Scope expected,NativeTeleportReceipt.State original){
        if(!live(t)||cue==null||(direction!=Input.LEFT&&direction!=Input.RIGHT)||!actor.method_24828()||actor.method_5765()||actor.method_5799())return null;
        var s=authority.current(server,world,actor,t);
        if(s==null||!s.allowed()||expected!=null&&!expected.same(s)||!authority.accepted(s,cue,direction,t,completion))return null;
        var own=rooted(s,t);var r=transport.read(actor.field_13987);
        if(own==null||!NativeTeleportReceipt.idle(r)||original!=null&&!NativeTeleportReceipt.sameIdle(original,r))return null;
        var again=authority.current(server,world,actor,t);
        if(!s.same(again)||!again.allowed()||!authority.accepted(again,cue,direction,t,completion)||!live(t))return null;
        var v=actor.method_19538();var b=actor.method_5829();
        var f=new Frame(own.ownership(),s.room,s.leash,new V(v.field_1352,v.field_1351,v.field_1350),actor.method_36454(),
            new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324));
        return f.valid(t)?new Witness(s,f,r):null;
    }
    SneaselShadowOut.State begin(Object cue,int t,Input direction){
        if(!live(t)||busy||serial==Long.MAX_VALUE)return SneaselShadowOut.State.OFF;
        if(pending!=null&&t<=pending.due)return SneaselShadowOut.State.BUSY;
        if(pending!=null)pending=null;
        busy=true;
        try{
            var w=witness(cue,direction,t,false,null,null);if(w==null)return SneaselShadowOut.State.INVALID;
            long id=++serial;var r=policy.begin(id,t,w.frame,direction);
            if(r==SneaselShadowOut.State.WINDUP)pending=new Cast(cue,id,direction,t+SneaselShadowOut.WINDUP,w.scope,w.transport);
            return r;
        }catch(RuntimeException|LinkageError uncertain){revoke();return SneaselShadowOut.State.OFF;}
        finally{busy=false;}
    }
    SneaselShadowOut.State finish(Object cue,int t){
        if(!live(t)||busy)return SneaselShadowOut.State.OFF;
        var c=pending;if(c==null||c.cue!=cue)return SneaselShadowOut.State.REPLAY;
        if(t<c.due)return SneaselShadowOut.State.WAIT;pending=null;busy=true;
        try{
            var result=policy.finish(c.serial,t,new SneaselShadowOut.Attempt(){
                public Frame current(){var w=witness(cue,c.direction,t,true,c.scope,c.before);return w==null?null:w.frame;}
                public Ground ground(){return NativePiplupTideSlide.nativeGround(world,actor);}
                public boolean commit(Frame expected,TideSlidePolicy.Path path){
                    var a=current();if(a==null||!expected.sameCast(a)||!path.equals(sweepDistance(a,c.direction,ground(),SneaselShadowOut.DISTANCE)))return false;
                    var last=witness(cue,c.direction,t,true,c.scope,c.before);
                    if(last==null||!a.sameCast(last.frame)||!live(t))return false;
                    var destination=path.arrival();
                    actor.method_5859(destination.x(),destination.y(),destination.z());
                    var observed=actor.method_19538();var sent=transport.read(actor.field_13987);
                    if(!live(t)||!NativePiplupTideSlideWriter.arrived(destination,new V(observed.field_1352,observed.field_1351,observed.field_1350))
                        ||!NativeTeleportReceipt.issued(last.transport,sent,destination))throw new IllegalStateException("ambiguous native Shadow Out issuance");
                    flight=new Flight(c.scope,sent,t);settled=null;settledScope=null;return true;
                }
            });
            if(result==SneaselShadowOut.State.OFF)revoke();return result;
        }catch(RuntimeException|LinkageError uncertain){revoke();return SneaselShadowOut.State.OFF;}
        finally{busy=false;}
    }
    /** Actual server-processed teleport confirmation, matching issued ID/handler, before the passive can use this escape. */
    SneaselKeenEye.Escape settledEscape(int t){
        if(!live(t)||busy)return null;
        busy=true;
        try{
            var s=authority.current(server,world,actor,t);
            if(rooted(s,t)==null||!s.same(authority.current(server,world,actor,t)))return null;
            if(flight!=null){
                var f=flight;
                if(!f.scope.same(s)||t<f.tick||t>=f.tick+SneaselShadowOut.AFTER_EXIT){flight=null;return null;}
                var now=transport.read(actor.field_13987);
                if(NativeTeleportReceipt.stillPending(f.sent,now))return null;
                flight=null;
                if(!NativeTeleportReceipt.acknowledged(f.sent,now))return null;
                settledScope=s;
                settled=new SneaselKeenEye.Escape(UUID.randomUUID(),receiptEvaluator,s.session,s.life,actor,s.bond,s.room,f.tick,true,true);
            }
            if(settled==null||settledScope==null||!settledScope.same(s)||t<settled.tick()||t>=settled.tick()+SneaselShadowOut.AFTER_EXIT){
                settled=null;settledScope=null;return null;
            }
            return settled;
        }catch(RuntimeException|LinkageError uncertain){revoke();return null;}
        finally{busy=false;}
    }
    boolean recovering(int tick){return live(tick)&&policy.recovering(tick);}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;flight=null;settled=null;settledScope=null;policy.revoke();}}
}
