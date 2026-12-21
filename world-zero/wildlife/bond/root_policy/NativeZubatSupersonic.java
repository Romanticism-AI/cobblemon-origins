package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_2398;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.ZubatSupersonic.*;

/** OFF F032 base native direct Supersonic, same target delayed return and Echo Lock. No Fletch, tracking through walls or projectile spawn. */
final class NativeZubatSupersonic {
    record Scope(Object session,Object life,Object profile,Object bond,UUID zubat,Object room,Affinity affinity,Object relicRevision,
                 boolean independentlyKnownNoFletch){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&zubat!=null&&!zubat.equals(new UUID(0,0))
            &&room!=null&&(affinity==Affinity.POISON||affinity==Affinity.FLYING)&&relicRevision!=null&&independentlyKnownNoFletch;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&zubat.equals(s.zubat)&&room==s.room&&affinity==s.affinity&&relicRevision==s.relicRevision;}
    }
    record Shot(UUID id,Object operation,PokemonEntity target,int milliB,Object independentFlyingClassifier,boolean exactLogicalFlying,boolean exclusiveWriter){
        boolean same(Shot s){return s!=null&&id!=null&&id.equals(s.id)&&operation==s.operation&&target==s.target&&milliB==s.milliB&&independentFlyingClassifier!=null&&independentFlyingClassifier==s.independentFlyingClassifier
            &&exactLogicalFlying&&s.exactLogicalFlying&&exclusiveWriter&&s.exclusiveWriter;}
    }
    record Receipt(Object independentObserver,Object operation,class_1282 source,PokemonEntity target,int tick,float amount,
                   boolean accepted,NativeWildDamageEvidence.Evidence fieldEvidence,boolean exactFlyingOperation){}
    interface Authority{
        /** Independently proven base variant (logical Relic slot known, Sounding Fletch absent), current admitted Hunter/Zubat. */
        Scope current(MinecraftServer s,class_3218 w,class_3222 hunter,int tick);
        Shot shot(Scope scope,Object immutableCue,Phase phase,int tick);
        boolean accepted(Scope scope,Shot exact,Object cue,Phase phase,int tick);
        /** Independent one original due callback, same authenticated scope and outward native hit evidence. */
        boolean acceptedReturn(Scope scope,Object cue,NativeWildDamageEvidence.Evidence originalHit,int tick);
        boolean reserve(Scope scope,Shot shot,class_1282 source,float amount,Phase phase,boolean empowered,int tick);
        Receipt settled(Scope scope,Shot shot,class_1282 source,float amount,boolean accepted,NativeWildDamageEvidence.Evidence evidence,int tick);
    }
    private record Pending(Object cue,Scope scope,Shot shot,Phase aim,int due,Object connection){}
    private record Flight(Object cue,Scope scope,Shot shot,int due,Object connection,NativeWildDamageEvidence.Evidence original){}
    private record Marker(Scope scope,PokemonEntity target,Object connection,int until,int last){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final ZubatSupersonic policy;
    private final Object rayIdentity=new Object();private final IdentityHashMap<Object,Boolean> attacks=new IdentityHashMap<>();
    private Pending pending;private Flight flight;private Marker marker;
    private Object cue,connection;private Scope view;private Shot shot;private Phase phase;private NativeWildDamageEvidence.Evidence delivered;
    private long serial;private boolean busy,retired;
    private NativeZubatSupersonic(MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility e,Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;hunter=h;eligibility=e;authority=a;policy=ZubatSupersonic.candidateOnly(s!=null,roots,s,h==null?null:h.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeZubatSupersonic candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeZubatSupersonic(null,null,null,null,null,null,null);
        if(s==null||w==null||h==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||h.method_37908()!=w)
            throw new IOException("missing exact private F032 base native scope");
        return new NativeZubatSupersonic(s,w,h,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world
        &&hunter.method_5805()&&!hunter.method_31481()&&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter
        &&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    private static Result no(Status s){return new Result(s,-1,null,false);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean target(PokemonEntity e){
        if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e
            ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    private boolean scope(Scope s,int t){return live(t)&&(!busy||hunter.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,hunter,t));}
    private boolean valid(Shot h,Scope s,int t,Phase step){
        if(h==null||h.id==null||h.id.equals(new UUID(0,0))||h.operation!=cue||h.independentFlyingClassifier==null||h.independentFlyingClassifier==cue||h.independentFlyingClassifier==h.target
            ||!h.exactLogicalFlying||!h.exclusiveWriter||h.milliB<=0||h.milliB>1_000_000
            ||!target(h.target)||!authority.accepted(s,h,cue,step,t))return false;
        if(step==Phase.RETURN)return flight!=null&&flight.connection==connection&&flight.scope.same(s)&&flight.shot.same(h)
            &&flight.original!=null&&flight.original.confirmedTarget(world,h.target,t-13)&&authority.acceptedReturn(s,cue,flight.original,t);
        if(step==Phase.SEND||step==Phase.LOCK)return pending!=null&&pending.connection==connection&&pending.scope.same(s)&&pending.shot.same(h);
        return true;
    }
    static int nominalMilli(int b,Phase p,boolean empowered){
        if(b<=0||b>1_000_000||p!=Phase.SEND&&p!=Phase.LOCK||p==Phase.SEND&&empowered)return 0;
        return (int)((long)b*(p==Phase.SEND?65:empowered?175:140)/100);
    }
    static float nominal(int b,Phase p,boolean empowered){double exact=(double)nominalMilli(b,p,empowered)/1000;float x=(float)exact;return x>exact?Math.nextDown(x):x;}
    static boolean receipt(Receipt r,Shot shot,class_1282 source,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,int t){
        return r!=null&&shot!=null&&source!=null&&field!=null&&r.independentObserver!=null&&r.independentObserver!=shot.operation&&r.independentObserver!=source&&r.independentObserver!=shot.independentFlyingClassifier
            &&r.operation==shot.operation&&r.source==source&&r.target==shot.target&&r.tick==t&&r.amount==amount&&r.accepted==accepted&&r.fieldEvidence==field
            &&r.exactFlyingOperation&&!field.captureWeakeningProven();
    }
    Result action(Object input,int t,Phase step){
        if(!live(t)||busy||input==null||step==null||serial==Long.MAX_VALUE)return no(Status.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(flight!=null&&t>flight.due)flight=null;
        boolean aim=step==Phase.SEND_AIM||step==Phase.LOCK_AIM;
        if(aim&&pending!=null)return no(Status.NOT_READY);
        if(step==Phase.RETURN&&(flight==null||flight.cue!=input||flight.due!=t))return no(Status.EMPTY);
        if(!aim&&step!=Phase.RETURN&&(pending==null||pending.cue!=input||pending.due!=t||pending.aim!=(step==Phase.SEND?Phase.SEND_AIM:Phase.LOCK_AIM)))return no(Status.NOT_READY);
        busy=true;cue=input;phase=step;connection=hunter.field_13987;
        try{
            var r=policy.tick(++serial,t,step);
            if(!aim&&step!=Phase.RETURN)pending=null;
            if(step==Phase.RETURN)flight=null;
            if(r.status()==Status.WINDUP)pending=new Pending(cue,view,shot,step,r.due(),connection);
            if(r.status()==Status.SENT){
                if(delivered==null||r.due()!=t+13){revoke();return no(Status.UNKNOWN);}
                flight=new Flight(cue,view,shot,r.due(),connection,delivered);
            }
            if(r.status()==Status.ECHO&&view!=null&&shot!=null)signal(shot.target,t,view,false);
            if(r.status()==Status.LOCKED&&r.empowered()&&view!=null&&shot!=null){
                marker=new Marker(view,shot.target,connection,t+40,t);signal(shot.target,t,view,true);
            }
            if(r.status()==Status.UNKNOWN||r.status()==Status.OFF)revoke();return r;
        }catch(RuntimeException|LinkageError error){revoke();return no(Status.UNKNOWN);}
        finally{busy=false;cue=null;view=null;shot=null;phase=null;connection=null;delivered=null;}
    }
    int pendingDue(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    int returnDue(Object exact){return server!=null&&!retired&&server.method_18854()&&flight!=null&&flight.cue==exact?flight.due:-1;}
    private V contact(PokemonEntity e,V eye,double range,boolean returning){
        var b=body(e);V look=v(hunter.method_5828(1));
        if(returning){var a=b.min();var z=b.max();var center=new V(a.x()+(z.x()-a.x())/2,a.y()+(z.y()-a.y())/2,a.z()+(z.z()-a.z())/2);if(!b.includes(center))return null;double n=Math.sqrt(eye.distance2(center));if(n<=1e-6)return null;
            look=new V((center.x()-eye.x())/n,(center.y()-eye.y())/n,(center.z()-eye.z())/n);}
        return NativeVanilliteIceBeam.contact(eye,look,b.min(),b.max(),range);
    }
    private boolean visible(PokemonEntity e,V eye,V point,boolean first,double range){
        if(point==null||eye.distance2(point)>range*range||eye.distance2(point)<=1e-12)return false;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(point.x(),point.z()))return false;
        for(int x=(int)Math.floor(Math.min(eye.x(),point.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),point.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(eye.z(),point.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),point.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return false;
        if(first){
            double n=Math.sqrt(eye.distance2(point));var dir=new V((point.x()-eye.x())/n,(point.y()-eye.y())/n,(point.z()-eye.z())/n);
            var box=new class_238(Math.min(eye.x(),point.x())-.001,Math.min(eye.y(),point.y())-.001,Math.min(eye.z(),point.z())-.001,
                Math.max(eye.x(),point.x())+.001,Math.max(eye.y(),point.y())+.001,Math.max(eye.z(),point.z())+.001);
            for(var other:world.method_8333(hunter,box,x->x instanceof class_1309&&x!=e&&x.method_5805())){
                var b=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,dir,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),n))return false;
            }
        }
        return world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(point.x(),point.y(),point.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter)).method_17783()==class_239.class_240.field_1333;
    }
    private double range(){return phase==Phase.LOCK||phase==Phase.LOCK_AIM?15:13;}
    private void signal(PokemonEntity target,int t,Scope s,boolean lock){
        try{
            if(!scope(s,t)||!target(target))return;
            var owned=eligibility.observe(world,hunter,t,s.zubat);
            if(owned.role()!=PlayerClass.HUNTER||owned.decision().reason()!=Reason.BASE_ELIGIBLE||!"F032".equals(owned.decision().family())
                ||owned.ownership()==null||owned.ownership().session()!=s.session||!scope(s,t))return;
            var eye=v(hunter.method_33571());var point=contact(target,eye,lock?15:13,true);
            if(!visible(target,eye,point,false,lock?15:13))return;
            if(lock)world.method_14166(hunter,class_2398.field_11207,false,point.x(),point.y()+.08,point.z(),2,0,0,0,0);
            else for(int i=0;i<=6;i++){double q=(double)i/6;world.method_14166(hunter,class_2398.field_11207,false,
                point.x()+(eye.x()-point.x())*q,point.y()+(eye.y()-point.y())*q,point.z()+(eye.z()-point.z())*q,1,0,0,0,0);}

        }catch(RuntimeException|LinkageError ignored){}
    }
    /** Optional explicit rendering callback; exact 40t non-interactive owner-only signal, never reveal through wall. */
    void markerTick(int t){
        var m=marker;if(m==null||!live(t)||busy)return;
        try{
            if(t>=m.until||m.connection!=hunter.field_13987||!scope(m.scope,t)||!target(m.target)){marker=null;return;}
            if(t-m.last<10)return;
            signal(m.target,t,m.scope,true);marker=new Marker(m.scope,m.target,m.connection,m.until,t);
        }catch(RuntimeException|LinkageError refused){marker=null;}
    }
    private final class HostImpl implements Host{
        public Hunter current(UUID owner,int t,Phase step){
            if(!busy||step!=phase||!hunter.method_5667().equals(owner))return null;
            var s=authority.current(server,world,hunter,t);if(!scope(s,t))return null;var h=authority.shot(s,cue,step,t);
            if(!valid(h,s,t,step))return null;
            var o=eligibility.observe(world,hunter,t,s.zubat);
            if(o.role()!=PlayerClass.HUNTER||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F032".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session||!scope(s,t))return null;
            var eye=v(hunter.method_33571());var point=contact(h.target,eye,range(),step==Phase.RETURN);if(point==null)return null;
            view=s;shot=h;
            return new Hunter(o.ownership(),PlayerClass.HUNTER,s.affinity,s.zubat,s.bond,s.life,s.profile,s.room,eye,true,null,
                new Target(h.target.method_5667(),h.target,s.room,point,true,true));
        }
        public Ray realRay(Hunter h,int t){
            if(h==null||!scope(view,t)||shot==null||!valid(shot,view,t,phase)||h.target().entity()!=shot.target)return null;
            var eye=v(hunter.method_33571());var point=contact(shot.target,eye,range(),phase==Phase.RETURN);
            if(!eye.equals(h.eye())||point==null||!point.equals(h.target().at())||!visible(shot.target,eye,point,phase!=Phase.RETURN,range())
                ||!scope(view,t)||!shot.same(authority.shot(view,cue,phase,t))||!eye.equals(v(hunter.method_33571()))
                ||!point.equals(contact(shot.target,eye,range(),phase==Phase.RETURN)))return null;
            return new Ray(rayIdentity,hunter,shot.target,view.room,eye,point,t,true,true,true);
        }
        public Commit resolveOnce(Plan p){
            if(p==null||shot==null||phase!=p.spell()||phase!=Phase.SEND&&phase!=Phase.LOCK||!scope(view,p.frame().root().tick()))return Commit.REFUSED;
            var s=view;var h=shot;int t=p.frame().root().tick();
            if(p.frame().target().entity()!=h.target||realRay(p.frame(),t)==null||attacks.size()>=65536||attacks.containsKey(h.operation))return Commit.REFUSED;
            var src=hunter.method_48923().method_48802(hunter);
            if(src.method_5526()!=hunter||src.method_5529()!=hunter||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)
                ||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return Commit.REFUSED;
            float amount=nominal(h.milliB,phase,p.consumeEcho());if(amount<=0)return Commit.REFUSED;
            attacks.put(h.operation,Boolean.TRUE);
            if(!authority.reserve(s,h,src,amount,phase,p.consumeEcho(),t)||realRay(p.frame(),t)==null||!scope(s,t))return Commit.REFUSED;
            var before=NativeWildDamageEvidence.observe(world,h.target,t,true);if(before==null||!p.frame().target().at().equals(contact(h.target,v(hunter.method_33571()),range(),false)))return Commit.REFUSED;
            boolean did=h.target.method_5643(src,amount);
            var after=NativeWildDamageEvidence.observe(world,h.target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            var r=field==null?null:authority.settled(s,h,src,amount,did,field,t);
            if(field==null||!receipt(r,h,src,amount,did,field,t)||!scope(s,t)){revoke();throw new IllegalStateException("foreign native Zubat field receipt");}
            if(!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption())return Commit.MISS;
            if(!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){
                revoke();throw new IllegalStateException("ambiguous native Zubat field damage");
            }
            if(phase==Phase.SEND)delivered=field;
            try{var a=p.frame().eye();var b=p.frame().target().at();for(int i=0;i<=10;i++){
                double q=(double)i/10;world.method_14166(hunter,class_2398.field_11207,false,a.x()+(b.x()-a.x())*q,a.y()+(b.y()-a.y())*q,a.z()+(b.z()-a.z())*q,1,0,0,0,0);
            }}catch(RuntimeException|LinkageError ignored){}
            return Commit.HIT;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&hunter==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;flight=null;marker=null;cue=null;view=null;shot=null;delivered=null;}}
}
