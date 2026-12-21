package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.IdentityHashMap;
import java.util.UUID;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1934;
import net.minecraft.class_1309;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.RattataSuckerPunch.*;

/** OFF F006 direct native private hit. No input, enrollment, cooldown, phase or Dark coefficient authority invented. */
final class NativeRattataSuckerPunch {
    private static final String CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    record Scope(Object session,Object life,Object profile,Object bond,UUID rattata,Object encounter,
                 PokemonEntity target,Object windup,Phase phase,Object input,float amount,double reach,
                 boolean darkTaggedRogueOperation,boolean exclusiveWriter,boolean reviewedNativeDamage){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&rattata!=null&&!rattata.equals(new UUID(0,0))
            &&encounter!=null&&target!=null&&windup!=null&&phase==Phase.WINDUP&&input!=null&&Float.isFinite(amount)&&amount>0
            &&Double.isFinite(reach)&&reach>0&&reach<=4.5&&darkTaggedRogueOperation&&exclusiveWriter&&reviewedNativeDamage;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&rattata.equals(s.rattata)&&encounter==s.encounter&&target==s.target&&windup==s.windup&&phase==s.phase&&input==s.input
            &&amount==s.amount&&reach==s.reach;}
    }
    interface Authority {
        /** Independently current enrolled/authenticated exact Rogue, accepted server input, hostile windup,
         * approved damage amount/reach, dark-modifier settlement and exclusive writer. No tag/packet claims. */
        Scope current(MinecraftServer s,class_3218 w,class_3222 actor,Object accepted,int tick);
    }
    record Ray(V eye,V direction,V contact,V minimum,V maximum){}
    private record Seen(Scope scope,Read root,Ray ray,float health,float absorption){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final RattataSuckerPunch policy;
    static final class Cues{
        private final IdentityHashMap<Object,Boolean> accepted=new IdentityHashMap<>();
        Outcome claim(Object cue){
            if(cue==null)return Outcome.INVALID;
            if(accepted.containsKey(cue))return Outcome.REPLAY;
            if(accepted.size()>=MAX_CONFIRMED_WINDUPS)return Outcome.OFF;
            accepted.put(cue,Boolean.TRUE);return null;
        }
    }
    private final Cues cues=new Cues();
    private long serial;private boolean busy,retired;
    private NativeRattataSuckerPunch(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,RootBondPolicy roots,Authority a){
        server=s;world=w;actor=p;eligibility=e;authority=a;policy=RattataSuckerPunch.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667());
    }
    static NativeRattataSuckerPunch candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,
            NativeRootBondEligibility.PrivateAdmission admitted,Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeRattataSuckerPunch(null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||admitted==null||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||p.method_37908()!=w)throw new IllegalArgumentException("exact private Sucker Punch scope");
        if(!CATALOG.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F006 Stage II");
        return new NativeRattataSuckerPunch(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),RootBondPolicy.readExact(roots),a);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t
        &&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()
        &&actor.field_13974.method_14257()==class_1934.field_9216&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor
        &&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean target(PokemonEntity e){
        if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e
            ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    private static V v(class_243 x){return new V(x.field_1352,x.field_1351,x.field_1350);}
    /** Exact slab contact with actual unit gaze, not just facing within an arbitrary cone. */
    static V contact(V eye,V look,V min,V max,double reach){
        if(eye==null||look==null||min==null||max==null||!eye.valid()||!look.valid()||!min.valid()||!max.valid()
            ||!Double.isFinite(reach)||reach<=0||reach>4.5)return null;
        double norm=Math.sqrt(look.x()*look.x()+look.y()*look.y()+look.z()*look.z());
        if(Math.abs(norm-1)>1e-5)return null;
        double lo=0,hi=reach;double[] origin={eye.x(),eye.y(),eye.z()},direction={look.x(),look.y(),look.z()},
            a={min.x(),min.y(),min.z()},b={max.x(),max.y(),max.z()};
        for(int i=0;i<3;i++){
            if(a[i]>=b[i])return null;
            if(Math.abs(direction[i])<1e-10){if(origin[i]<a[i]||origin[i]>b[i])return null;continue;}
            double x=(a[i]-origin[i])/direction[i],y=(b[i]-origin[i])/direction[i];
            lo=Math.max(lo,Math.min(x,y));hi=Math.min(hi,Math.max(x,y));if(lo>hi)return null;
        }
        return lo>1e-6?new V(eye.x()+look.x()*lo,eye.y()+look.y()*lo,eye.z()+look.z()*lo):null;
    }
    private static boolean inside(V p,V a,V b){return p.x()>=a.x()&&p.x()<=b.x()&&p.y()>=a.y()&&p.y()<=b.y()&&p.z()>=a.z()&&p.z()<=b.z();}
    private Ray ray(PokemonEntity e,double reach,int t){
        if(!live(t)||!target(e))return null;
        var origin=actor.method_33571();var look=actor.method_5828(1);var b=e.method_5829();
        var eye=v(origin);var direction=v(look);var min=new V(b.field_1323,b.field_1322,b.field_1321);var max=new V(b.field_1320,b.field_1325,b.field_1324);
        var point=contact(eye,direction,min,max,reach);if(point==null)return null;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(point.x(),point.z()))return null;
        for(int x=(int)Math.floor(Math.min(eye.x(),point.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),point.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(eye.z(),point.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),point.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        double distance=Math.sqrt(eye.distance2(point));
        var corridor=new class_238(Math.min(eye.x(),point.x())-.001,Math.min(eye.y(),point.y())-.001,Math.min(eye.z(),point.z())-.001,
            Math.max(eye.x(),point.x())+.001,Math.max(eye.y(),point.y())+.001,Math.max(eye.z(),point.z())+.001);
        for(var other:world.method_8333(actor,corridor,x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var bounds=other.method_5829();
            var low=new V(bounds.field_1323,bounds.field_1322,bounds.field_1321);var high=new V(bounds.field_1320,bounds.field_1325,bounds.field_1324);
            if(inside(eye,low,high)||contact(eye,direction,low,high,distance)!=null)return null;
        }
        var hit=world.method_17742(new class_3959(origin,new class_243(point.x(),point.y(),point.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor));
        if(hit.method_17783()!=class_239.class_240.field_1333||!live(t)||!target(e)||!origin.equals(actor.method_33571())||!look.equals(actor.method_5828(1))||!b.equals(e.method_5829()))return null;
        return new Ray(eye,direction,point,min,max);
    }
    private Seen see(Object input,int t,Scope expected){
        if(!live(t))return null;
        var s=authority.current(server,world,actor,input,t);
        if(s==null||!s.valid()||s.input!=input||expected!=null&&!expected.same(s)||!target(s.target))return null;
        var o=eligibility.observe(world,actor,t,s.rattata);
        if(o.role()!=PlayerClass.ROGUE||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F006".equals(o.decision().family())
            ||o.ownership()==null||o.ownership().session()!=s.session)return null;
        var path=ray(s.target,s.reach,t);float hp=s.target.method_6032(),abs=s.target.method_6067();
        if(path==null||!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!s.same(authority.current(server,world,actor,input,t))||!live(t))return null;
        return new Seen(s,o.ownership(),path,hp,abs);
    }
    private static boolean same(Seen a,Seen b){return a!=null&&b!=null&&a.scope.same(b.scope)&&a.root.same(b.root)
        &&a.ray.equals(b.ray)&&a.health==b.health&&a.absorption==b.absorption;}
    static boolean confirmed(boolean accepted,float hp,float abs,float nextHp,float nextAbs,float nominal){
        if(!accepted||!Float.isFinite(hp)||!Float.isFinite(abs)||!Float.isFinite(nextHp)||!Float.isFinite(nextAbs)||!Float.isFinite(nominal)
            ||hp<=0||abs<0||nextHp<0||nextHp>hp||nextAbs<0||nextAbs>abs||nominal<=0)return false;
        double loss=(double)hp-nextHp+(double)abs-nextAbs;
        return loss>0&&loss<=(double)nominal+Math.ulp(hp)+Math.ulp(abs);
    }
    Outcome cast(Object accepted,int t){
        if(!live(t)||accepted==null||busy||serial==Long.MAX_VALUE)return Outcome.OFF;
        busy=true;
        try{
            var first=see(accepted,t,null);if(first==null)return Outcome.INELIGIBLE;
            var claim=cues.claim(accepted);if(claim!=null){if(claim==Outcome.OFF)revoke();return claim;}
            return policy.cast(++serial,t,first.scope.rattata,new Host(){
                @Override public Witness current(){
                    var now=see(accepted,t,first.scope);if(!same(first,now))return null;
                    var s=now.scope;return new Witness(now.root,PlayerClass.ROGUE,s.bond,s.rattata,s.encounter,s.target,s.windup,s.phase,true,true);
                }
                @Override public boolean confirm(Witness witness,Effect effect){
                    if(effect!=Effect.SUCKER_PUNCH_DARK_DIRECT_PVE||witness==null||!witness.same(current()))return false;
                    var last=see(accepted,t,first.scope);if(!same(first,last))return false;
                    var src=actor.method_48923().method_48802(actor);
                    if(!src.method_49708(class_8111.field_42320)||src.method_5526()!=actor||src.method_5529()!=actor)return false;
                    // The stock source carries the exact independently approved native amount; this class does not invent Dark damage math.
                    var fieldBefore=NativeWildDamageEvidence.observe(world,last.scope.target,t,true);
                    if(fieldBefore==null||fieldBefore.worldHealth()!=last.health||fieldBefore.worldAbsorption()!=last.absorption)return false;
                    boolean did=last.scope.target.method_5643(src,last.scope.amount);
                    var field=NativeWildDamageEvidence.settle(fieldBefore,NativeWildDamageEvidence.observe(world,last.scope.target,t,false));
                    if(field==null||!live(t)||last.scope.target.method_37908()!=world||!confirmed(did,last.health,last.absorption,last.scope.target.method_6032(),last.scope.target.method_6067(),last.scope.amount)){
                        // Even a false native return may have side effects; never retry this potentially issued hit.
                        revoke();throw new IllegalStateException("unconfirmed Sucker Punch damage settlement");
                    }
                    return true;
                }
            });
        }catch(RuntimeException|LinkageError unknown){revoke();return Outcome.OFF;}
        finally{busy=false;}
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();}}
}
