package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.class_1282;
import net.minecraft.class_1308;
import net.minecraft.class_1934;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.OshawottShellDuel.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF F016 exact stock post-armor/pre-absorption Shell Guard adapter and tier-only Riposte classifier.
 * No listener, initializer, accepted-input issuer, live Mixin, extra damage, strength, resistance or threat change. */
final class NativeOshawottShellDuel {
    record Scope(Object session,Object life,Object profile,Object bond,UUID oshawott,Object room,
                 boolean currentWaterBond,boolean exclusiveDamageWriter) {
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&oshawott!=null
            &&!oshawott.equals(new UUID(0,0))&&room!=null&&currentWaterBond&&exclusiveDamageWriter;}
        boolean same(Scope b){return b!=null&&valid()&&b.valid()&&session==b.session&&life==b.life&&profile==b.profile
            &&bond==b.bond&&oshawott.equals(b.oshawott)&&room==b.room;}
    }
    record Attack(UUID id,Object operation,Object room,class_1308 enrolledHostile,class_1282 source,
                  boolean controlledDirectPve,boolean scripted,boolean periodic,int tick) {
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&operation!=null&&room!=null&&enrolledHostile!=null
            &&controlledDirectPve&&!scripted&&!periodic&&tick>=0;}
        boolean same(Attack b){return b!=null&&valid()&&b.valid()&&id.equals(b.id)&&operation==b.operation&&room==b.room
            &&enrolledHostile==b.enrolledHostile&&source==b.source&&tick==b.tick;}
    }
    interface Authority {
        /** Independently verified current authenticated Water Warrior, exact active standard owned Oshawott, life/profile/room. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 owner,int tick);
        boolean acceptedGuard(Scope scope,Object immutableCast,int tick);
        /** Original native synchronous direct mob attack and server-owned exact enrolled target; must remain readable through normal return. */
        Attack incoming(Scope scope,class_1282 exactSource,int tick);
        /** Exact admitted Water-tagged direct ability operation BEFORE its independent attack settlement; no damage coefficient supplied here. */
        Attack outgoingRiposte(Scope scope,Object immutableCast,int tick);
    }
    private record Edge(Scope scope,Attack attack,float stock,float beforeHp,float beforeAbs,int units,int tick){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 player;
    private final NativeRootBondEligibility eligibility;
    private final Authority authority;
    private final OshawottShellDuel policy;
    private final Object traceIdentity=new Object();
    private Edge edge;
    private Scope scope;
    private Attack attack;
    private Object cue;
    private float replacement;
    private Tier classified;
    private long serial;
    private boolean busy,retired;
    private NativeOshawottShellDuel(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,
                                  Authority a,RootBondPolicy roots,Path catalog)throws IOException {
        server=s;world=w;player=p;eligibility=e;authority=a;
        policy=OshawottShellDuel.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new Host(),catalog);
    }
    static NativeOshawottShellDuel candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,
            NativeRootBondEligibility.PrivateAdmission admitted,Authority a,Path roots,Path catalog)throws IOException {
        if(!enabled)return new NativeOshawottShellDuel(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||p.method_37908()!=w)throw new IllegalArgumentException("exact private Shell Guard scope");
        return new NativeOshawottShellDuel(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&player.method_37908()==world
        &&player.method_5805()&&!player.method_31481()&&player.field_13974.method_14257()==class_1934.field_9216
        &&player.field_13987!=null&&player.field_13987.method_32311()==player&&server.method_3760().method_14602(player.method_5667())==player;}
    private static Result off(){return new Result(State.OFF,-1,-1,null);}
    private boolean validMob(class_1308 mob){return mob!=null&&mob.method_37908()==world&&mob.method_5805()&&!mob.method_31481()
        &&world.method_14190(mob.method_5667())==mob;}
    private boolean checkedIncoming(Scope s,Attack a,class_1282 source,int t){
        if(a==null||!a.valid()||a.tick!=t||a.room!=s.room||source==null||a.source!=source||!validMob(a.enrolledHostile)
            ||source.method_5526()!=a.enrolledHostile||source.method_5529()!=a.enrolledHostile
            ||!source.method_49708(class_8111.field_42360)||source.method_48789(class_8103.field_42241)
            ||source.method_48789(class_8103.field_43116)||source.method_48789(class_8103.field_42242)
            ||source.method_48789(class_8103.field_42243)||source.method_48789(class_8103.field_42244)||source.method_48789(class_8103.field_42245))return false;
        return true;
    }
    Result arm(Object admitted,int tick){
        if(admitted==null||!live(tick)||busy||edge!=null||serial==Long.MAX_VALUE)return off();
        busy=true;cue=admitted;
        try{return policy.dispatch(++serial,tick,Phase.ARM);}
        catch(RuntimeException|LinkageError uncertain){revoke();return off();}
        finally{busy=false;cue=null;}
    }
    /** Invoke ONLY at the exact independently witnessed synchronous native post-armor/pre-absorption amount seam. */
    float beforeNativeAbsorption(class_1282 source,float stock,int tick){
        if(retired||server==null||!server.method_18854())return stock;
        if(busy){if(edge!=null)revoke();return stock;}
        if(edge!=null){revoke();return stock;} // missing/nested normal return: never expose a provisional Riposte token
        if(!live(tick)||NativeAronIronBrace.units(stock)<=0||serial==Long.MAX_VALUE)return stock;
        busy=true;
        try{
            scope=authority.current(server,world,player,tick);
            if(scope==null||!scope.valid())return stock;
            attack=authority.incoming(scope,source,tick);
            float hp=player.method_6032(),abs=player.method_6067();
            if(!checkedIncoming(scope,attack,source,tick)||!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!live(tick))return stock;
            edge=new Edge(scope,attack,stock,hp,abs,NativeAronIronBrace.units(stock),tick);
            replacement=stock;
            var result=policy.dispatch(++serial,tick,Phase.PARRY);
            if(result.state()==State.PARRIED&&replacement<stock&&!retired&&edge!=null)return replacement;
            if(result.state()==State.UNKNOWN||result.state()==State.PARRIED)revoke();
            edge=null;return stock;
        }catch(RuntimeException|LinkageError uncertain){revoke();return stock;}
        finally{busy=false;scope=null;attack=null;}
    }
    /** Pair ONLY the original synchronous normal return. The native source, enrolled mob, scope and health readback must remain consistent. */
    boolean afterNativeDamage(class_1282 source,int tick){
        if(edge==null||server==null||!server.method_18854())return false;
        if(busy){revoke();return false;}
        var e=edge;busy=true;
        try{
            if(!live(tick)||source!=e.attack.source||tick!=e.tick){revoke();return false;}
            var now=authority.current(server,world,player,tick);
            if(!e.scope.same(now)||!e.attack.same(authority.incoming(now,source,tick))||!checkedIncoming(now,e.attack,source,tick)
                ||!NativeDamageReadback.bounded(e.beforeHp,e.beforeAbs,player.method_6032(),player.method_6067(),replacement)){revoke();return false;}
            return true;
        }catch(RuntimeException|LinkageError uncertain){revoke();return false;}
        finally{edge=null;busy=false;}
    }
    static boolean saneHealth(float before,float after,float stock){return Float.isFinite(before)&&Float.isFinite(after)&&before>0&&after>=0
        &&after<=before&&(double)before-after<=(double)stock+Math.ulp(before)&&NativeAronIronBrace.units(stock)>0;}
    /** Tier classification only; no source emits, writes or multiplies outgoing damage. */
    Result classifyRiposte(Object admitted,int tick){
        if(admitted==null||!live(tick)||busy||edge!=null||serial==Long.MAX_VALUE)return off();
        busy=true;cue=admitted;classified=null;
        try{
            scope=authority.current(server,world,player,tick);if(scope==null||!scope.valid())return off();
            attack=authority.outgoingRiposte(scope,admitted,tick);
            if(!validOutgoing(scope,attack,admitted,tick))return off();
            var result=policy.dispatch(++serial,tick,Phase.RIPOSTE);
            if(result.state()==State.RIPOSTE&&result.tier()!=classified){revoke();return off();}
            return result;
        }catch(RuntimeException|LinkageError uncertain){revoke();return off();}
        finally{cue=null;attack=null;scope=null;busy=false;}
    }
    private boolean validOutgoing(Scope s,Attack a,Object admitted,int t){return a!=null&&a.valid()&&a.tick==t&&a.room==s.room
        &&a.operation==admitted&&a.source==null&&validMob(a.enrolledHostile);}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&player==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;edge=null;scope=null;attack=null;cue=null;policy.revoke();}}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    static double[] direction(float yaw){if(!Float.isFinite(yaw))return null;double a=Math.toRadians(yaw);return new double[]{-Math.sin(a),Math.cos(a)};}
    private Contact actualSight(Duel d,int t){
        if(d==null||d.event()==null||!live(t)||!(d.event().rival() instanceof class_1308 mob)||!validMob(mob))return null;
        var b=mob.method_5829();var eye=player.method_33571();var p=v(eye);
        var body=new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));
        var target=NativeSwinubMarkSight.aim(body);
        if(target==null||!p.equals(d.eye())||!body.equals(d.rivalBox())||p.distance2(target)>144)return null;
        var border=world.method_8621();
        if(!border.method_35317(p.x(),p.z())||!border.method_35317(target.x(),target.z()))return null;
        for(int x=(int)Math.floor(Math.min(p.x(),target.x()))>>4;x<=((int)Math.floor(Math.max(p.x(),target.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(p.z(),target.z()))>>4;z<=((int)Math.floor(Math.max(p.z(),target.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        var hit=world.method_17742(new class_3959(eye,new class_243(target.x(),target.y(),target.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,player));
        if(hit.method_17783()!=class_239.class_240.field_1333||!live(t)||!validMob(mob)||!eye.equals(player.method_33571())||!b.equals(mob.method_5829()))return null;
        return new Contact(traceIdentity,d.event().action(),mob,d.room(),t,target,true,true,true);
    }
    private final class Host implements OshawottShellDuel.Host {
        @Override public Duel current(UUID owner,int t,Phase phase){
            if(!busy||!live(t)||!player.method_5667().equals(owner))return null;
            var s=authority.current(server,world,player,t);
            if(s==null||!s.valid()||!s.same(authority.current(server,world,player,t)))return null;
            if(phase==Phase.ARM){if(!authority.acceptedGuard(s,cue,t))return null;}
            else if(!s.same(scope)||attack==null)return null;
            var root=eligibility.observe(world,player,t,s.oshawott);
            if(root.role()!=PlayerClass.WARRIOR||root.decision().reason()!=Reason.BASE_ELIGIBLE||!"F016".equals(root.decision().family())
                ||root.ownership()==null||root.ownership().session()!=s.session||!s.same(authority.current(server,world,player,t))||!live(t))return null;
            Event event=null;V rival=null;Body box=null;
            if(phase!=Phase.ARM){
                var a=phase==Phase.PARRY?authority.incoming(s,attack.source,t):authority.outgoingRiposte(s,cue,t);
                if(!attack.same(a)||(phase==Phase.PARRY&&(edge==null||!checkedIncoming(s,a,attack.source,t)))
                    ||(phase==Phase.RIPOSTE&&!validOutgoing(s,a,cue,t)))return null;
                var mob=a.enrolledHostile;var bounds=mob.method_5829();rival=v(mob.method_19538());
                box=new Body(new V(bounds.field_1323,bounds.field_1322,bounds.field_1321),new V(bounds.field_1320,bounds.field_1325,bounds.field_1324));
                event=new Event(a.id,a.operation,phase==Phase.PARRY?mob:player,phase==Phase.PARRY?player:mob,mob.method_5667(),mob,
                    a.room,t,true,true,false,false,phase==Phase.PARRY?edge.units:0);
            }
            var orient=direction(player.method_36454());if(orient==null)return null;
            return new Duel(root.ownership(),root.role(),true,s.oshawott,s.bond,s.life,s.room,s.profile,v(player.method_19538()),
                v(player.method_33571()),orient[0],orient[1],rival,box,event);
        }
        @Override public Contact trace(Duel d,int t,Phase phase){return actualSight(d,t);}
        @Override public Commit parryOnce(Duel d,Parry mark){
            var e=edge;if(!busy||e==null||!live(e.tick)||mark==null||mark.event()!=d.event()||mark.reduction()!=(int)((long)e.units*GUARD_PERCENT/100)
                ||mark.remainder()!=e.units-mark.reduction()||replacement!=e.stock||(player.method_6032()!=e.beforeHp||player.method_6067()!=e.beforeAbs))return Commit.REFUSED;
            var now=current(player.method_5667(),e.tick,Phase.PARRY);
            if(now==null||!now.root().same(d.root())||!now.event().equals(d.event())||!now.feet().equals(d.feet())||!now.eye().equals(d.eye())
                ||now.forwardX()!=d.forwardX()||now.forwardZ()!=d.forwardZ()||!now.rivalBox().equals(d.rivalBox())||!now.rivalFeet().equals(d.rivalFeet())
                ||!mark.sight().equals(actualSight(now,e.tick))||edge!=e||(player.method_6032()!=e.beforeHp||player.method_6067()!=e.beforeAbs))return Commit.REFUSED;
            float reduced=NativeAronIronBrace.conservative(e.stock,mark.reduction());
            if(reduced==e.stock)return Commit.REFUSED;replacement=reduced;return Commit.APPLIED;
        }
        @Override public Commit classifyRiposteOnce(Duel d,Riposte mark){
            if(!busy||mark==null||classified!=null||edge!=null||mark.event()!=d.event()||!live(mark.event().tick()))return Commit.REFUSED;
            var now=current(player.method_5667(),mark.event().tick(),Phase.RIPOSTE);
            if(now==null||!now.root().same(d.root())||!now.event().equals(d.event())||!now.feet().equals(d.feet())||!now.eye().equals(d.eye())
                ||now.forwardX()!=d.forwardX()||now.forwardZ()!=d.forwardZ()||!now.rivalBox().equals(d.rivalBox())||!now.rivalFeet().equals(d.rivalFeet())
                ||!mark.sight().equals(actualSight(now,mark.event().tick())))return Commit.REFUSED;
            classified=mark.tier();return Commit.APPLIED;
        }
    }
}
