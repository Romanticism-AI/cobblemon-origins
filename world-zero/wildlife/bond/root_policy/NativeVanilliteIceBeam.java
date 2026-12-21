package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
import java.util.HashSet;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_1799;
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
import static origins.partybond.root.VanilliteIceBeam.*;

/** OFF F030 first direct native Ice Beam and exact prior field-hit Casing acquisition; no projectile or gear issuer. */
final class NativeVanilliteIceBeam {
    record Scope(Object session,Object life,Object profile,Object bond,UUID vanillite,Object room,boolean ice,
                 boolean knownWeapon,int selected,class_1799 hand,NativeF030WeaponCustody.Weapon nozzle){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&vanillite!=null&&!vanillite.equals(new UUID(0,0))
            &&room!=null&&ice&&knownWeapon&&hand!=null;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&vanillite.equals(s.vanillite)&&room==s.room&&selected==s.selected&&hand==s.hand
            &&(nozzle==null?s.nozzle==null:nozzle.same(s.nozzle));}
    }
    record PriorIceReceipt(Object independentIceClassifier,Object originalOperation,class_1282 originalSource,PokemonEntity target,int tick,
                           NativeWildDamageEvidence.Evidence field,boolean exactManualDirectIce,boolean distinctNonBeam){
        boolean valid(class_3222 caster,class_3218 world,Object operation,PokemonEntity victim,int t){
            return independentIceClassifier!=null&&independentIceClassifier!=originalOperation&&independentIceClassifier!=originalSource
                &&independentIceClassifier!=field&&originalOperation==operation&&originalSource!=null&&caster!=null
                &&originalSource.method_5526()==caster&&originalSource.method_5529()==caster&&originalSource.method_49708(class_8111.field_42320)
                &&target==victim&&tick==t&&field!=null&&field.confirmedTarget(world,victim,t)&&exactManualDirectIce&&distinctNonBeam;
        }
    }
    record Shot(UUID id,Object operation,PokemonEntity target,int milliB,boolean manualDirectIce,boolean exclusiveWriter,
                boolean beam,PriorIceReceipt previousField){
        boolean same(Shot x){return x!=null&&id!=null&&id.equals(x.id)&&operation==x.operation&&target==x.target&&milliB==x.milliB
            &&manualDirectIce&&x.manualDirectIce&&exclusiveWriter==x.exclusiveWriter&&beam==x.beam&&previousField==x.previousField;}
    }
    record Receipt(Object independentObserver,Object operation,class_1282 source,PokemonEntity target,int tick,float amount,
                   boolean accepted,NativeWildDamageEvidence.Evidence fieldEvidence,boolean ownExactIceOperation){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 mage,int tick);
        /** Exact original accepted cast or independently observed manual direct Ice field hit from a different skill. */
        Shot shot(Scope scope,Object immutableCue,Step step,int tick);
        boolean accepted(Scope scope,Shot shot,Object cue,Step step,int tick);
        /** Single native exclusive Ice-effect writer on the original source, exact canonical B supplied independently. */
        boolean reserve(Scope scope,Shot shot,class_1282 source,float amount,boolean twoCasings,int tick);
        Receipt settled(Scope scope,Shot shot,class_1282 source,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,int tick);
    }
    private record Pending(Object cue,Scope scope,Shot shot,int due,Object connection){}
    static final class CasingFence{
        private final IdentityHashMap<Object,Boolean> receipts=new IdentityHashMap<>(),actions=new IdentityHashMap<>();
        private final HashSet<Object> fields=new HashSet<>();
        boolean claim(Object receipt,Object action,Object exactField){
            if(receipt==null||action==null||exactField==null||receipts.size()>=65536||receipts.containsKey(receipt)
                ||actions.containsKey(action)||fields.contains(exactField))return false;
            receipts.put(receipt,Boolean.TRUE);actions.put(action,Boolean.TRUE);fields.add(exactField);return true;
        }
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final VanilliteIceBeam policy;
    private final Object rayIdentity=new Object();private final CasingFence priorFields=new CasingFence();
    private final IdentityHashMap<Object,Boolean> beamActions=new IdentityHashMap<>();
    private Object cue,phaseConnection;private Scope view;private Shot shot;private Step phase;private Pending pending;private long serial;private boolean busy,retired;
    private NativeVanilliteIceBeam(MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility e,Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;mage=m;eligibility=e;authority=a;policy=VanilliteIceBeam.candidateOnly(s!=null,roots,s,m==null?null:m.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeVanilliteIceBeam candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeVanilliteIceBeam(null,null,null,null,null,null,null);
        if(s==null||w==null||m==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||m.method_37908()!=w)
            throw new IOException("missing private F030 exact native scope");
        return new NativeVanilliteIceBeam(s,w,m,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world
        &&mage.method_5805()&&!mage.method_31481()&&mage.field_13987!=null&&mage.field_13987.method_32311()==mage
        &&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean target(PokemonEntity e,boolean prior){
        if(e==null||e.method_37908()!=world||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()
            ||e.isBattleClone()||!prior&&!e.method_5805())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&(!prior?p.getCurrentHealth()>0:p.getCurrentHealth()>=0);
    }
    private boolean scope(Scope s,int t){return live(t)&&(!busy||mage.field_13987==phaseConnection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,mage,t))
        &&NativeF030WeaponCustody.verifies(mage,s.selected,s.hand,s.nozzle);}
    private boolean valid(Shot h,Scope s,int t,Step step){
        if(h==null||h.id==null||h.id.equals(new UUID(0,0))||h.operation!=cue||!h.manualDirectIce||h.target==null||!target(h.target,step==Step.ACQUIRE)
            ||!authority.accepted(s,h,cue,step,t))return false;
        if(step==Step.ACQUIRE)return !h.beam&&h.previousField!=null&&h.previousField.valid(mage,world,h.operation,h.target,t)
            &&h.previousField.field.worldHealthAfter()==h.target.method_6032()&&h.previousField.field.worldAbsorptionAfter()==h.target.method_6067()
            &&!h.previousField.field.captureWeakeningProven();
        return h.beam&&h.exclusiveWriter&&h.previousField==null&&h.milliB>0&&h.milliB<=1_000_000;
    }
    static V contact(V eye,V look,V min,V max,double reach){
        if(eye==null||look==null||min==null||max==null||!eye.valid()||!look.valid()||!min.valid()||!max.valid()
            ||!Double.isFinite(reach)||reach<=0||reach>15)return null;
        if(Math.abs(Math.sqrt(look.x()*look.x()+look.y()*look.y()+look.z()*look.z())-1)>1e-5)return null;
        double lo=0,hi=reach;double[] origin={eye.x(),eye.y(),eye.z()},d={look.x(),look.y(),look.z()},a={min.x(),min.y(),min.z()},b={max.x(),max.y(),max.z()};
        for(int i=0;i<3;i++){
            if(a[i]>=b[i])return null;
            if(Math.abs(d[i])<1e-10){if(origin[i]<a[i]||origin[i]>b[i])return null;continue;}
            double x=(a[i]-origin[i])/d[i],y=(b[i]-origin[i])/d[i];
            lo=Math.max(lo,Math.min(x,y));hi=Math.min(hi,Math.max(x,y));if(lo>hi)return null;
        }
        return lo>1e-6?new V(eye.x()+look.x()*lo,eye.y()+look.y()*lo,eye.z()+look.z()*lo):null;
    }
    static int nominalMilli(int base,boolean casings){return base>0&&base<=1_000_000?(int)((long)base*(casings?162:140)/100):0;}
    static float nominal(int base,boolean casings){double exact=(double)nominalMilli(base,casings)/1000;float a=(float)exact;return a>exact?Math.nextDown(a):a;}
    static boolean receipt(Receipt r,Shot shot,class_1282 source,float amount,boolean accepted,NativeWildDamageEvidence.Evidence evidence,int t){
        return r!=null&&shot!=null&&source!=null&&evidence!=null&&r.independentObserver!=null&&r.independentObserver!=shot.operation
            &&r.independentObserver!=source&&r.operation==shot.operation&&r.source==source&&r.target==shot.target&&r.tick==t&&r.amount==amount
            &&r.accepted==accepted&&r.fieldEvidence==evidence&&r.ownExactIceOperation&&!evidence.captureWeakeningProven();
    }
    Result action(Object accepted,int t,Step step){
        if(!live(t)||busy||accepted==null||step==null||serial==Long.MAX_VALUE)return new Result(State.OFF,0,null,false);
        if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.FIRE&&(pending==null||pending.cue!=accepted||pending.due!=t))return new Result(State.NOT_READY,0,null,false);
        if(step==Step.AIM&&pending!=null)return new Result(State.NOT_READY,0,null,false);
        busy=true;cue=accepted;phase=step;phaseConnection=mage.field_13987;
        try{
            var r=policy.update(++serial,t,step);
            if(step==Step.FIRE)pending=null;
            if(r.state()==State.AIMING)pending=new Pending(cue,view,shot,t+r.variant().cast,phaseConnection);
            if(r.state()==State.UNKNOWN||r.state()==State.OFF)revoke();
            if((r.state()==State.ACQUIRED||r.state()==State.FIRED)&&r.casings()>0){
                try{if(scope(view,t)){
                    var at=v(mage.method_33571());for(int i=0;i<r.casings();i++)
                        world.method_14166(mage,class_2398.field_28013,false,at.x()+(i==0?-.3:.3),at.y()+.18,at.z(),1,0,0,0,0);
                }}catch(RuntimeException|LinkageError ignored){}
            }
            return r;
        }catch(RuntimeException|LinkageError error){revoke();return new Result(State.UNKNOWN,0,null,false);}
        finally{busy=false;cue=null;phase=null;view=null;shot=null;phaseConnection=null;}
    }
    Variant previewVariant(int t){
        if(!live(t)||busy)return null;
        try{var s=authority.current(server,world,mage,t);return scope(s,t)?s.nozzle==null?Variant.BASE:Variant.NOZZLE:null;}
        catch(RuntimeException|LinkageError denied){return null;}
    }
    int due(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    private Ray trace(Witness exact,int t,Step step){
        if(exact==null||!scope(view,t)||shot==null||!valid(shot,view,t,step)||exact.shot().target()!=shot.target)return null;
        var eye=v(mage.method_33571());var box=body(shot.target);double range=step==Step.ACQUIRE?15:view.nozzle==null?15:12;
        var point=contact(eye,v(mage.method_5828(1)),box.min(),box.max(),range);
        if(point==null||!eye.equals(exact.mage().eye())||!point.equals(exact.shot().contact()))return null;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(point.x(),point.z()))return null;
        for(int x=(int)Math.floor(Math.min(eye.x(),point.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),point.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(eye.z(),point.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),point.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        double length=Math.sqrt(eye.distance2(point));if(length<=1e-6||length>range)return null;
        var d=new V((point.x()-eye.x())/length,(point.y()-eye.y())/length,(point.z()-eye.z())/length);
        var corridor=new class_238(Math.min(eye.x(),point.x())-.001,Math.min(eye.y(),point.y())-.001,Math.min(eye.z(),point.z())-.001,
            Math.max(eye.x(),point.x())+.001,Math.max(eye.y(),point.y())+.001,Math.max(eye.z(),point.z())+.001);
        for(var e:world.method_8333(mage,corridor,x->x instanceof class_1309&&x!=shot.target&&x.method_5805())){
            var b=e.method_5829();
            if(NativeHoothootDreamEater.intersects(eye,d,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),length))return null;
        }
        var hit=world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(point.x(),point.y(),point.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,mage));
        if(hit.method_17783()!=class_239.class_240.field_1333||!scope(view,t)||!shot.same(authority.shot(view,cue,step,t))
            ||!eye.equals(v(mage.method_33571()))||!box.equals(body(shot.target))
            ||!point.equals(contact(eye,v(mage.method_5828(1)),box.min(),box.max(),range)))return null;
        return new Ray(rayIdentity,cue,shot.target,view.room,point,t,true,true,true);
    }
    private final class HostImpl implements Host {
        public Witness current(UUID owner,int t,Step step){
            if(!busy||phase!=step||!mage.method_5667().equals(owner))return null;
            var s=authority.current(server,world,mage,t);if(!scope(s,t))return null;
            var h=authority.shot(s,cue,step,t);if(!valid(h,s,t,step))return null;
            if(step==Step.FIRE&&(pending==null||pending.connection!=phaseConnection||!pending.scope.same(s)||!pending.shot.same(h)))return null;
            var o=eligibility.observe(world,mage,t,s.vanillite);
            if(o.role()!=PlayerClass.MAGE||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F030".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session||!scope(s,t))return null;
            if(step==Step.ACQUIRE){
                // The exact previous independent field receipt is single-use even if caller supplies a fresh claimed cast UUID.
                if(shot!=null&&shot.previousField!=h.previousField)return null;
                if(shot==null){
                    if(!priorFields.claim(h.previousField.field,h.operation,h.previousField.field.fieldKey()))return null;
                }
            }
            var eye=v(mage.method_33571());var box=body(h.target);
            var point=contact(eye,v(mage.method_5828(1)),box.min(),box.max(),step==Step.ACQUIRE?15:s.nozzle==null?15:12);
            if(point==null)return null;
            view=s;shot=h;Item weapon=s.nozzle==null?null:new Item(NOZZLE,s.nozzle.instance(),s.nozzle.generation(),s.nozzle.owner(),s.nozzle.exactHand(),true);
            return new Witness(new Mage(o.ownership(),PlayerClass.MAGE,true,s.vanillite,s.bond,s.profile,s.life,s.room,eye,true,weapon),
                new Shoot(h.id,h.operation,mage,h.target,h.target.method_5667(),s.room,t,point,true,true,true,true,h.beam,step!=Step.ACQUIRE,step==Step.ACQUIRE));
        }
        public Ray directRay(Witness exact,int t,Step step){return trace(exact,t,step);}
        public Commit beamOnce(Plan plan){
            if(plan==null||shot==null||phase!=Step.FIRE||!scope(view,plan.exact().shot().tick()))return Commit.REFUSED;
            int t=plan.exact().shot().tick();var s=view;var h=shot;
            if(plan.exact().shot().target()!=h.target||trace(plan.exact(),t,Step.FIRE)==null||plan.variant()!=(s.nozzle==null?Variant.BASE:Variant.NOZZLE))return Commit.REFUSED;
            var source=mage.method_48923().method_48802(mage);
            if(source.method_5526()!=mage||source.method_5529()!=mage||!source.method_49708(class_8111.field_42320)
                ||source.method_48789(class_8103.field_42969)||source.method_48789(class_8103.field_42241)||source.method_48789(class_8103.field_42242)
                ||source.method_48789(class_8103.field_42243)||source.method_48789(class_8103.field_42244)||source.method_48789(class_8103.field_42245)
                ||source.method_48789(class_8103.field_43116))return Commit.REFUSED;
            float amount=nominal(h.milliB,plan.spendsTwoCasings());if(amount<=0||beamActions.size()>=65536||beamActions.containsKey(h.operation))return Commit.REFUSED;
            beamActions.put(h.operation,Boolean.TRUE);
            if(!authority.reserve(s,h,source,amount,plan.spendsTwoCasings(),t)
                ||trace(plan.exact(),t,Step.FIRE)==null||!scope(s,t))return Commit.REFUSED;
            var before=NativeWildDamageEvidence.observe(world,h.target,t,true);
            var box=body(h.target);var eye=v(mage.method_33571());
            if(before==null||!plan.exact().mage().eye().equals(eye)||!plan.exact().shot().contact().equals(
                contact(eye,v(mage.method_5828(1)),box.min(),box.max(),plan.variant().range)))return Commit.REFUSED;
            boolean did=h.target.method_5643(source,amount);
            var after=NativeWildDamageEvidence.observe(world,h.target,t,false);
            var field=NativeWildDamageEvidence.settle(before,after);
            var r=field==null?null:authority.settled(s,h,source,amount,did,field,t);
            if(field==null||!receipt(r,h,source,amount,did,field,t)||!live(t)||!scope(s,t)){
                revoke();throw new IllegalStateException("foreign Ice Beam field damage receipt");
            }
            if(!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption())return Commit.MISS;
            if(!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){
                revoke();throw new IllegalStateException("ambiguous Ice Beam native field damage");
            }
            // Beam settles its own internal gain/debit, so even an independently rewrapped field receipt
            // of this same native hit can never later claim a second ACQUIRE.
            if(!priorFields.claim(field,h.operation,field.fieldKey())){
                revoke();throw new IllegalStateException("Ice Beam receipt/action already consumed");
            }
            // Direct instantaneous beam cue only: no projectile entity, flight-time or extra native attack.
            try{
                var a=plan.exact().mage().eye();var b=plan.exact().shot().contact();
                for(int i=0;i<=12;i++){double q=(double)i/12;world.method_14166(mage,class_2398.field_28013,false,
                    a.x()+(b.x()-a.x())*q,a.y()+(b.y()-a.y())*q,a.z()+(b.z()-a.z())*q,1,0,0,0,0);}
            }catch(RuntimeException|LinkageError ignored){}
            return Commit.HIT;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;cue=null;view=null;shot=null;}}
}
