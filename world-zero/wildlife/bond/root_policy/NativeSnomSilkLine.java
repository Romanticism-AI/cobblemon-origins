package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1934;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_5134;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.SnomSilkLine.*;

/** OFF exact native F023 geometry and crossing, with independently owned native world slow ledger. */
final class NativeSnomSilkLine {
    record Scope(Object session,Object life,Object profile,Object bond,UUID snom,Affinity affinity,NativeLitwickWicklight.Room room){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&snom!=null&&!snom.equals(new UUID(0,0))
            &&(affinity==Affinity.ICE||affinity==Affinity.BUG)&&room!=null&&room.generation()!=null&&room.collider()!=null;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&snom.equals(s.snom)&&affinity==s.affinity&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}
    }
    record Movement(UUID id,Object exactCallback,PokemonEntity target,V before,V after,Kind kind,int tick,boolean continuousNativeSweep){}
    interface Authority {
        Scope current(MinecraftServer server,class_3218 world,class_3222 mage,int tick);
        boolean accepted(Scope scope,Object cue,Step phase,int tick);
        /** Exact accepted server-resolved pair, never raw client coordinates without owner and range validation. */
        Pair anchors(Scope scope,Object cue,int tick);
        /** Independently observed genuine pre/post native movement callback and hostile susceptibility. */
        Movement movement(Scope scope,Object exactMovementCallback,int tick);
        /** Same admitted world-exclusive ledger, with verified current native expiry callback continuity. */
        boolean exclusiveSlowLedger(class_3218 world,NativeF023SlowLeaseBank bank,int tick);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;
    private final NativeRootBondEligibility eligibility;private final SnomSilkLine policy;private final Authority authority;private final NativeF023SlowLeaseBank bank;
    private Object cue,pending;private int due=-1;private long serial;private boolean busy,retired;private Scope view;
    private NativeSnomSilkLine(MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility e,Authority a,
        NativeF023SlowLeaseBank b,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;mage=m;eligibility=e;authority=a;bank=b;
        policy=SnomSilkLine.candidateOnly(s!=null,roots,s,m==null?null:m.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeSnomSilkLine candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,NativeF023SlowLeaseBank ledger,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeSnomSilkLine(null,null,null,null,null,null,null,null);
        if(s==null||w==null||m==null||admitted==null||a==null||ledger==null||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||m.method_37908()!=w||!a.exclusiveSlowLedger(w,ledger,s.method_3780()))throw new IOException("missing private F023 native movement custody");
        return new NativeSnomSilkLine(s,w,m,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,ledger,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world
        &&mage.method_5805()&&!mage.method_31481()&&mage.field_13987!=null&&mage.field_13987.method_32311()==mage
        &&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private static V v(class_243 q){return new V(q.field_1352,q.field_1351,q.field_1350);}
    private static class_243 mc(V q){return new class_243(q.x(),q.y(),q.z());}
    private static Result no(Status s){return new Result(s,null,0,0);}
    Result invoke(Object nativeCue,int t,Step phase){
        if(!live(t)||busy||nativeCue==null||phase==null||serial==Long.MAX_VALUE)return no(Status.OFF);
        if(phase==Step.FINISH&&(nativeCue!=pending||t!=due))return no(Status.NOT_READY);
        busy=true;cue=nativeCue;
        try{
            if(phase==Step.FINISH){pending=null;due=-1;}
            var r=policy.dispatch(++serial,t,phase);
            if(r.status()==Status.AIMING){pending=nativeCue;due=t+CAST;}
            if(r.status()==Status.LAID&&r.line()!=null){
                try{if(current(view,t,Step.FINISH))PrivateIceMarker.emit(world,mage,view.room,PrivateIceMarker.silk(r.line().ends().a(),r.line().ends().b()),t);}
                catch(RuntimeException|LinkageError ignored){/* presentation alone is not gameplay authority */}
            }
            if(r.status()==Status.UNKNOWN||r.status()==Status.OFF)revoke();
            return r;
        }catch(RuntimeException|LinkageError error){revoke();return no(Status.UNKNOWN);}
        finally{cue=null;view=null;busy=false;}
    }
    private boolean current(Scope s,int t,Step phase){return live(t)&&s!=null&&s.same(authority.current(server,world,mage,t))
        &&authority.accepted(s,cue,phase,t)&&authority.exclusiveSlowLedger(world,bank,t);}
    private boolean target(PokemonEntity e){
        if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e
            ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    private Movement move(Scope s,int t){
        var m=authority.movement(s,cue,t);
        if(m==null||m.exactCallback!=cue||m.id==null||!m.continuousNativeSweep||m.tick!=t||!target(m.target)
            ||m.before==null||m.after==null||!m.before.valid()||!m.after.valid()||!m.after.equals(v(m.target.method_19538()))
            ||!s.room.contains(m.before)||!s.room.contains(m.after)||!(m.kind==Kind.NORMAL||m.kind==Kind.SUSCEPTIBLE_ELITE))return null;
        return m;
    }
    static class_238 lane(Pair p){
        if(p==null||p.a()==null||p.b()==null||!p.a().valid()||!p.b().valid()||p.a().y()!=p.b().y()
            ||p.a().distance2(p.b())<=1e-12||p.a().distance2(p.b())>25)return null;
        return new class_238(Math.min(p.a().x(),p.b().x())-.5,p.a().y(),Math.min(p.a().z(),p.b().z())-.5,
            Math.max(p.a().x(),p.b().x())+.5,p.a().y()+.10,Math.max(p.a().z(),p.b().z())+.5);
    }
    private boolean loads(class_238 b,NativeLitwickWicklight.Room r){
        if(!r.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!r.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();
        for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)
            for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
        return true;
    }
    private boolean clear(class_238 b,NativeLitwickWicklight.Room r){
        if(!loads(b,r)||world.method_20812(mage,b).iterator().hasNext())return false;
        // Reject fluid anywhere in conservative enclosing box; do not include dynamic living collision in an otherwise virtual line.
        for(int x=(int)Math.floor(b.field_1323);x<=(int)Math.floor(b.field_1320);x++)for(int y=(int)Math.floor(b.field_1322);y<=(int)Math.floor(b.field_1325);y++)
            for(int z=(int)Math.floor(b.field_1321);z<=(int)Math.floor(b.field_1324);z++)if(!world.method_8320(new class_2338(x,y,z)).method_26227().method_15769())return false;
        return true;
    }
    private boolean ray(V a,V b,NativeLitwickWicklight.Room r){
        if(a.distance2(b)>81)return false;
        var box=new class_238(Math.min(a.x(),b.x()),Math.min(a.y(),b.y()),Math.min(a.z(),b.z()),Math.max(a.x(),b.x()),Math.max(a.y(),b.y()),Math.max(a.z(),b.z()));
        return loads(box,r)&&world.method_17742(new class_3959(mc(a),mc(b),class_3959.class_3960.field_17558,
            class_3959.class_242.field_1348,mage)).method_17783()==class_239.class_240.field_1333;
    }
    private Step phase;
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            phase=step;
            if(!busy||!live(t)||!mage.method_5667().equals(owner))return null;
            var s=authority.current(server,world,mage,t);if(!NativeSnomSilkLine.this.current(s,t,step))return null;
            var o=eligibility.observe(world,mage,t,s.snom);
            if(o.role()!=PlayerClass.MAGE||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F023".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session)return null;
            var eye=v(mage.method_33571());if(!s.room.contains(eye))return null;
            Pair pair=step==Step.AIM?authority.anchors(s,cue,t):null;
            var m=step==Step.CROSS?move(s,t):null;
            if(step==Step.CROSS&&m==null)return null;view=s;
            Motion motion=m==null?null:new Motion(m.id,cue,m.target.method_5667(),m.target,s.room.generation(),m.kind,m.before,m.after,
                m.target.method_17681()/2,m.target.method_17682(),t,true,true);
            return new Frame(new Mage(o.ownership(),PlayerClass.MAGE,s.affinity,s.snom,s.bond,s.profile,s.life,s.room.generation(),eye,true),pair,motion);
        }
        public Geometry validateGeometry(Mage m,Pair p,int t){
            if(!NativeSnomSilkLine.this.current(view,t,phase)||m==null||m.room()!=view.room.generation()||!m.eye().equals(v(mage.method_33571())))return null;
            var b=lane(p);if(b==null||!clear(b,view.room))return null;
            boolean rays=phase==Step.CROSS||ray(m.eye(),p.a(),view.room)&&ray(m.eye(),p.b(),view.room);
            if(!rays||!NativeSnomSilkLine.this.current(view,t,phase))return null;
            return new Geometry(view.room.collider(),world,m.room(),p,t,true,true,rays,true);
        }
        public Commit slowOnce(Frame f,Plan p){
            int t=f.motion().tick();
            if(!NativeSnomSilkLine.this.current(view,t,Step.CROSS)||p.target()!=f.motion()||validateGeometry(f.mage(),p.line().ends(),t)==null)return Commit.REFUSED;
            var m=move(view,t);if(m==null||m.target!=p.target().entity()||!m.id.equals(p.target().id())||!m.before.equals(p.target().from())||!m.after.equals(p.target().to())
                ||m.kind!=p.target().kind()||m.target.method_17681()/2!=p.target().radius()||m.target.method_17682()!=p.target().height())return Commit.REFUSED;
            var a=m.target.method_5996(class_5134.field_23719);if(a==null)return Commit.REFUSED;
            var id=new NativeF023SlowLeaseBank.Target(world,m.target,m.target.method_5667(),view.room.generation(),a,true);
            var r=bank.apply(id,p.slowPercent(),p.duration(),t);
            if(r==NativeF023SlowLeaseBank.Result.APPLIED)return Commit.APPLIED;
            if(r==NativeF023SlowLeaseBank.Result.UNKNOWN||r==NativeF023SlowLeaseBank.Result.OFF)throw new IllegalStateException("F023 shared native lease unknown");
            return Commit.REFUSED;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;cue=null;view=null;}}
}
