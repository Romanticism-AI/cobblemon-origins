package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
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
import static origins.partybond.root.MisdreavusAstonish.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;

/** OFF F015 exact agent-reviewed normal/rear damage and native one-hit writer; no registration or private admission issuer. */
final class NativeMisdreavusAstonish {
    record Scope(Object session,Object life,Object profile,Object bond,UUID misdreavus,Object room,PokemonEntity victim,
                UUID hitId,Object action,int baseMilli,boolean ghostRogue,boolean pendingDirect,boolean exclusiveOriginalWriter){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&misdreavus!=null&&!misdreavus.equals(new UUID(0,0))
            &&room!=null&&victim!=null&&hitId!=null&&!hitId.equals(new UUID(0,0))&&action!=null&&baseMilli>0&&baseMilli<=1_000_000
            &&ghostRogue&&pendingDirect&&exclusiveOriginalWriter;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&misdreavus.equals(s.misdreavus)&&room==s.room&&victim==s.victim&&hitId.equals(s.hitId)&&action==s.action&&baseMilli==s.baseMilli;}
    }
    interface Authority {
        /** Independently admitted exact Ghost Rogue, accepted original exclusive pending native direct action,
         * eligible unowned hostile, same room, actual approved current engine B (in milli HP), not player-provided stats. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 actor,Object exactAction,int tick);
    }
    private record Seen(Scope scope,Frame frame,float health,float absorption){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final MisdreavusAstonish policy;
    private final Object traceIdentity=new Object();private final IdentityHashMap<Object,Boolean> attempted=new IdentityHashMap<>();
    private Object cue;private Seen frozen;private long serial;private boolean busy,retired;
    private NativeMisdreavusAstonish(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility e,RootBondPolicy roots,Authority h,Path catalog)throws IOException{
        server=s;world=w;actor=a;eligibility=e;authority=h;
        policy=MisdreavusAstonish.candidateOnly(s!=null,roots,s,a==null?null:a.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeMisdreavusAstonish candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 a,
            NativeRootBondEligibility.PrivateAdmission admitted,Authority h,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeMisdreavusAstonish(null,null,null,null,null,null,null);
        if(s==null||w==null||a==null||admitted==null||h==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)
            throw new IllegalArgumentException("exact private F015 scope");
        return new NativeMisdreavusAstonish(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),RootBondPolicy.readExact(roots),h,catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world
        &&actor.method_5805()&&!actor.method_31481()&&actor.field_13974.method_14257()==class_1934.field_9216
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean target(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()
        ||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    static int nominalMilli(int base,Tier tier){
        if(base<=0||base>1_000_000||tier==null)return 0;
        return (int)((long)base*(tier==Tier.REAR?120:95)/100);
    }
    static float nominal(int base,Tier tier){double exact=(double)nominalMilli(base,tier)/1000;float n=(float)exact;return n>exact?Math.nextDown(n):n;}
    private Seen see(int t,Scope expected){
        if(!live(t)||cue==null)return null;
        var s=authority.current(server,world,actor,cue,t);
        if(s==null||!s.valid()||s.action!=cue||expected!=null&&!expected.same(s)||!target(s.victim))return null;
        var o=eligibility.observe(world,actor,t,s.misdreavus);
        if(o.role()!=PlayerClass.ROGUE||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F015".equals(o.decision().family())
            ||o.ownership()==null||o.ownership().session()!=s.session)return null;
        var direction=NativeOshawottShellDuel.direction(s.victim.method_36454());if(direction==null)return null;
        var f=new Frame(o.ownership(),PlayerClass.ROGUE,true,s.misdreavus,s.bond,s.life,s.profile,s.room,
            v(actor.method_19538()),v(actor.method_33571()),v(s.victim.method_19538()),body(s.victim),direction[0],direction[1],
            TargetKind.CONTROLLED_HOSTILE,true,new Hit(s.hitId,s.action,Source.ASTONISH,actor,s.victim,s.victim.method_5667(),s.room,t,true));
        float hp=s.victim.method_6032(),abs=s.victim.method_6067();
        if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!s.same(authority.current(server,world,actor,cue,t))||!live(t))return null;
        return new Seen(s,f,hp,abs);
    }
    private static boolean same(Seen a,Seen b){
        if(a==null||b==null||!a.scope.same(b.scope)||a.health!=b.health||a.absorption!=b.absorption)return false;
        var x=a.frame;var y=b.frame;
        return x.root().same(y.root())&&x.role()==y.role()&&x.ghostAffinity()==y.ghostAffinity()&&x.misdreavus().equals(y.misdreavus())
            &&x.bond()==y.bond()&&x.life()==y.life()&&x.profile()==y.profile()&&x.room()==y.room()&&x.feet().equals(y.feet())&&x.eye().equals(y.eye())
            &&x.targetFeet().equals(y.targetFeet())&&x.targetBody().equals(y.targetBody())&&x.facingX()==y.facingX()&&x.facingZ()==y.facingZ()
            &&x.targetKind()==y.targetKind()&&x.livingTarget()==y.livingTarget()&&x.hit().equals(y.hit());
    }
    private Contact trace(Frame f,int t){
        if(!live(t)||f==null||!(f.hit().target() instanceof PokemonEntity target)||!target(target))return null;
        var eye=actor.method_33571();var look=actor.method_5828(1);var box=body(target);var p=v(eye);var direction=v(look);
        if(!p.equals(f.eye())||!box.equals(f.targetBody())||!v(target.method_19538()).equals(f.targetFeet()))return null;
        var contact=NativeRattataSuckerPunch.contact(p,direction,box.min(),box.max(),RANGE);if(contact==null)return null;
        var border=world.method_8621();if(!border.method_35317(p.x(),p.z())||!border.method_35317(contact.x(),contact.z()))return null;
        for(int x=(int)Math.floor(Math.min(p.x(),contact.x()))>>4;x<=((int)Math.floor(Math.max(p.x(),contact.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(p.z(),contact.z()))>>4;z<=((int)Math.floor(Math.max(p.z(),contact.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        double distance=Math.sqrt(p.distance2(contact));var corridor=new class_238(Math.min(p.x(),contact.x())-.001,Math.min(p.y(),contact.y())-.001,Math.min(p.z(),contact.z())-.001,
            Math.max(p.x(),contact.x())+.001,Math.max(p.y(),contact.y())+.001,Math.max(p.z(),contact.z())+.001);
        for(var e:world.method_8333(actor,corridor,x->x instanceof class_1309&&x!=target&&x.method_5805())){
            var b=e.method_5829();
            if(NativeHoothootDreamEater.intersects(p,direction,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),distance))return null;
        }
        var hit=world.method_17742(new class_3959(eye,new class_243(contact.x(),contact.y(),contact.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor));
        if(hit.method_17783()!=class_239.class_240.field_1333||!live(t)||!target(target)||!eye.equals(actor.method_33571())||!look.equals(actor.method_5828(1))||!box.equals(body(target)))return null;
        return new Contact(traceIdentity,f.hit().nativeAction(),actor,target,target.method_5667(),f.room(),t,contact,true,true,true);
    }
    Result strike(Object accepted,int t){
        if(!live(t)||busy||accepted==null||serial==Long.MAX_VALUE)return new Result(State.OFF,null);
        if(attempted.containsKey(accepted))return new Result(State.REPLAY,null);
        if(attempted.size()>=65536){revoke();return new Result(State.OFF,null);}
        busy=true;cue=accepted;
        try{
            frozen=see(t,null);if(frozen==null)return new Result(State.INVALID,null);
            attempted.put(accepted,Boolean.TRUE);
            var result=policy.strike(++serial,t);
            if(result.state()==State.UNKNOWN||result.state()==State.OFF)revoke();
            return result;
        }catch(RuntimeException|LinkageError unknown){revoke();return new Result(State.OFF,null);}
        finally{frozen=null;cue=null;busy=false;}
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t){
            if(!busy||frozen==null||!actor.method_5667().equals(owner))return null;
            var now=see(t,frozen.scope);return same(frozen,now)?now.frame:null;
        }
        public Contact trace(Frame exact,int t){return NativeMisdreavusAstonish.this.trace(exact,t);}
        public Commit settleAstonishOnce(Frame f,Plan plan){
            if(frozen==null||plan==null||plan.hit()!=f.hit()||plan.tier()==null||!live(f.hit().tick()))return Commit.REFUSED;
            var now=see(f.hit().tick(),frozen.scope);
            if(!same(frozen,now)||!plan.contact().equals(trace(f,f.hit().tick()))||!live(f.hit().tick()))return Commit.REFUSED;
            var finalScope=see(f.hit().tick(),now.scope);if(!same(now,finalScope))return Commit.REFUSED;
            float amount=nominal(now.scope.baseMilli,plan.tier());if(amount<=0)return Commit.REFUSED;
            var src=actor.method_48923().method_48802(actor);
            if(!src.method_49708(class_8111.field_42320)||src.method_5526()!=actor||src.method_5529()!=actor)return Commit.REFUSED;
            // This exact exclusive pending attack is the only stock write. Do not separately emit a Ghost hit.
            var fieldBefore=NativeWildDamageEvidence.observe(world,now.scope.victim,f.hit().tick(),true);
            if(fieldBefore==null||fieldBefore.worldHealth()!=now.health||fieldBefore.worldAbsorption()!=now.absorption)return Commit.REFUSED;
            boolean did=now.scope.victim.method_5643(src,amount);
            var field=NativeWildDamageEvidence.settle(fieldBefore,NativeWildDamageEvidence.observe(world,now.scope.victim,f.hit().tick(),false));
            if(field==null||!live(f.hit().tick())||now.scope.victim.method_37908()!=world||!NativeRattataSuckerPunch.confirmed(did,now.health,now.absorption,
                now.scope.victim.method_6032(),now.scope.victim.method_6067(),amount)){
                revoke();throw new IllegalStateException("ambiguous native Astonish impact");
            }
            return Commit.APPLIED;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;cue=null;frozen=null;policy.revoke();}}
}
