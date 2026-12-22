package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.class_1934;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_2398;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.LitwickWicklight.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF exact F014 virtual focus; stock collider and private recipient particle. No block, status or damage writer. */
final class NativeLitwickWicklight {
    record Room(Object generation,Object collider,V min,V max){
        boolean contains(V p){
            return generation!=null&&collider!=null&&min!=null&&max!=null&&p!=null&&min.valid()&&max.valid()&&p.valid()
                &&min.x()<max.x()&&min.y()<max.y()&&min.z()<max.z()
                &&p.x()>=min.x()&&p.x()<=max.x()&&p.y()>=min.y()&&p.y()<=max.y()&&p.z()>=min.z()&&p.z()<=max.z();
        }
    }
    record Scope(Object nativeSession,Object playerLife,Object earnedProfile,Object activeBond,UUID litwick,
                 Affinity affinity,Room room,boolean privateAdmitted,boolean permittedCurrentCast){}
    interface Authority{
        /** Independently verified authenticated officer/sandbox scope and current native Bond; no inferred login. */
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int tick);
        /** Exact same supervised, already accepted server-originated cast cue and its phase. */
        boolean accepted(Scope s,Object immutableOperation,Step phase,int tick);
    }
    private static final double STANDOFF=.16, HALF=.08;
    // Solely the private cosmetic packet cadence, not a reviewed gameplay coefficient.
    private static final int FRAME_TICKS=10;
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 caster;
    private final NativeRootBondEligibility ownership;
    private final Authority authority;
    private final LitwickWicklight policy;private final LitwickSpellCooldownLedger ledger;
    private Object cue,windup;
    private int due=-1,renderTick=-1;
    private long serial,renderGeneration=-1;
    private Scope lastFrame;
    private boolean browsingNative,retired;

    private NativeLitwickWicklight(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility o,
                                   Authority a,RootBondPolicy roots,Path catalog,LitwickSpellCooldownLedger ledger)throws IOException {
        server=s;world=w;caster=p;ownership=o;authority=a;this.ledger=ledger;
        policy=LitwickWicklight.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new Native(),catalog);
    }
    static NativeLitwickWicklight candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 player,
            NativeRootBondEligibility.PrivateAdmission admission,Authority authority,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeLitwickWicklight(null,null,null,null,null,null,null,null);
        if(s==null||w==null||player==null||admission==null||authority==null||roots==null||catalog==null
            ||!s.method_18854()||w.method_8503()!=s||player.method_37908()!=w)throw new IllegalArgumentException("exact private Wicklight scope required");
        return new NativeLitwickWicklight(s,w,player,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),authority,
                                          RootBondPolicy.readExact(roots),catalog,null);
    }
    static NativeLitwickWicklight correctedCandidate(MinecraftServer s,class_3218 w,class_3222 player,NativeRootBondEligibility.PrivateAdmission admission,Authority authority,Path roots,Path catalog,LitwickSpellCooldownLedger ledger,UUID worldId)throws IOException{
        if(s==null||w==null||player==null||admission==null||authority==null||roots==null||catalog==null||ledger==null||!ledger.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||player.method_37908()!=w)throw new IOException("exact F014 durable native focus scope required");
        return new NativeLitwickWicklight(s,w,player,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),authority,RootBondPolicy.readExact(roots),catalog,ledger);
    }
    boolean boundLedger(LitwickSpellCooldownLedger exact){return exact!=null&&ledger==exact;}
    static final class FocusView{
        private final NativeLitwickWicklight issuer;private final Scope scope;private final Focus focus;private final int tick;
        private FocusView(NativeLitwickWicklight issuer,Scope scope,Focus focus,int tick){this.issuer=issuer;this.scope=scope;this.focus=focus;this.tick=tick;}
        Focus focus(){return focus;}boolean same(FocusView other){return other!=null&&issuer==other.issuer&&NativeLitwickWicklight.same(scope,other.scope)&&focus==other.focus&&tick==other.tick;}
    }
    FocusView snapshot(Scope exact,int t){
        if(!live(t)||!same(exact,authority.current(server,world,caster,t)))return null;
        var r=validateAndDisplay(t);if(r.state()!=State.CURRENT&&r.state()!=State.NO_FOCUS||!same(exact,authority.current(server,world,caster,t)))return null;
        return new FocusView(this,exact,r.focus(),t);
    }
    boolean consume(FocusView exact,int t){
        if(exact==null||exact.issuer!=this||exact.tick!=t||exact.focus==null||!live(t)||browsingNative||serial==Long.MAX_VALUE||!same(exact.scope,authority.current(server,world,caster,t)))return false;
        browsingNative=true;try{return policy.consumeExact(++serial,t,exact.focus)&&same(exact.scope,authority.current(server,world,caster,t));}
        catch(RuntimeException|LinkageError ex){revoke();return false;}finally{lastFrame=null;browsingNative=false;}
    }
    private boolean live(int t){
        return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&caster.method_37908()==world
            &&caster.field_13987!=null&&caster.field_13987.method_32311()==caster&&caster.method_5805()&&!caster.method_31481()
            &&caster.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(caster.method_5667())==caster;
    }
    private static Result off(){return new Result(State.OFF,null);}
    Result cast(Object accepted,int tick,Step phase){
        if(accepted==null||(phase!=Step.AIM&&phase!=Step.FINISH)||!live(tick)||browsingNative||serial==Long.MAX_VALUE)return off();
        if(phase==Step.FINISH&&(accepted!=windup||tick!=due))return new Result(State.INVALID,null);
        browsingNative=true;
        try{
            cue=accepted;
            if(ledger!=null){var scope=authority.current(server,world,caster,tick);var now=world.method_8510();if(!same(scope,scope)||!scope.permittedCurrentCast||!authority.accepted(scope,accepted,phase,tick)||!ledger.ready(caster.method_5667(),LitwickSpellCooldownLedger.Lane.WICKLIGHT,now))return new Result(State.COOLDOWN,null);if(phase==Step.FINISH){var cd=ledger.reserve(caster.method_5667(),scope.litwick,LitwickSpellCooldownLedger.Lane.WICKLIGHT,now);if(cd==null||!ledger.retains(cd,now)){revoke();return off();}}}
            if(phase==Step.FINISH){windup=null;due=-1;}
            var result=policy.update(++serial,tick,phase);
            if(phase==Step.AIM&&result.state()==State.WINDUP){windup=accepted;due=tick+CAST;}
            if(result.state()==State.PLACED)display(result.focus(),tick);
            return result;
        }catch(IOException|RuntimeException|LinkageError denied){revoke();return off();}
        finally{cue=null;lastFrame=null;browsingNative=false;}
    }
    /** Explicit closed-host tick reader. Existing held focus cannot be rendered after invalidation.
     * This never arms registration, repeats the cast, or changes physical world lighting. */
    Result validateAndDisplay(int tick){
        if(!live(tick)||browsingNative||serial==Long.MAX_VALUE)return off();
        browsingNative=true;
        try{
            var r=policy.update(++serial,tick,Step.VALIDATE);
            if(r.state()==State.CURRENT)display(r.focus(),tick);
            return r;
        }catch(RuntimeException|LinkageError denied){revoke();return off();}
        finally{lastFrame=null;browsingNative=false;}
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&caster==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();windup=null;cue=null;lastFrame=null;}}
    static boolean same(Scope a,Scope b){
        return a!=null&&b!=null&&a.privateAdmitted&&b.privateAdmitted&&a.nativeSession!=null&&a.nativeSession==b.nativeSession
            &&a.playerLife!=null&&a.playerLife==b.playerLife&&a.earnedProfile!=null&&a.earnedProfile==b.earnedProfile
            &&a.activeBond!=null&&a.activeBond==b.activeBond&&a.litwick!=null&&a.litwick.equals(b.litwick)
            &&(a.affinity==Affinity.FIRE||a.affinity==Affinity.GHOST)&&a.affinity==b.affinity
            &&a.room!=null&&a.room.equals(b.room)&&a.room.generation==b.room.generation&&a.room.collider==b.room.collider;
    }
    static boolean shouldDisplay(long newGen,long priorGen,int tick,int priorTick){
        return newGen>=0&&tick>=0&&tick>priorTick&&(priorGen!=newGen||tick-priorTick>=FRAME_TICKS);
    }
    private void display(Focus focus,int tick){
        var expected=lastFrame;
        if(focus==null||!shouldDisplay(focus.generation(),renderGeneration,tick,renderTick)||expected==null||!live(tick))return;
        try{
            var now=authority.current(server,world,caster,tick);
            if(!same(expected,now)||!live(tick)||!clear(v(caster.method_33571()),focus.at(),now.room,KEEP_RANGE))return;
            var owned=ownership.observe(world,caster,tick,now.litwick);
            if(!live(tick)||owned.role()!=PlayerClass.MAGE||owned.decision().reason()!=Reason.BASE_ELIGIBLE
               ||!"F014".equals(owned.decision().family())||owned.ownership()==null||owned.ownership().session()!=now.nativeSession)return;
            // This overload sends to exactly one authenticated current player; never use the broadcast overload.
            renderTick=tick;renderGeneration=focus.generation();
            world.method_14166(caster,class_2398.field_22246,false,focus.at().x(),focus.at().y(),focus.at().z(),1,0,0,0,0);
        }catch(RuntimeException|LinkageError refused){/* Presentation is not gameplay authorization. */}
    }
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static class_243 mc(V p){return new class_243(p.x(),p.y(),p.z());}
    private static V plus(V p,V d,double step){return new V(p.x()+step*d.x(),p.y()+step*d.y(),p.z()+step*d.z());}
    static V endpoint(V eye,V direction,double firstCollisionDistance,boolean collided){
        if(eye==null||direction==null||!eye.valid()||!Double.isFinite(direction.x())||!Double.isFinite(direction.y())
           ||!Double.isFinite(direction.z())||!Double.isFinite(firstCollisionDistance)||firstCollisionDistance<0||firstCollisionDistance>CAST_RANGE)return null;
        double norm=Math.hypot(Math.hypot(direction.x(),direction.z()),direction.y());
        if(Math.abs(norm-1)>1e-5)return null;
        double usable=firstCollisionDistance-(collided?STANDOFF:0);
        if(usable<=0)return null;
        var end=plus(eye,direction,usable);return end.valid()?end:null;
    }
    private boolean loaded(V a,V b){
        if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>KEEP_RANGE*KEEP_RANGE)return false;
        int ax=(int)Math.floor(Math.min(a.x(),b.x())-HALF)>>4,bx=(int)Math.floor(Math.max(a.x(),b.x())+HALF)>>4;
        int az=(int)Math.floor(Math.min(a.z(),b.z())-HALF)>>4,bz=(int)Math.floor(Math.max(a.z(),b.z())+HALF)>>4;
        for(int x=ax;x<=bx;x++)for(int z=az;z<=bz;z++)if(world.method_14178().method_21730(x,z)==null)return false;
        return true;
    }
    private boolean legal(V p,Room room){
        if(room==null||!room.contains(plus(p,new V(1,1,1),-HALF))||!room.contains(plus(p,new V(1,1,1),HALF)))return false;
        var border=world.method_8621();
        if(!border.method_35317(p.x()-HALF,p.z()-HALF)||!border.method_35317(p.x()-HALF,p.z()+HALF)
           ||!border.method_35317(p.x()+HALF,p.z()-HALF)||!border.method_35317(p.x()+HALF,p.z()+HALF))return false;
        var block=world.method_8320(class_2338.method_49637(p.x(),p.y(),p.z()));
        return block.method_26215()&&block.method_26227().method_15769()
            &&world.method_8587(caster,new class_238(p.x()-HALF,p.y()-HALF,p.z()-HALF,p.x()+HALF,p.y()+HALF,p.z()+HALF));
    }
    private net.minecraft.class_3965 trace(V a,V b){
        return world.method_17742(new class_3959(mc(a),mc(b),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,caster));
    }
    private boolean clear(V eye,V end,Room room,double radius){
        return room!=null&&eye!=null&&end!=null&&room.contains(eye)&&eye.distance2(end)<=radius*radius
               &&loaded(eye,end)&&legal(end,room)&&trace(eye,end).method_17783()==class_239.class_240.field_1333;
    }
    private V choose(V eye,Room room){
        var raw=v(caster.method_5828(1));
        double norm=Math.hypot(Math.hypot(raw.x(),raw.z()),raw.y());
        if(!Double.isFinite(norm)||Math.abs(norm-1)>1e-5)return null;
        var look=new V(raw.x()/norm,raw.y()/norm,raw.z()/norm);
        var far=plus(eye,look,CAST_RANGE);
        if(!loaded(eye,far)||!room.contains(eye))return null;
        var first=trace(eye,far);
        boolean collided=first.method_17783()!=class_239.class_240.field_1333;
        double distance=collided?Math.min(CAST_RANGE,Math.sqrt(eye.distance2(v(first.method_17784())))):CAST_RANGE;
        var point=endpoint(eye,look,distance,collided);
        return point!=null&&clear(eye,point,room,CAST_RANGE)?point:null;
    }
    private final class Native implements Host {
        @Override public Input current(UUID owner,int tick,Step phase){
            if(!browsingNative||!live(tick)||!caster.method_5667().equals(owner))return null;
            var a=authority.current(server,world,caster,tick);
            if(!same(a,a)||a.room.generation==a.room.collider||phase!=Step.VALIDATE
               &&(!a.permittedCurrentCast||!authority.accepted(a,cue,phase,tick)))return null;
            var r=ownership.observe(world,caster,tick,a.litwick);
            if(r.role()!=PlayerClass.MAGE||r.decision().reason()!=Reason.BASE_ELIGIBLE||!"F014".equals(r.decision().family())
                ||r.ownership()==null||r.ownership().session()!=a.nativeSession)return null;
            var eye=v(caster.method_33571());
            if(!a.room.contains(eye)||!live(tick))return null;
            var aimed=phase==Step.AIM?choose(eye,a.room):null;
            lastFrame=a;
            return new Input(new Mage(r.ownership(),r.role(),a.affinity,a.litwick,a.activeBond,a.earnedProfile,a.playerLife,
                a.room.generation,eye,true,phase==Step.VALIDATE||a.permittedCurrentCast),aimed);
        }
        @Override public Ray ray(Mage mage,V point,int tick){
            if(!browsingNative||!live(tick)||mage==null||mage.root().player()!=caster||mage.root().world()!=world
                ||mage.root().tick()!=tick||!Objects.equals(mage.eye(),v(caster.method_33571())))return null;
            var before=lastFrame;var after=authority.current(server,world,caster,tick);
            if(!same(before,after)||!live(tick)||mage.room()!=after.room.generation||mage.bond()!=after.activeBond
                ||mage.root().session()!=after.nativeSession||mage.profile()!=after.earnedProfile)return null;
            return clear(mage.eye(),point,after.room,KEEP_RANGE)?
                new Ray(after.room.collider,world,after.room.generation,caster,mage.eye(),point,true,true,true,true):null;
        }
    }
}
