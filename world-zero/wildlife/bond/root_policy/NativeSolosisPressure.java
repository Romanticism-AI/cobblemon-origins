package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F058 actual own Pressure and four native field attacks; no Soft Shell/Gel Boundary mount. */
final class NativeSolosisPressure{
    enum Skill{PSYSHOCK(5,80,13,SolosisPressureCooldownLedger.Lane.PSYSHOCK),SPLIT(6,160,12,SolosisPressureCooldownLedger.Lane.SPLIT),VISCOUS(4,200,3,SolosisPressureCooldownLedger.Lane.VISCOUS),COLLAPSE(9,300,12,SolosisPressureCooldownLedger.Lane.COLLAPSE);
        final int cast,cd,range;final SolosisPressureCooldownLedger.Lane lane;Skill(int c,int d,int r,SolosisPressureCooldownLedger.Lane l){cast=c;cd=d;range=r;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int hits,int marks,int consumed){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean psychic){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&psychic;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}}
    record Action(UUID id,Object cue,Skill k,V point,PokemonEntity target,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&Objects.equals(point,a.point)&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit p,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,
                   Control control,boolean psychic,boolean noProc){}
    record Plan(V center,List<Contact> hits,List<Contact> spread,List<SolosisPressureBook.Mark> owned){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean exclusiveBank(class_3218 w,NativeF023SlowLeaseBank bank,int t);
        boolean exclusivePressure(Scope s,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final SolosisPressureCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;
    private Pending pending;private Scope markScope;private Object connection,markConnection;private int lastObserved=-1;private final SolosisPressureBook marks=new SolosisPressureBook();private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>();
    private NativeSolosisPressure(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SolosisPressureCooldownLedger l,NativeF023SlowLeaseBank b){
        server=s;world=w;mage=p;eligibility=e;authority=a;ledger=l;bank=b;}
    static NativeSolosisPressure candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SolosisPressureCooldownLedger l,UUID worldId,
        NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeSolosisPressure(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!a.exclusiveBank(w,bank,s.method_3780())||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F058 native combat custody");
        return new NativeSolosisPressure(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world&&mage.method_5805()&&!mage.method_31481()
        &&mage.field_13987!=null&&mage.field_13987.method_32311()==mage&&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||mage.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,mage,t))&&authority.exclusiveBank(world,bank,t)&&authority.exclusivePressure(s,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,mage,t,s.root);return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F058".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private void clearMarks(){marks.clear();markScope=null;markConnection=null;}
    private void sync(Scope s,int t){if(markScope==null||!markScope.same(s)||markConnection!=mage.field_13987||lastObserved>=0&&(t<lastObserved||t>lastObserved+1)){clearMarks();markScope=s;markConnection=mage.field_13987;}lastObserved=t;
        marks.purge(t,m->{if(!(m.key().body() instanceof PokemonEntity e)||!wild(e)||!m.key().pokemon().equals(e.getPokemon().getUuid())||!s.room.contains(v(e.method_19538())))return true;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)throw new IllegalStateException("unknown Pressure target");return k==Kind.EXCLUDED;});}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clearMarks();pending=null;return false;}
        busy=true;connection=mage.field_13987;try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t)){clearMarks();pending=null;return false;}sync(s,t);return true;}
        catch(RuntimeException|LinkageError e){clearMarks();pending=null;return false;}finally{busy=false;connection=null;}}
    private static SolosisPressureBook.Key key(Contact c){return new SolosisPressureBook.Key(c.entity,c.pokemon,c.e);}
    private SolosisPressureBook.Mark mark(Contact c){return marks.read(key(c));}
    private boolean alias(Contact c){return marks.alias(key(c));}
    private boolean add(Contact c,int t){return marks.grant(key(c),t);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int percent(Skill k,int charge){return k==null||charge<0||charge>2?0:k==Skill.PSYSHOCK?100:k==Skill.SPLIT?70:k==Skill.VISCOUS?55:95+35*charge;}
    static int slow(Kind k){return k==Kind.NORMAL?25:k==Kind.ELITE?10:0;}
    static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,mage))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(Scope s,PokemonEntity e,int t,int range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(mage.method_33571());var d=v(mage.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(mage,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
    private List<Contact> area(Scope s,V center,V sightOrigin,double radius,PokemonEntity exclude,int t){
        var bounds=box(center,center,radius);if(!loaded(s,bounds))return null;var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(mage,bounds,e->e instanceof PokemonEntity)){var e=(PokemonEntity)any;if(e==exclude||!wild(e))continue;var p=NativeBeldumPolarity.nearest(center,body(e));
            if(p==null||center.distance2(p)>radius*radius||!ray(s,sightOrigin,p))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;
            var c=new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);if(alias(c)||!ids.add(c.entity)||!mons.add(c.pokemon)||list.size()>=128)return null;list.add(c);}
        list.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(list):null;
    }
    private Plan survey(Scope s,Action a,int t){
        var eye=v(mage.method_33571());List<Contact> hits,spread=List.of();V center;
        if(a.k==Skill.PSYSHOCK||a.k==Skill.SPLIT){var c=direct(s,a.target,t,a.k.range);if(c==null||alias(c))return null;hits=List.of(c);center=c.at;
            var m=mark(c);if(a.k==Skill.SPLIT&&m!=null&&m.count()==2){spread=area(s,center,center,2.5,c.e,t);if(spread==null)return null;}}
        else if(a.k==Skill.VISCOUS){center=v(mage.method_19538());hits=area(s,center,eye,3,null,t);}
        else{center=a.point;if(center==null||!center.valid()||eye.distance2(center)>144||!ray(s,eye,center))return null;hits=area(s,center,center,3,null,t);}
        if(hits==null)return null;var own=new ArrayList<SolosisPressureBook.Mark>();for(var c:hits){var m=mark(c);if(m!=null)own.add(m);}for(var c:spread){var m=mark(c);if(m!=null)own.add(m);}return new Plan(center,hits,spread,List.copyOf(own));
    }
    private record Prepared(Permit p,Contact target,NativeF023SlowLeaseBank.Target slowTarget,int pct){}
    private static Result no(State s){return new Result(s,0,0,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-300)return no(State.OFF);
        if(!advance(t))return no(State.REFUSED);if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED);
        busy=true;connection=mage.field_13987;
        try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);sync(s,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||(k==Skill.COLLAPSE?a.target!=null||a.point==null:k==Skill.VISCOUS?a.target!=null||a.point!=null:a.target==null||a.point!=null)||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return no(State.REFUSED);
            var forward=v(mage.method_5828(1));long now=world.method_8510();var owner=mage.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection);return new Result(State.WINDUP,0,marks.size(),0);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);if((k==Skill.PSYSHOCK||k==Skill.VISCOUS)&&!marks.canGrantAll(target.hits.stream().map(NativeSolosisPressure::key).toList())||k==Skill.SPLIT&&!marks.canGrantAll(target.spread.stream().map(NativeSolosisPressure::key).toList()))return no(State.REFUSED);var pre=new ArrayList<Prepared>();
            for(var c:target.hits){var m=mark(c);int pct=percent(k,m==null?0:m.count());double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                NativeF023SlowLeaseBank.Target control=null;if(k==Skill.VISCOUS&&slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);
                    control=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F058_VISCOUS_LENS,control,slow(c.kind),duration(c.kind),t))return no(State.REFUSED);}
                var src=mage.method_48923().method_48802(mage);if(src.method_5526()!=mage||src.method_5529()!=mage||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c,control,pct));}
            ops.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!target.equals(survey(s,a,t))){revoke();return no(State.UNKNOWN);}
            int consumed=0;if(k==Skill.COLLAPSE){consumed=marks.consume(target.owned,t);if(consumed<0){revoke();return no(State.UNKNOWN);}}
            int hits=0;var hitTargets=new ArrayList<Contact>();var eye=v(mage.method_33571());float yaw=mage.method_36454();
            for(var i:pre){var c=i.target;var e=c.e;
                if(!scope(s,t)||!eye.equals(v(mage.method_33571()))||!forward.equals(v(mage.method_5828(1)))||yaw!=mage.method_36454()||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())
                    ||authority.classify(s,e,t)!=c.kind||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                if(k==Skill.PSYSHOCK||k==Skill.SPLIT){if(!c.equals(direct(s,e,t,k.range))){revoke();return no(State.UNKNOWN);}}
                else{var q=NativeBeldumPolarity.nearest(target.center,body(e));if(!c.at.equals(q)||!ray(s,k==Skill.VISCOUS?eye:target.center,c.at)){revoke();return no(State.UNKNOWN);}}
                float amount=i.p.amount;int pct=i.pct;
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();Control control=Control.NONE;
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                if(!miss&&i.slowTarget!=null){if(after.worldHealth()==0)control=Control.TERMINAL;
                    else{if(!wild(e)||authority.classify(s,e,t)!=c.kind||e.method_5996(class_5134.field_23719)!=i.slowTarget.attribute()){revoke();return no(State.UNKNOWN);}
                        var r=bank.apply(NativeF023SlowLeaseBank.Source.F058_VISCOUS_LENS,i.slowTarget,slow(c.kind),duration(c.kind),t);
                        if(r==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(r==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{revoke();return no(State.UNKNOWN);}}}
                var r=authority.settled(s,i.p,pct,did,field,control,t);
                if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.p!=i.p||r.source!=i.p.source||r.target!=e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did
                    ||r.field!=field||r.control!=control||!r.psychic||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss){hits++;hitTargets.add(c);if(after.worldHealth()==0&&mark(c)!=null&&k!=Skill.SPLIT)marks.remove(key(c));}}
            if(k==Skill.PSYSHOCK||k==Skill.VISCOUS){for(var c:hitTargets)if(wild(c.e)&&!add(c,t)){revoke();return no(State.UNKNOWN);}}
            if(k==Skill.SPLIT&&!hitTargets.isEmpty()){var c=hitTargets.getFirst();var m=mark(c);if(m!=null&&m.count()==2){
                    var spread=area(s,target.center,target.center,2.5,c.e,t);if(spread==null||!spread.equals(target.spread)){revoke();return no(State.UNKNOWN);}
                    if(wild(c.e)){if(!marks.decrement(m,t)){revoke();return no(State.UNKNOWN);}}else marks.remove(key(c));
                    for(var q:spread)if(!add(q,t)){revoke();return no(State.UNKNOWN);}}
                else if(!wild(c.e))marks.remove(key(c));}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,marks.size(),consumed);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;clearMarks();}}
}
