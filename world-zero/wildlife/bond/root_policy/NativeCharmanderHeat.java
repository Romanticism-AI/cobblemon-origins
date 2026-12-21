package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F065 Blaze Heat, direct Fire casts and exact no-bypass Ember pulses. */
final class NativeCharmanderHeat{
    enum Element{FIRE}
    enum Skill{EMBER(5,80,14,CharmanderHeatCooldownLedger.Lane.EMBER),FIRELINE(7,160,8,CharmanderHeatCooldownLedger.Lane.FIRELINE),VENT(4,180,4,CharmanderHeatCooldownLedger.Lane.VENT),TAILFLARE(11,300,10,CharmanderHeatCooldownLedger.Lane.TAILFLARE);
        final int cast,cd,range;final CharmanderHeatCooldownLedger.Lane lane;final Element element=Element.FIRE;
        Skill(int c,int d,int r,CharmanderHeatCooldownLedger.Lane l){cast=c;cd=d;range=r;lane=l;}
        int timing(boolean hot){return cast+(hot&&(this==EMBER||this==FIRELINE)?3:0);}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int hits,int marks,int consumed){}
    record Scope(Object session,Object life,Object profile,Object bond,Object fight,UUID root,NativeLitwickWicklight.Room room,boolean fireCombat){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&fight!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&fireCombat;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&fight==s.fight&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}}
    record Action(UUID id,Object cue,Skill k,PokemonEntity target,V point,boolean hot,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&Objects.equals(point,a.point)&&hot==a.hot&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit p,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,
                   Control control,Element element,boolean noProc){}
    record Plan(V center,List<Contact> hits,DreepyDriftline.Lane line){}
    record Dot(Action action,Contact target,Scope scope,Object connection,int next,int ordinal,int until){
        boolean validTime(){return ordinal>=1&&ordinal<=3&&next>=0&&until>=next&&until-next==(3-ordinal)*20;}
        boolean due(int t){return validTime()&&next==t;}
        Dot following(int t){return due(t)&&ordinal<3&&t<=Integer.MAX_VALUE-20?new Dot(action,target,scope,connection,t+20,ordinal+1,until):null;}}
    record DotPermit(UUID id,Object operation,Dot dot,class_1282 source,float amount,int tick,boolean exclusive){}
    record DotReceipt(Object observer,DotPermit permit,PokemonEntity target,class_1282 source,float amount,int tick,int ordinal,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean periodicFire,boolean noDirectOrRecursiveProc){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean exclusiveBank(class_3218 w,NativeF023SlowLeaseBank bank,int t);
        boolean completeHeatPolicy(Scope s,int t); // exact accepted FIRE formula, no alternate relic, current uninterrupted combat
        boolean exactDotFixture(Scope s,String digest,int t);
        boolean dotAccepted(Scope s,Dot dot,int t);
        DotPermit reserveDot(Scope s,Dot d,class_1282 source,float amount,int t);
        boolean dotStillReserved(DotPermit p,int t);
        DotReceipt dotSettled(Scope s,DotPermit p,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final CharmanderHeatCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;
    private Pending pending;private Scope markScope;private Object connection,markConnection;private int lastObserved=-1;private final CharmanderHeatWindow heat=new CharmanderHeatWindow();private final Map<UUID,Dot> dots=new HashMap<>();private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>(),castIds=new HashSet<>();
    private NativeCharmanderHeat(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,CharmanderHeatCooldownLedger l,NativeF023SlowLeaseBank b){
        server=s;world=w;mage=p;eligibility=e;authority=a;ledger=l;bank=b;}
    static NativeCharmanderHeat candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,CharmanderHeatCooldownLedger l,UUID worldId,
        NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeCharmanderHeat(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!a.exclusiveBank(w,bank,s.method_3780())||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F065 native combat custody");
        return new NativeCharmanderHeat(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world&&mage.method_5805()&&!mage.method_31481()
        &&mage.field_13987!=null&&mage.field_13987.method_32311()==mage&&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||mage.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,mage,t))&&authority.exclusiveBank(world,bank,t)&&authority.completeHeatPolicy(s,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,mage,t,s.root);return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F065".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private void clearMarks(){heat.clear();dots.clear();markScope=null;markConnection=null;}
    private void sync(Scope s,int t){if(markScope==null||!markScope.same(s)||markConnection!=mage.field_13987||lastObserved>=0&&(t<lastObserved||t>lastObserved+1)){clearMarks();pending=null;markScope=s;markConnection=mage.field_13987;}lastObserved=t;
        heat.advance(t);
        dots.values().removeIf(d->!wild(d.target.e)||!d.target.pokemon.equals(d.target.e.getPokemon().getUuid())||!s.room.contains(v(d.target.e.method_19538())));}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clearMarks();pending=null;return false;}
        busy=true;connection=mage.field_13987;try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t)){clearMarks();pending=null;return false;}sync(s,t);return processDots(s,t);}
        catch(RuntimeException|LinkageError e){clearMarks();pending=null;return false;}finally{busy=false;connection=null;}}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int percent(Skill k,int charge){return k==null||charge<0||charge>3?0:k==Skill.EMBER?96:k==Skill.FIRELINE?103:k==Skill.VENT?72+14*charge:charge==3?165:125;}
    static int periodicPercent(){return 12;}
    static int slow(Kind k){return k==Kind.NORMAL?15:k==Kind.ELITE?7:0;}
    static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    static double directAmount(int milliB,int pct,int charge){return milliB<1||milliB>1_000_000||pct<=0||charge<0||charge>3?0:(double)milliB*pct*(charge==3?108:100)/10_000_000;}
    static boolean cone(V a,V b,double fx,double fz){if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>16||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(35))*n;}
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
    static V fireline(V eye,V forward,Body b){if(eye==null||forward==null||!eye.valid()||!forward.valid()||Math.abs(forward.distance2(new V(0,0,0))-1)>1e-6||b==null)return null;var end=new V(eye.x()+8*forward.x(),eye.y()+8*forward.y(),eye.z()+8*forward.z());return DreepyLaneContact.charmanderFirelineContact(new DreepyDriftline.Lane(eye,end,1),b.min(),b.max());}
    private V contact(Scope s,Action a,PokemonEntity e,V eye,V forward){var b=body(e);
        if(a.k==Skill.FIRELINE)return fireline(eye,forward,b);
        if(a.k==Skill.VENT){var q=NativeBeldumPolarity.nearest(eye,b);double yaw=Math.toRadians(mage.method_36454());return cone(eye,q,-Math.sin(yaw),Math.cos(yaw))?q:null;}
        var q=NativeBeldumPolarity.nearest(a.point,b);return q!=null&&a.point.distance2(q)<=9?q:null;}
    private Plan survey(Scope s,Action a,int t){var eye=v(mage.method_33571());var forward=v(mage.method_5828(1));
        if(a.k==Skill.EMBER){var c=direct(s,a.target,t,a.k.range);return c==null||dotAlias(c)?null:new Plan(eye,List.of(c),null);}
        var center=a.k==Skill.TAILFLARE?a.point:eye;if(center==null||!center.valid()||eye.distance2(center)>100||!ray(s,eye,center))return null;
        var end=new V(eye.x()+8*forward.x(),eye.y()+8*forward.y(),eye.z()+8*forward.z());
        var line=a.k==Skill.FIRELINE?new DreepyDriftline.Lane(eye,end,1):null;var bounds=line!=null?box(eye,end,1):box(center,center,a.k==Skill.VENT?4:3);if(!loaded(s,bounds))return null;
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(mage,bounds,e->e instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var q=contact(s,a,e,eye,forward);if(q==null||!ray(s,center,q))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;
            var c=new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,q);if(dotAlias(c)||!ids.add(c.entity)||!mons.add(c.pokemon)||list.size()>=128)return null;list.add(c);}
        list.sort(Comparator.comparing(Contact::entity));return scope(s,t)?new Plan(center,List.copyOf(list),line):null;}
    private boolean dotAlias(Contact c){for(var d:dots.values())if((d.target.entity.equals(c.entity)||d.target.pokemon.equals(c.pokemon))&&(d.target.e!=c.e||!d.target.entity.equals(c.entity)||!d.target.pokemon.equals(c.pokemon)))return true;return false;}
    /** Each exact current tick processes old periodic due before new ordinary cast, no catch-up or replay. */
    private boolean processDots(Scope s,int t){
        if(dots.isEmpty())return true;var due=new ArrayList<Dot>();for(var it=dots.values().iterator();it.hasNext();){var d=it.next();if(!d.validTime()){revoke();return false;}if(t>d.until){it.remove();continue;}if(t>d.next){revoke();return false;}
            var kind=authority.classify(s,d.target.e,t);if(kind==null||kind==Kind.UNKNOWN){revoke();return false;}if(kind==Kind.EXCLUDED){it.remove();continue;}if(d.due(t))due.add(d);}
        if(due.isEmpty())return true;if(!authority.exactDotFixture(s,NativeCharmanderEmberDamageType.FIXTURE,t)){revoke();return false;}var type=NativeCharmanderEmberDamageType.current(world);if(type==null){revoke();return false;}
        due.sort(Comparator.comparing(d->d.target.entity));var work=new ArrayList<DotPermit>();
        for(var d:due){if(d.connection!=connection||!d.scope.same(s)||!authority.dotAccepted(s,d,t)){revoke();return false;}double exact=(double)d.action.milliB*periodicPercent()/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);var src=NativeCharmanderEmberDamageType.periodic(type,mage);
            var p=src==null?null:authority.reserveDot(s,d,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==d||p.operation==d.action.cue||p.operation==d.action.classifier||p.dot!=d||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||writeOps.put(p.operation,Boolean.TRUE)!=null||!authority.dotStillReserved(p,t)){revoke();return false;}work.add(p);}
        for(var p:work){var d=p.dot;var e=d.target.e;if(!scope(s,t)||dots.get(d.target.entity)!=d||!wild(e)||!d.target.pokemon.equals(e.getPokemon().getUuid())||!authority.dotAccepted(s,d,t)||!authority.dotStillReserved(p,t)||!authority.exactDotFixture(s,NativeCharmanderEmberDamageType.FIXTURE,t)||NativeCharmanderEmberDamageType.current(world)!=type){revoke();return false;}
            var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return false;}boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return false;}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return false;}
            var r=authority.dotSettled(s,p,did,field,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==d.action.classifier||r.permit!=p||r.target!=e||r.source!=p.source||r.amount!=p.amount||r.tick!=t||r.ordinal!=d.ordinal||r.accepted!=did||r.field!=field||!r.periodicFire||!r.noDirectOrRecursiveProc||!scope(s,t)){revoke();return false;}
            if(d.ordinal==3||!wild(e))dots.remove(d.target.entity);else{var next=d.following(t);if(next==null){revoke();return false;}dots.put(d.target.entity,next);}}
        return true;}
    private record Prepared(Permit p,Contact target,NativeF023SlowLeaseBank.Target slowTarget,int pct){}
    private static Result no(State s){return new Result(s,0,0,0);}
    Result cast(Object cue,int t,Step step,Skill k,boolean hot){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-300)return no(State.OFF);
        if(!advance(t))return no(State.REFUSED);if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||(pending.action.k!=k||pending.action.hot!=hot)))return no(State.REFUSED);
        busy=true;connection=mage.field_13987;
        try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);sync(s,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||(k==Skill.EMBER?a.target==null||a.point!=null:k==Skill.TAILFLARE?a.target!=null||a.point==null:a.target!=null||a.point!=null)||a.hot!=hot||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return no(State.REFUSED);
            var forward=v(mage.method_5828(1));long now=world.method_8510();var owner=mage.method_5667();
            int charge=heat.advance(t);if(step==Step.AIM){if(hot!=(charge==3&&(k==Skill.EMBER||k==Skill.FIRELINE))||!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.timing(hot),connection);return new Result(State.WINDUP,0,heat.advance(t),0);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||ops.size()>=65536||ops.containsKey(cue)||castIds.size()>=65536||castIds.contains(a.id))return no(State.REFUSED);
            if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            var dotType=k==Skill.EMBER?NativeCharmanderEmberDamageType.current(world):null;
            if(k==Skill.EMBER&&(dotAlias(target.hits.getFirst())||dots.size()>=256&&!dots.containsKey(target.hits.getFirst().entity)||!authority.exactDotFixture(s,NativeCharmanderEmberDamageType.FIXTURE,t)||dotType==null))return no(State.REFUSED);
            var pre=new ArrayList<Prepared>();
            for(var c:target.hits){int pct=percent(k,charge);double exact=directAmount(a.milliB,pct,charge);float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                NativeF023SlowLeaseBank.Target control=null;if(k==Skill.TAILFLARE&&slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);
                    control=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F065_TAILFLARE,control,slow(c.kind),duration(c.kind),t))return no(State.REFUSED);}
                var src=mage.method_48923().method_48802(mage);if(src.method_5526()!=mage||src.method_5529()!=mage||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c,control,pct));}
            ops.put(cue,Boolean.TRUE);castIds.add(a.id);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!target.equals(survey(s,a,t))||k==Skill.EMBER&&(!authority.exactDotFixture(s,NativeCharmanderEmberDamageType.FIXTURE,t)||NativeCharmanderEmberDamageType.current(world)!=dotType)){revoke();return no(State.UNKNOWN);}
            int consumed=k==Skill.VENT?heat.vent(t):k==Skill.TAILFLARE?heat.tailflare(t):0;
            if(consumed!=(k==Skill.VENT?charge:k==Skill.TAILFLARE&&charge==3?3:0)){revoke();return no(State.UNKNOWN);}
            int hits=0;var hitTargets=new ArrayList<Contact>();var eye=v(mage.method_33571());float yaw=mage.method_36454();
            for(var i:pre){var c=i.target;var e=c.e;
                if(!scope(s,t)||!eye.equals(v(mage.method_33571()))||!forward.equals(v(mage.method_5828(1)))||yaw!=mage.method_36454()||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())
                    ||authority.classify(s,e,t)!=c.kind||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                if(k==Skill.EMBER){if(!c.equals(direct(s,e,t,k.range))){revoke();return no(State.UNKNOWN);}}
                else{var q=contact(s,a,e,eye,forward);if(!c.at.equals(q)||!ray(s,target.center,c.at)){revoke();return no(State.UNKNOWN);}}
                float amount=i.p.amount;int pct=i.pct;
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();Control control=Control.NONE;
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                if(!miss&&i.slowTarget!=null){if(after.worldHealth()==0)control=Control.TERMINAL;
                    else{if(!wild(e)||authority.classify(s,e,t)!=c.kind||e.method_5996(class_5134.field_23719)!=i.slowTarget.attribute()){revoke();return no(State.UNKNOWN);}
                        var r=bank.apply(NativeF023SlowLeaseBank.Source.F065_TAILFLARE,i.slowTarget,slow(c.kind),duration(c.kind),t);
                        if(r==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(r==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{revoke();return no(State.UNKNOWN);}}}
                var r=authority.settled(s,i.p,pct,did,field,control,t);
                if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.p!=i.p||r.source!=i.p.source||r.target!=e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did
                    ||r.field!=field||r.control!=control||r.element!=k.element||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss){hits++;hitTargets.add(c);if(after.worldHealth()==0)dots.remove(c.entity);}}
            if(hits>0&&(k==Skill.EMBER||k==Skill.FIRELINE))heat.gain(t);
            if(k==Skill.EMBER&&!hitTargets.isEmpty()){var c=hitTargets.getFirst();if(wild(c.e)){var d=new Dot(a,c,s,connection,t+20,1,t+60);if(!authority.dotAccepted(s,d,t)||dotAlias(c)){revoke();return no(State.UNKNOWN);}dots.put(c.entity,d);}else dots.remove(c.entity);}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,heat.advance(t),consumed);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;clearMarks();}}
}
