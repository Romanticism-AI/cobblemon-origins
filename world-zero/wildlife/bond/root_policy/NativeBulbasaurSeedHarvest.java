package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_2338;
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
import static origins.partybond.root.BulbasaurSeedHarvest.*;

/** OFF F036 native Seed Shot and bounded non-Overgrow Harvest; refuse unresolved atomic multi-mark cases before native writes. */
final class NativeBulbasaurSeedHarvest {
    static final double HARVEST_RADIUS=3.5;
    enum Element { GRASS }
    enum Eligible { CONTROLLED_HOSTILE,NOT_ELIGIBLE,UNKNOWN }
    record Scope(Object session,Object life,Object profile,Object bond,UUID bulbasaur,NativeLitwickWicklight.Room room,Affinity affinity){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&bulbasaur!=null&&!bulbasaur.equals(new UUID(0,0))
            &&room!=null&&room.generation()!=null&&room.collider()!=null&&(affinity==Affinity.GRASS||affinity==Affinity.POISON);}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&bulbasaur.equals(s.bulbasaur)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity;}
    }
    record Action(UUID id,Object operation,Skill skill,Element element,Object independentElementClassifier,int milliB,PokemonEntity direct,V point,
                  boolean exactExclusiveCast){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&operation==a.operation&&skill==a.skill&&element==a.element
            &&independentElementClassifier!=null&&independentElementClassifier==a.independentElementClassifier&&milliB==a.milliB
            &&direct==a.direct&&java.util.Objects.equals(point,a.point)&&exactExclusiveCast&&a.exactExclusiveCast;}
    }
    record Permit(UUID id,Object independentOperation,Action cast,PokemonEntity target,class_1282 source,float amount,boolean ownSeed,int tick,
                  boolean exclusive,boolean suppressForeignDamageProcs){
        boolean valid(Action a,PokemonEntity e,class_1282 src,float value,boolean own,int t){
            return id!=null&&!id.equals(new UUID(0,0))&&independentOperation!=null&&independentOperation!=a.operation&&cast==a&&target==e
                &&source==src&&amount==value&&ownSeed==own&&tick==t&&exclusive&&suppressForeignDamageProcs;
        }
    }
    record Receipt(Object independentObserver,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,boolean exactElement,boolean foreignOrRecursiveProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 mage,int tick);
        /** Exact accepted native logical Grass cast and trusted canonical B; HARVEST point resolved by server, not raw client coordinates. */
        Action action(Scope scope,Object cue,Step step,Skill skill,int tick);
        boolean accepted(Scope scope,Action action,Object cue,Step step,int tick);
        /** Independently complete controlled encounter hostile classification, never infer from species or world chunk. */
        Eligible eligible(Scope scope,PokemonEntity entity,int tick);
        Permit reserve(Scope scope,Action cast,PokemonEntity target,class_1282 source,float amount,boolean ownSeed,int tick);
        boolean stillReserved(Permit permit,int tick);
        Receipt settled(Scope scope,Permit permit,boolean accepted,NativeWildDamageEvidence.Evidence field,int tick);
    }
    private record Pending(Object cue,Scope scope,Action action,Skill skill,int due,Object connection){}
    private record Prepared(Choice choice,PokemonEntity target,class_1282 source,float amount,Permit permit){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final BulbasaurSeedHarvest policy;
    private final Object rayIdentity=new Object();private final IdentityHashMap<Object,Boolean> castOps=new IdentityHashMap<>(),pulseOps=new IdentityHashMap<>();
    private final HashSet<UUID> pulseIds=new HashSet<>();
    private Object cue,connection;private Scope view;private Action action;private Skill selected;private Step step;private Pending pending;
    private long serial;private boolean busy,retired,blockedOvergrow;
    private NativeBulbasaurSeedHarvest(MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility e,Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;mage=m;eligibility=e;authority=a;policy=BulbasaurSeedHarvest.candidateOnly(s!=null,roots,s,m==null?null:m.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeBulbasaurSeedHarvest candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 m,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeBulbasaurSeedHarvest(null,null,null,null,null,null,null);
        if(s==null||w==null||m==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||m.method_37908()!=w)
            throw new IOException("missing exact private F036 native scope");
        return new NativeBulbasaurSeedHarvest(s,w,m,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world
        &&mage.method_5805()&&!mage.method_31481()&&mage.field_13987!=null&&mage.field_13987.method_32311()==mage
        &&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private static Result no(State s){return new Result(s,0,0,0,false);}
    static Element element(Skill s){return s==null?null:Element.GRASS;}
    static int nominalMilli(int b,Skill skill,boolean ownSeed){
        if(b<=0||b>1_000_000||skill==null||skill==Skill.SEED_SHOT&&ownSeed)return 0;
        return (int)((long)b*(skill==Skill.SEED_SHOT?90:ownSeed?135:80)/100);
    }
    static float nominal(int b,Skill skill,boolean ownSeed){double exact=(double)nominalMilli(b,skill,ownSeed)/1000;float x=(float)exact;return x>exact?Math.nextDown(x):x;}
    /** Sequential stock native damage cannot pre-prove two effective mark hits for same-cast Overgrow. */
    static boolean unresolvedOvergrow(boolean available,long markedCandidates){return available&&markedCandidates>=2;}

    static V nearest(V center,Body body){
        if(center==null||body==null||!center.valid()||!body.min().valid()||!body.max().valid())return null;
        var a=body.min();var b=body.max();if(a.x()>=b.x()||a.y()>=b.y()||a.z()>=b.z())return null;
        return new V(Math.max(a.x(),Math.min(b.x(),center.x())),Math.max(a.y(),Math.min(b.y(),center.y())),Math.max(a.z(),Math.min(b.z(),center.z())));
    }
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private static class_243 mc(V p){return new class_243(p.x(),p.y(),p.z());}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||mage.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,mage,t));}
    private boolean validAction(Scope s,Action a,int t){
        return a!=null&&a.id!=null&&!a.id.equals(new UUID(0,0))&&a.operation==cue&&a.skill==selected&&a.element==element(selected)
            &&a.independentElementClassifier!=null&&a.independentElementClassifier!=cue&&a.independentElementClassifier!=a.direct&&a.exactExclusiveCast
            &&a.milliB>0&&a.milliB<=1_000_000&&authority.accepted(s,a,cue,step,t)
            &&(selected==Skill.HARVEST?a.direct==null&&a.point!=null&&a.point.valid():a.direct!=null&&a.point==null);
    }
    private boolean unowned(PokemonEntity e){
        if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e
            ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    Result cast(Object input,int t,Step phase,Skill skill){
        if(!live(t)||busy||input==null||phase==null||skill==null||serial==Long.MAX_VALUE)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(phase==Step.FINISH&&(pending==null||pending.cue!=input||pending.due!=t||pending.skill!=skill))return no(State.NOT_READY);
        if(phase==Step.AIM&&pending!=null)return no(State.NOT_READY);
        busy=true;cue=input;selected=skill;step=phase;connection=mage.field_13987;blockedOvergrow=false;
        try{
            var r=policy.action(++serial,t,phase,skill);
            if(phase==Step.FINISH)pending=null;
            if(r.state()==State.WINDUP)pending=new Pending(cue,view,action,selected,t+skill.cast,connection);
            if(r.state()==State.OFF||r.state()==State.UNKNOWN)revoke();
            if(blockedOvergrow&&r.state()==State.STALE)return new Result(State.BLOCKED_OVERGROW,r.marks(),0,0,false);
            return r;
        }catch(RuntimeException|LinkageError error){revoke();return no(State.UNKNOWN);}
        finally{busy=false;cue=null;connection=null;view=null;action=null;selected=null;step=null;}
    }
    int due(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    private boolean loaded(class_238 b,NativeLitwickWicklight.Room room){
        if(!room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();
        for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)
            for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return false;
        return true;
    }
    private boolean ray(V from,V to,NativeLitwickWicklight.Room room){
        if(from==null||to==null||!from.valid()||!to.valid())return false;
        var box=new class_238(Math.min(from.x(),to.x()),Math.min(from.y(),to.y()),Math.min(from.z(),to.z()),
            Math.max(from.x(),to.x()),Math.max(from.y(),to.y()),Math.max(from.z(),to.z()));
        return loaded(box,room)&&(from.distance2(to)<=1e-12||world.method_17742(new class_3959(mc(from),mc(to),class_3959.class_3960.field_17558,
            class_3959.class_242.field_1348,mage)).method_17783()==class_239.class_240.field_1333);
    }
    private Rival direct(Scope s,PokemonEntity e,V eye,int t){
        if(!unowned(e)||authority.eligible(s,e,t)!=Eligible.CONTROLLED_HOSTILE)return null;
        var b=body(e);var d=v(mage.method_5828(1));var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),12);
        if(p==null||!ray(eye,p,s.room))return null;
        double n=Math.sqrt(eye.distance2(p));var corridor=new class_238(Math.min(eye.x(),p.x())-.001,Math.min(eye.y(),p.y())-.001,Math.min(eye.z(),p.z())-.001,
            Math.max(eye.x(),p.x())+.001,Math.max(eye.y(),p.y())+.001,Math.max(eye.z(),p.z())+.001);
        for(var other:world.method_8333(mage,corridor,x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var box=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(box.field_1323,box.field_1322,box.field_1321),
                new V(box.field_1320,box.field_1325,box.field_1324),n))return null;
        }
        if(!scope(s,t)||!eye.equals(v(mage.method_33571()))||!d.equals(v(mage.method_5828(1)))||!b.equals(body(e)))return null;
        return new Rival(e.method_5667(),e,s.room.generation(),p,true,true,true,true);
    }
    private boolean centerValid(Scope s,V point,V eye){
        var small=new class_238(point.x()-.08,point.y(),point.z()-.08,point.x()+.08,point.y()+.16,point.z()+.08);
        return eye.distance2(point)<=100&&ray(eye,point,s.room)&&loaded(small,s.room)&&!world.method_20812(mage,small).iterator().hasNext()
            &&world.method_8320(class_2338.method_49637(point.x(),point.y(),point.z())).method_26227().method_15769();
    }
    private Rival areaRival(Scope s,PokemonEntity e,V center,int t){
        if(!unowned(e)||authority.eligible(s,e,t)!=Eligible.CONTROLLED_HOSTILE)return null;
        var p=nearest(center,body(e));if(p==null||center.distance2(p)>HARVEST_RADIUS*HARVEST_RADIUS||!ray(center,p,s.room))return null;
        return new Rival(e.method_5667(),e,s.room.generation(),p,true,true,true,true);
    }
    private List<Rival> survey(Scope s,V center,int t){
        double r=HARVEST_RADIUS;var area=new class_238(center.x()-r,center.y()-r,center.z()-r,center.x()+r,center.y()+r,center.z()+r);
        if(!loaded(area,s.room))return null;
        var found=new TreeMap<UUID,Rival>();var identities=new IdentityHashMap<Object,Boolean>();
        for(var object:world.method_8333(mage,area,x->x instanceof PokemonEntity)){
            var e=(PokemonEntity)object;if(!unowned(e))continue;
            var contact=nearest(center,body(e));if(contact==null||center.distance2(contact)>r*r||!ray(center,contact,s.room))continue;
            var classification=authority.eligible(s,e,t);
            if(classification==null||classification==Eligible.UNKNOWN)return null;
            if(classification==Eligible.NOT_ELIGIBLE)continue;
            var candidate=new Rival(e.method_5667(),e,s.room.generation(),contact,true,true,true,true);
            if(found.putIfAbsent(candidate.id(),candidate)!=null||identities.put(e,Boolean.TRUE)!=null||found.size()>128)return null;
        }
        return scope(s,t)?List.copyOf(found.values()):null;
    }
    private Wave wave(Scope s,Action a,Mage priest,int t){
        if(!scope(s,t)||!validAction(s,a,t))return null;var eye=v(mage.method_33571());if(!eye.equals(priest.eye())||!s.room.contains(eye))return null;
        if(selected!=Skill.HARVEST){var direct=direct(s,a.direct,eye,t);return direct==null?null:new Wave(priest,null,direct,rayIdentity,true,true,List.of());}
        if(!centerValid(s,a.point,eye))return null;
        var list=step==Step.FINISH?survey(s,a.point,t):List.<Rival>of();
        return list==null?null:new Wave(priest,a.point,null,rayIdentity,true,true,list);
    }
    static boolean receipt(Receipt r,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field){
        return r!=null&&p!=null&&field!=null&&r.independentObserver!=null&&r.independentObserver!=p.independentOperation
            &&r.independentObserver!=p.cast.independentElementClassifier&&r.permit==p&&r.source==p.source&&r.target==p.target
            &&r.tick==p.tick&&r.amount==p.amount&&r.accepted==accepted&&r.field==field&&r.exactElement&&!r.foreignOrRecursiveProc&&!field.captureWeakeningProven();
    }
    private final class HostImpl implements Host{
        public Wave current(UUID owner,int t,Step phase,Skill skill){
            if(!busy||phase!=step||skill!=selected||!mage.method_5667().equals(owner))return null;
            var s=authority.current(server,world,mage,t);if(!scope(s,t))return null;
            var a=authority.action(s,cue,step,selected,t);if(!validAction(s,a,t))return null;
            if(step==Step.FINISH&&(pending==null||pending.connection!=connection||!pending.scope.same(s)||!pending.action.same(a)))return null;
            var o=eligibility.observe(world,mage,t,s.bulbasaur);
            if(o.role()!=PlayerClass.MAGE||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F036".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session)return null;
            view=s;action=a;return wave(s,a,new Mage(o.ownership(),PlayerClass.MAGE,s.affinity,s.bulbasaur,s.bond,s.life,s.profile,s.room.generation(),v(mage.method_33571())),t);
        }
        public Settlement settleOnce(Wave exact,Plan plan){
            var s=view;var a=action;int t=exact.mage().root().tick();
            if(plan==null||a==null||!scope(s,t)||step!=Step.FINISH||selected!=plan.skill()||!validAction(s,a,t)||castOps.containsKey(a.operation)||castOps.size()>=65536)
                return new Settlement(false,Set.of(),false);
            var now=wave(s,a,exact.mage(),t);
            if(now==null||!now.equals(exact)||!a.same(authority.action(s,cue,step,selected,t))||plan.eligible().size()>(selected==Skill.HARVEST?128:1))
                return new Settlement(false,Set.of(),false);
            // Exact complete initial target set from native geometry, not an authority-provided shortlist.
            var planned=plan.eligible().stream().map(Choice::rival).toList();
            if(!(selected==Skill.HARVEST?planned.equals(now.area()):planned.equals(List.of(now.first()))))return new Settlement(false,Set.of(),false);
            // Never grant Overgrow on candidate count or emit a second bonus damage event.
            if(selected==Skill.HARVEST&&unresolvedOvergrow(plan.overgrowAvailable(),plan.eligible().stream().filter(Choice::ownSeed).count())){
                blockedOvergrow=true;return new Settlement(false,Set.of(),false);
            }
            castOps.put(a.operation,Boolean.TRUE);var pre=new ArrayList<Prepared>();
            for(var choice:plan.eligible()){
                if(!(choice.rival().actor() instanceof PokemonEntity e))return new Settlement(false,Set.of(),false);
                var src=mage.method_48923().method_48802(mage);
                if(src.method_5526()!=mage||src.method_5529()!=mage||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                    ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)
                    ||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return new Settlement(false,Set.of(),false);
                float amount=nominal(a.milliB,selected,choice.ownSeed());if(amount<=0)return new Settlement(false,Set.of(),false);
                var permit=authority.reserve(s,a,e,src,amount,choice.ownSeed(),t);
                if(permit==null||!permit.valid(a,e,src,amount,choice.ownSeed(),t)||pulseIds.size()>=65536||pulseIds.contains(permit.id)
                    ||pulseOps.containsKey(permit.independentOperation)||!authority.stillReserved(permit,t))return new Settlement(false,Set.of(),false);
                pulseIds.add(permit.id);pulseOps.put(permit.independentOperation,Boolean.TRUE);pre.add(new Prepared(choice,e,src,amount,permit));
            }
            var last=wave(s,a,exact.mage(),t);if(last==null||!last.equals(exact))return new Settlement(false,Set.of(),false);
            var hits=new HashSet<UUID>();int issued=0;
            for(var item:pre){
                var rival=selected==Skill.HARVEST?areaRival(s,item.target,a.point,t):direct(s,item.target,v(mage.method_33571()),t);
                if(rival==null||!rival.equals(item.choice.rival())||!scope(s,t)||!a.same(authority.action(s,cue,step,selected,t))
                    ||!authority.stillReserved(item.permit,t)){
                    if(issued==0)return new Settlement(false,Set.of(),false);
                    revoke();throw new IllegalStateException("F036 target mutated after partial native cast; no retry");
                }
                var b=NativeWildDamageEvidence.observe(world,item.target,t,true);
                var actualBox=body(item.target);var raw=selected==Skill.HARVEST?nearest(a.point,actualBox):
                    NativeVanilliteIceBeam.contact(v(mage.method_33571()),v(mage.method_5828(1)),actualBox.min(),actualBox.max(),12);
                if(b==null||raw==null||!raw.equals(item.choice.rival().contact())){if(issued==0)return new Settlement(false,Set.of(),false);revoke();throw new IllegalStateException("F036 field proof missing after partial cast");}
                issued++;
                boolean did=item.target.method_5643(item.source,item.amount);
                var after=NativeWildDamageEvidence.observe(world,item.target,t,false);var field=NativeWildDamageEvidence.settle(b,after);
                var receipt=field==null?null:authority.settled(s,item.permit,did,field,t);
                if(field==null||!receipt(receipt,item.permit,did,field)||!scope(s,t)){revoke();throw new IllegalStateException("F036 foreign/partial field receipt");}
                if(!did&&b.worldHealth()==after.worldHealth()&&b.worldAbsorption()==after.worldAbsorption())continue;
                if(!NativeRattataSuckerPunch.confirmed(did,b.worldHealth(),b.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),item.amount)){
                    revoke();throw new IllegalStateException("F036 ambiguous partial native damage");
                }
                hits.add(item.target.method_5667());
            }
            // Only successful proven native hits generate/consume private owner Seeds.
            try{
                if(selected==Skill.HARVEST){for(int i=0;i<16;i++){double a0=i*Math.PI/8;
                    world.method_14166(mage,class_2398.field_11211,false,a.point.x()+HARVEST_RADIUS*Math.cos(a0),a.point.y()+.1,a.point.z()+HARVEST_RADIUS*Math.sin(a0),1,0,0,0,0);}}
                else if(!hits.isEmpty()){var p=exact.first().contact();world.method_14166(mage,class_2398.field_11211,false,p.x(),p.y()+.15,p.z(),1,0,0,0,0);}
            }catch(RuntimeException|LinkageError ignored){}
            return new Settlement(true,Set.copyOf(hits),false);
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;cue=null;view=null;action=null;}}
}
