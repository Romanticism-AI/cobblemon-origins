package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF native F059 actual Read/Talon sequence and direct attacks, exact stationary Reclaim base. */
final class NativeSpearowRead{
    enum Skill{PECK(4,80,16,SpearowReadCooldownLedger.Lane.PECK),WAKE(5,160,9,SpearowReadCooldownLedger.Lane.WAKE),TALON(2,200,0,SpearowReadCooldownLedger.Lane.TALON),SWEEP(8,240,5,SpearowReadCooldownLedger.Lane.SWEEP),RECLAIM(9,280,18,SpearowReadCooldownLedger.Lane.RECLAIM);
        final int cast,cd,range;final SpearowReadCooldownLedger.Lane lane;Skill(int c,int d,int r,SpearowReadCooldownLedger.Lane l){cast=c;cd=d;range=r;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,ARMED,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int hits,boolean read,boolean talon){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean normalFlying){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&normalFlying;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}}
    record Action(UUID id,Object cue,Skill k,PokemonEntity target,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit p,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,
                   Control control,boolean flying,boolean noProc){}
    record Plan(V center,List<Contact> hits,DreepyDriftline.Lane line){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean exclusiveBank(class_3218 w,NativeF023SlowLeaseBank bank,int t);
        boolean completeReadPolicy(Scope s,int t);
        Boolean logicalShot(Scope s,Action a,int t);
        boolean baseReclaim(Scope s,int t);
        SpearowStillness.Tick stationary(Scope s,Object cue,int t);
        boolean talonSettled(Scope s,Action a,int t,int until);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final SpearowReadCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;private final NativeTeleportReceipt correction;
    private Pending pending;private Scope markScope;private Object connection,markConnection;private int lastObserved=-1;private final SpearowReadBook book=new SpearowReadBook();private final SpearowStillness stillness=new SpearowStillness();private NativeTeleportReceipt.State stationaryCorrection;private int stillTick=-1;private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>(),castIds=new HashSet<>();
    private NativeSpearowRead(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SpearowReadCooldownLedger l,NativeF023SlowLeaseBank b,NativeTeleportReceipt c){
        server=s;world=w;hunter=p;eligibility=e;authority=a;ledger=l;bank=b;correction=c;}
    static NativeSpearowRead candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SpearowReadCooldownLedger l,UUID worldId,
        NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeSpearowRead(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!a.exclusiveBank(w,bank,s.method_3780())||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F059 native combat custody");
        return new NativeSpearowRead(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world&&hunter.method_5805()&&!hunter.method_31481()
        &&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||hunter.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,hunter,t))&&authority.exclusiveBank(world,bank,t)&&authority.completeReadPolicy(s,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,hunter,t,s.root);return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F059".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private void clearMarks(){book.clear();markScope=null;markConnection=null;stillness.clear();stationaryCorrection=null;stillTick=-1;}
    private boolean ground(){return hunter.method_24828()&&!hunter.method_5765()&&!hunter.method_5799()&&hunter.method_5854()==null;}
    private void sync(Scope s,int t){
        if(markScope==null||!markScope.same(s)||markConnection!=hunter.field_13987||lastObserved>=0&&(t<lastObserved||t>lastObserved+1)){clearMarks();markScope=s;markConnection=hunter.field_13987;}lastObserved=t;
        book.purge(t,key->{if(!(key.body() instanceof PokemonEntity e)||!wild(e)||!key.pokemon().equals(e.getPokemon().getUuid())||!s.room.contains(v(e.method_19538())))return true;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)throw new IllegalStateException("unknown Read target");return k==Kind.EXCLUDED;});
        if(pending!=null&&pending.action.k==Skill.RECLAIM&&t!=stillTick){if(t!=stillTick+1||!ground()||!NativeTeleportReceipt.sameIdle(stationaryCorrection,correction.read(hunter.field_13987))){stillness.clear();stationaryCorrection=null;}
            else{var q=authority.stationary(s,pending.cue,t);if(q==null||q.t()!=t||!v(hunter.method_19538()).equals(q.post())||!stillness.advance(q)||!NativeTeleportReceipt.sameIdle(stationaryCorrection,correction.read(hunter.field_13987))){stillness.clear();stationaryCorrection=null;}}stillTick=t;}
    }
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clearMarks();pending=null;return false;}
        busy=true;connection=hunter.field_13987;try{var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!owned(s,t)){clearMarks();pending=null;return false;}sync(s,t);return true;}
        catch(RuntimeException|LinkageError e){clearMarks();pending=null;return false;}finally{busy=false;connection=null;}}
    private static SolosisPressureBook.Key key(Contact c){return new SolosisPressureBook.Key(c.entity,c.pokemon,c.e);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int percent(Skill k,boolean marked){return k==null||k==Skill.TALON?0:k==Skill.PECK?100:k==Skill.WAKE?75:k==Skill.SWEEP?95:marked?180:145;}
    static int slow(Skill k,Kind c,boolean read){return k==Skill.WAKE?(c==Kind.NORMAL?20:c==Kind.ELITE?10:0):k==Skill.SWEEP&&read&&c==Kind.NORMAL?15:0;}
    static int duration(Skill k,Kind c,boolean read){return slow(k,c,read)==0?0:k==Skill.WAKE&&c==Kind.NORMAL?40:20;}
    static boolean semicircle(V a,V b,double fx,double fz){return a!=null&&b!=null&&a.valid()&&b.valid()&&a.distance2(b)<=25&&Double.isFinite(fx)&&Double.isFinite(fz)&&Math.abs(Math.hypot(fx,fz)-1)<=1e-6&&Math.hypot(b.x()-a.x(),b.z()-a.z())>1e-6&&(b.x()-a.x())*fx+(b.z()-a.z())*fz>=0;}
    static V wake(V eye,V forward,Body b){if(eye==null||forward==null||!eye.valid()||!forward.valid()||Math.abs(forward.distance2(new V(0,0,0))-1)>1e-6||b==null)return null;var end=new V(eye.x()+9*forward.x(),eye.y()+9*forward.y(),eye.z()+9*forward.z());return DreepyLaneContact.spearowWakeContact(new DreepyDriftline.Lane(eye,end,1),b.min(),b.max());}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(Scope s,PokemonEntity e,int t,int range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(hunter.method_33571());var d=v(hunter.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(hunter,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
    private Plan survey(Scope s,Action a,int t){
        var eye=v(hunter.method_33571());var look=v(hunter.method_5828(1));if(a.k==Skill.TALON)return new Plan(eye,List.of(),null);
        if(a.k==Skill.PECK||a.k==Skill.RECLAIM){var c=direct(s,a.target,t,a.k.range);return c==null||book.alias(key(c))?null:new Plan(eye,List.of(c),null);}
        var end=new V(eye.x()+9*look.x(),eye.y()+9*look.y(),eye.z()+9*look.z());var line=a.k==Skill.WAKE?new DreepyDriftline.Lane(eye,end,1):null;
        var bounds=line==null?box(eye,eye,5):box(eye,end,1);if(!loaded(s,bounds))return null;double yaw=Math.toRadians(hunter.method_36454()),fx=-Math.sin(yaw),fz=Math.cos(yaw);
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(hunter,bounds,e->e instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var q=line==null?NativeBeldumPolarity.nearest(eye,body(e)):wake(eye,look,body(e));
            if(q==null||line==null&&!semicircle(eye,q,fx,fz)||!ray(s,eye,q))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;
            var c=new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,q);if(book.alias(key(c))||!ids.add(c.entity)||!mons.add(c.pokemon)||list.size()>=128)return null;list.add(c);}
        list.sort(Comparator.comparingDouble((Contact c)->eye.distance2(c.at)).thenComparing(Contact::entity));return scope(s,t)?new Plan(eye,List.copyOf(list),line):null;
    }
    private record Prepared(Permit p,Contact target,NativeF023SlowLeaseBank.Target slowTarget,int pct,int slow,int duration){}
    private static Result no(State s){return new Result(s,0,false,false);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-280)return no(State.OFF);
        if(!advance(t))return no(State.REFUSED);if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED);
        busy=true;connection=hunter.field_13987;
        try{var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);sync(s,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||(k==Skill.TALON?a.milliB!=0:a.milliB<=0||a.milliB>1_000_000)||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||((k==Skill.PECK||k==Skill.RECLAIM)!=(a.target!=null))||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return no(State.REFUSED);
            var forward=v(hunter.method_5828(1));long now=world.method_8510();var owner=hunter.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||k==Skill.TALON&&book.talon(t))return no(State.REFUSED);
                if(k==Skill.RECLAIM){if(!authority.baseReclaim(s,t)||!ground())return no(State.REFUSED);stationaryCorrection=correction.read(hunter.field_13987);if(!NativeTeleportReceipt.idle(stationaryCorrection))return no(State.REFUSED);stillness.begin(cue,v(hunter.method_19538()),t);stillTick=t;}
                pending=new Pending(cue,s,a,t+k.cast,connection);return new Result(State.WINDUP,0,book.hasRead(t),book.talon(t));}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||ops.size()>=65536||ops.containsKey(cue)||castIds.size()>=65536||castIds.contains(a.id))return no(State.REFUSED);
            if(k==Skill.RECLAIM&&(!authority.baseReclaim(s,t)||!ground()||!NativeTeleportReceipt.sameIdle(stationaryCorrection,correction.read(hunter.field_13987))||!stillness.exact(cue,v(hunter.method_19538()),t)))return no(State.REFUSED);
            if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);Boolean shot=k==Skill.TALON?Boolean.FALSE:authority.logicalShot(s,a,t);if(shot==null||(k==Skill.PECK||k==Skill.RECLAIM)&&!shot)return no(State.REFUSED);
            var pre=new ArrayList<Prepared>();for(var c:target.hits){boolean read=book.marked(key(c),t);int pct=percent(k,read),sp=slow(k,c.kind,read),dur=duration(k,c.kind,read);double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                NativeF023SlowLeaseBank.Target control=null;if(sp>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);
                    control=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);var lane=k==Skill.WAKE?NativeF023SlowLeaseBank.Source.F059_FEATHER_WAKE:NativeF023SlowLeaseBank.Source.F059_TERRITORY_SWEEP;
                    if(!bank.canOffer(lane,control,sp,dur,t))return no(State.REFUSED);}
                var src=hunter.method_48923().method_48802(hunter);if(src.method_5526()!=hunter||src.method_5529()!=hunter||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c,control,pct,sp,dur));}
            ops.put(cue,Boolean.TRUE);castIds.add(a.id);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!target.equals(survey(s,a,t))){revoke();return no(State.UNKNOWN);}
            if(k==Skill.TALON){if(!book.armTalon(t)||!authority.talonSettled(s,a,t,t+60)||!scope(s,t)){revoke();return no(State.UNKNOWN);}return new Result(State.ARMED,0,book.hasRead(t),true);}
            if(!Objects.equals(shot,authority.logicalShot(s,a,t))){revoke();return no(State.UNKNOWN);}
            boolean fast=book.launch(shot,t);if(k==Skill.RECLAIM&&!pre.isEmpty()&&pre.getFirst().pct==180&&!book.consume(key(pre.getFirst().target),t)){revoke();return no(State.UNKNOWN);}
            int hits=0;var eye=v(hunter.method_33571());float yaw=hunter.method_36454();
            for(var i:pre){var c=i.target;var e=c.e;
                if(!scope(s,t)||!eye.equals(v(hunter.method_33571()))||!forward.equals(v(hunter.method_5828(1)))||yaw!=hunter.method_36454()||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())
                    ||authority.classify(s,e,t)!=c.kind||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                if(k==Skill.PECK||k==Skill.RECLAIM){if(!c.equals(direct(s,e,t,k.range))){revoke();return no(State.UNKNOWN);}}
                else{var q=k==Skill.WAKE?wake(eye,forward,body(e)):NativeBeldumPolarity.nearest(eye,body(e));if(!c.at.equals(q)||!ray(s,eye,c.at)){revoke();return no(State.UNKNOWN);}}
                float amount=i.p.amount;int pct=i.pct;
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();Control control=Control.NONE;
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                if(!miss&&i.slowTarget!=null){if(after.worldHealth()==0)control=Control.TERMINAL;
                    else{if(!wild(e)||authority.classify(s,e,t)!=c.kind||e.method_5996(class_5134.field_23719)!=i.slowTarget.attribute()){revoke();return no(State.UNKNOWN);}
                        var r=bank.apply(k==Skill.WAKE?NativeF023SlowLeaseBank.Source.F059_FEATHER_WAKE:NativeF023SlowLeaseBank.Source.F059_TERRITORY_SWEEP,i.slowTarget,i.slow,i.duration,t);
                        if(r==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(r==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{revoke();return no(State.UNKNOWN);}}}
                var r=authority.settled(s,i.p,pct,did,field,control,t);
                if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.p!=i.p||r.source!=i.p.source||r.target!=e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did
                    ||r.field!=field||r.control!=control||!r.flying||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss){hits++;if(wild(e)){var arm=book.observe(key(c),a.id,t,fast,ledger.ready(owner,SpearowReadCooldownLedger.Lane.READ,now));if(arm==null){revoke();return no(State.UNKNOWN);}if(arm){var debit=ledger.reserve(owner,s.root,SpearowReadCooldownLedger.Lane.READ,now);if(debit==null||!ledger.retains(debit,now)||!book.arm(key(c),t)){revoke();return no(State.UNKNOWN);}}}}}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,book.hasRead(t),book.talon(t));
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&hunter==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;clearMarks();}}
}
