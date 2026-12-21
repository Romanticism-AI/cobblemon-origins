package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import net.minecraft.class_1934;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.SnoruntSnowHollow.*;

/** OFF exact F024 private shelter and native single direct Ice operand writer; no global resistance. */
final class NativeSnoruntSnowHollow {
    record Scope(Object session,Object life,Object profile,Object bond,UUID snorunt,NativeLitwickWicklight.Room room,boolean ice){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&snorunt!=null&&!snorunt.equals(new UUID(0,0))
            &&room!=null&&room.generation()!=null&&room.collider()!=null&&ice;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&snorunt.equals(s.snorunt)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}
    }
    record IceImpact(UUID id,Object operation,class_1282 damage,PokemonEntity attacker,Object room,int tick,boolean exactDirectIce,boolean exclusiveOperand){
        boolean same(IceImpact p){return p!=null&&id!=null&&id.equals(p.id)&&operation==p.operation&&damage==p.damage&&attacker==p.attacker
            &&room==p.room&&tick==p.tick&&exactDirectIce&&p.exactDirectIce&&exclusiveOperand&&p.exclusiveOperand;}
    }
    interface Authority {
        Scope current(MinecraftServer s,class_3218 w,class_3222 mage,int tick);
        boolean accepted(Scope scope,Object cue,Step step,int tick);
        V destination(Scope scope,Object cue,int tick);
        /** Independent original native damage classifier certifies Ice, controlled hostile, exact post-armor/effects operand and exclusive arbitration. Never infer Ice from species. */
        IceImpact impact(Scope scope,class_1282 source,int tick);
        /** Same original operation normal-return/pairing witness independently observed. */
        boolean settled(Scope scope,IceImpact exact,int tick);
    }
    private record Debit(Scope scope,IceImpact hit,float hp,float abs,float reduced){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;
    private final NativeRootBondEligibility eligibility;private final SnoruntSnowHollow policy;private final Authority authority;
    private Object cue,waiting;private int due=-1;private long serial;private boolean busy,retired;
    private Scope view;private Step phase;private class_1282 source;private float stock,replacement;private IceImpact impact;private Debit debit;
    private NativeSnoruntSnowHollow(MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility e,Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;mage=m;eligibility=e;authority=a;policy=SnoruntSnowHollow.candidateOnly(s!=null,roots,s,m==null?null:m.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeSnoruntSnowHollow candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeSnoruntSnowHollow(null,null,null,null,null,null,null);
        if(s==null||w==null||m==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||m.method_37908()!=w)
            throw new IOException("missing private F024 native scope");
        return new NativeSnoruntSnowHollow(s,w,m,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world
        &&mage.method_5805()&&!mage.method_31481()&&mage.field_13987!=null&&mage.field_13987.method_32311()==mage
        &&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private static V v(class_243 q){return new V(q.field_1352,q.field_1351,q.field_1350);}
    private static Result no(Status s){return new Result(s,null,0);}
    Result cast(Object op,int t,Step step){
        if(!live(t)||busy||op==null||serial==Long.MAX_VALUE||step==Step.HIT||step==null)return no(Status.OFF);
        if(step==Step.FINISH&&(op!=waiting||t!=due))return no(Status.NOT_READY);
        busy=true;cue=op;
        try{
            if(step==Step.FINISH){waiting=null;due=-1;}
            var r=policy.update(++serial,t,step);if(r.state()==Status.AIMING){waiting=op;due=t+CAST;}
            if(r.state()==Status.PLACED&&r.shelter()!=null){
                try{if(current(view,t,Step.FINISH))PrivateIceMarker.emit(world,mage,view.room,PrivateIceMarker.hollow(r.shelter().center()),t);}
                catch(RuntimeException|LinkageError ignored){/* presentation alone is not gameplay authority */}
            }
            if(r.state()==Status.OFF||r.state()==Status.UNKNOWN)revoke();return r;
        }catch(RuntimeException|LinkageError unknown){revoke();return no(Status.UNKNOWN);}
        finally{busy=false;cue=null;view=null;}
    }
    private boolean current(Scope s,int t,Step step){
        return live(t)&&s!=null&&s.same(authority.current(server,world,mage,t))&&(step==Step.HIT||authority.accepted(s,cue,step,t));
    }
    private boolean validHit(Scope s,IceImpact h,class_1282 src,int t){
        if(s==null||h==null||src==null||h.id==null||h.id.equals(new UUID(0,0))||h.operation==null||h.damage!=src||h.attacker==null
            ||h.room!=s.room.generation()||h.tick!=t||!h.exactDirectIce||!h.exclusiveOperand||src.method_5526()!=h.attacker||src.method_5529()!=h.attacker
            ||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)
            ||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)
            ||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42969))return false;
        var e=h.attacker;var p=e.getPokemon();return e.method_37908()==world&&e.method_5805()&&!e.method_31481()
            &&world.method_14190(e.method_5667())==e&&e.getBattleId()==null&&!e.isBattling()&&!e.isBattleClone()
            &&p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null
            &&p.getStoreCoordinates().get()==null;
    }
    float beforeNativeAbsorption(class_1282 src,float nativeStock,int t){
        if(!live(t)||units(nativeStock)<=0||serial==Long.MAX_VALUE)return nativeStock;
        if(busy||debit!=null){revoke();return nativeStock;}
        busy=true;source=src;stock=nativeStock;replacement=nativeStock;
        try{
            var r=policy.update(++serial,t,Step.HIT);
            if(r.state()==Status.MITIGATED&&debit!=null&&replacement<nativeStock)return replacement;
            if(r.state()==Status.OFF||r.state()==Status.UNKNOWN||debit!=null)revoke();
            return nativeStock;
        }catch(RuntimeException|LinkageError uncertain){revoke();return nativeStock;}
        finally{busy=false;source=null;view=null;impact=null;}
    }
    void afterNativeDamage(class_1282 src,int t){
        var d=debit;if(d==null)return;debit=null;
        if(busy||!live(t)||d.hit.damage!=src||d.hit.tick!=t||!d.scope.same(authority.current(server,world,mage,t))
            ||!authority.settled(d.scope,d.hit,t)||!NativeDamageReadback.bounded(d.hp,d.abs,mage.method_6032(),mage.method_6067(),d.reduced))revoke();
    }
    static int units(float hit){return Float.isFinite(hit)&&hit>=0&&hit<=2048?(int)Math.floor((double)hit*65536):-1;}
    static float reduction(float stock,int units){
        if(units(stock)<=0||units<=0||units>units(stock))return stock;
        double requested=(double)units/65536;
        float out=(float)((double)stock-requested);
        if((double)stock-out>requested)out=Math.nextUp(out);
        return out>0&&out<stock?out:stock;
    }
    private Geometry geometry(Mage m,V c,int t){
        if(!current(view,t,phase)||m==null||c==null||!c.valid()||!m.eye().equals(v(mage.method_33571())))return null;
        var room=view.room;double r=2.5;
        if(!room.contains(new V(c.x()-r,c.y()-r,c.z()-r))||!room.contains(new V(c.x()+r,c.y()+r,c.z()+r)))return null;
        var border=world.method_8621();
        for(double x:new double[]{c.x()-r,c.x()+r})for(double z:new double[]{c.z()-r,c.z()+r})if(!border.method_35317(x,z))return null;
        for(int x=(int)Math.floor(c.x()-r)>>4;x<=((int)Math.floor(c.x()+r)>>4);x++)for(int z=(int)Math.floor(c.z()-r)>>4;z<=((int)Math.floor(c.z()+r)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return null;
        if(world.method_20812(mage,new class_238(c.x()-.08,c.y(),c.z()-.08,c.x()+.08,c.y()+.16,c.z()+.08)).iterator().hasNext()
            ||!world.method_8320(class_2338.method_49637(c.x(),c.y(),c.z())).method_26227().method_15769())return null;
        if(phase!=Step.HIT){
            for(int x=(int)Math.floor(Math.min(m.eye().x(),c.x()))>>4;x<=((int)Math.floor(Math.max(m.eye().x(),c.x()))>>4);x++)
                for(int z=(int)Math.floor(Math.min(m.eye().z(),c.z()))>>4;z<=((int)Math.floor(Math.max(m.eye().z(),c.z()))>>4);z++)
                    if(world.method_14178().method_21730(x,z)==null)return null;
        }
        boolean sight=phase==Step.HIT||m.eye().distance2(c)<=81&&world.method_17742(new class_3959(new class_243(m.eye().x(),m.eye().y(),m.eye().z()),
            new class_243(c.x(),c.y(),c.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,mage)).method_17783()==class_239.class_240.field_1333;
        return sight&&current(view,t,phase)?new Geometry(room.collider(),world,room.generation(),c,t,true,true,sight):null;
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            phase=step;if(!busy||!live(t)||!mage.method_5667().equals(owner))return null;
            var s=authority.current(server,world,mage,t);if(!NativeSnoruntSnowHollow.this.current(s,t,step))return null;
            var o=eligibility.observe(world,mage,t,s.snorunt);
            if(o.role()!=PlayerClass.MAGE||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F024".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session)return null;
            var eye=v(mage.method_33571());var feet=v(mage.method_19538());if(!s.room.contains(eye)||!s.room.contains(feet))return null;
            view=s;Impact h=null;
            if(step==Step.HIT){
                impact=authority.impact(s,source,t);if(!validHit(s,impact,source,t))return null;
                h=new Impact(impact.id,impact.operation,impact.attacker,impact.attacker.method_5667(),mage,s.room.generation(),t,
                    Damage.ICE_DIRECT_PVE,true,units(stock));
            }
            return new Frame(new Mage(o.ownership(),PlayerClass.MAGE,true,s.snorunt,s.bond,s.profile,s.life,s.room.generation(),feet,eye,true,true),
                step==Step.AIM?authority.destination(s,cue,t):null,h);
        }
        public Geometry shelterGeometry(Mage current,V exactCenter,int t){return geometry(current,exactCenter,t);}
        public Commit exactReductionOnce(Plan p){
            if(p==null||p.hit()==null||impact==null||debit!=null||!NativeSnoruntSnowHollow.this.current(view,p.hit().tick(),Step.HIT)
                ||p.hit().action()!=impact.operation||p.hit().attacker()!=impact.attacker||p.hit().units()!=units(stock)
                ||p.prevented()!=p.hit().units()/10||p.remaining()!=p.hit().units()-p.prevented()
                ||geometry(p.frame().mage(),p.shelter().center(),p.hit().tick())==null)return Commit.REFUSED;
            var next=authority.impact(view,source,p.hit().tick());
            if(!impact.same(next)||!validHit(view,next,source,p.hit().tick()))return Commit.REFUSED;
            float hp=mage.method_6032(),abs=mage.method_6067(),reduced=reduction(stock,p.prevented());
            if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||reduced>=stock)return Commit.REFUSED;
            debit=new Debit(view,next,hp,abs,reduced);replacement=reduced;return Commit.APPLIED;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();waiting=null;cue=null;view=null;debit=null;}}
}
