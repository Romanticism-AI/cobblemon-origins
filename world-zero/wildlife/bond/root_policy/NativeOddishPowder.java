package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F049 actual native virtual powder pulses/marks, Acid Veil and capped direct Absorb. */
final class NativeOddishPowder{
    enum Skill{POWDER(6,160,null),ABSORB(5,100,OddishDirectCooldownLedger.Lane.ABSORB),ACID(7,140,OddishDirectCooldownLedger.Lane.ACID);
        final int cast,cd;final OddishDirectCooldownLedger.Lane lane;Skill(int c,int d,OddishDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,ARMED,HIT,CONSUMED,UNKNOWN}
    enum Mode{VIOLET,GREEN}
    enum Affinity{GRASS,POISON}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Element{GRASS,POISON}
    record Result(State state,int hits,int healed,Mode mode){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Affinity affinity,boolean knownBase){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity!=null&&knownBase;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity;}}
    record Action(UUID id,Object cue,Skill k,V point,PokemonEntity target,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&Objects.equals(point,a.point)&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,V at,Kind kind){}
    record Zone(UUID id,Scope scope,Object connection,V center,Mode mode,int placed,int lastChecked,int emitted){}
    record Mark(UUID ownerCast,Scope scope,Object connection,PokemonEntity body,UUID entity,UUID pokemon,int until){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    record PulsePermit(Object operation,Zone zone,Contact c,int t,Mode mode){}
    record PulseReceipt(Object observer,PulsePermit permit,int tick,Mode mode,Mark mark,NativeF023SlowLeaseBank.Result slow,boolean noDamage){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,Mark mark,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,Element element,boolean noProc){}
    record HealReceipt(Object observer,Action action,int tick,float hp,float after,float max,float grant,boolean exact,boolean noProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean exclusiveSlowBank(class_3218 w,NativeF023SlowLeaseBank b,int t);
        boolean reserveZone(Scope s,Action a,V point,Mode mode,int t,int until);
        boolean zoneSettled(Scope s,Action a,Zone zone,int t);
        PulsePermit reservePulse(Scope s,Zone z,Contact c,int t);
        boolean stillPulse(PulsePermit p,int t);
        PulseReceipt pulseSettled(Scope s,PulsePermit p,Mark mark,NativeF023SlowLeaseBank.Result slow,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,Mark mark,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
        boolean reserveHeal(Scope s,Action a,float grant,int t);
        HealReceipt healSettled(Scope s,Action a,float hp,float after,float max,float grant,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final OddishPowderModeLedger powderLedger;private final OddishDirectCooldownLedger directLedger;private final NativeF023SlowLeaseBank bank;
    private final Map<UUID,Mark> marks=new HashMap<>();private Zone zone;private Pending pending;private Object connection;private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),pulseOps=new IdentityHashMap<>(),hitOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>();
    private NativeOddishPowder(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,OddishPowderModeLedger l,OddishDirectCooldownLedger d,NativeF023SlowLeaseBank b){
        server=s;world=w;mage=p;eligibility=e;authority=a;powderLedger=l;directLedger=d;bank=b;}
    static NativeOddishPowder candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,
        OddishPowderModeLedger l,OddishDirectCooldownLedger d,UUID worldId,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeOddishPowder(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||d==null||!l.boundWorld(worldId)||!d.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!a.exclusiveSlowBank(w,bank,s.method_3780())||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing native F049 mode/control custody");
        return new NativeOddishPowder(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,d,bank);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world&&mage.method_5805()&&!mage.method_31481()&&mage.field_13987!=null
        &&mage.field_13987.method_32311()==mage&&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||mage.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,mage,t))&&authority.exclusiveSlowBank(world,bank,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,mage,t,s.root);return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F049".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()
            &&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return a.distance2(b)<=128*128&&loaded(s,box(a,b,0))&&(a.equals(b)||world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
        class_3959.class_3960.field_17558,class_3959.class_242.field_1348,mage)).method_17783()==class_239.class_240.field_1333);}
    private boolean point(Scope s,V p){var e=v(mage.method_33571());return p!=null&&p.valid()&&e.distance2(p)<=121&&e.distance2(p)>1e-12&&loaded(s,box(p,p,3))&&ray(s,e,p);}
    static boolean duePulse(int elapsed){return elapsed==40||elapsed==80||elapsed==120;}
    static boolean cone(V a,V b,double fx,double fz){if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>49||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(30))*n;}
    static int percent(Skill k,boolean marked){return k==Skill.ABSORB?105:k==Skill.ACID?marked?130:110:0;}
    static float absorbGrant(float pre,float post,float hp,float max){if(!Float.isFinite(pre)||!Float.isFinite(post)||!Float.isFinite(hp)||!Float.isFinite(max)||pre<=post||post<0||hp<=0||hp>=max)return 0;
        double exact=Math.min(Math.min(((double)pre-post)*.25,(double)max*.04),(double)max-hp);float f=(float)exact;return f>exact?Math.nextDown(f):f;}
    private void clean(Scope s,int t){marks.values().removeIf(m->t>=m.until||m.connection!=mage.field_13987||!m.scope.same(s)||!wild(m.body)||!m.entity.equals(m.body.method_5667())||!m.pokemon.equals(m.body.getPokemon().getUuid()));
        if(zone!=null&&(!zone.scope.same(s)||zone.connection!=mage.field_13987||t>zone.placed+120||t<zone.lastChecked||t>zone.lastChecked+1)){zone=null;marks.clear();}}
    private List<Contact> area(Scope s,V center,double radius,int t,boolean directional){
        var bounds=box(center,center,radius);if(!loaded(s,bounds))return null;double yaw=Math.toRadians(mage.method_36454()),fx=-Math.sin(yaw),fz=Math.cos(yaw);
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(mage,bounds,x->x instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;
            var p=NativeBeldumPolarity.nearest(center,body(e));if(p==null||center.distance2(p)>radius*radius||directional&&!cone(center,p,fx,fz)||!ray(s,center,p))continue;
            var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;
            if(!ids.add(e.method_5667())||!mons.add(e.getPokemon().getUuid())||list.size()>=128)return null;list.add(new Contact(e,e.method_5667(),e.getPokemon().getUuid(),p,k));}
        list.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(list):null;}
    private Contact direct(Scope s,PokemonEntity e,int t){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(mage.method_33571());var look=v(mage.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,look,b.min(),b.max(),10);
        if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;double n=Math.sqrt(eye.distance2(p));
        for(var other:world.method_8333(mage,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){var q=other.method_5829();
            if(NativeHoothootDreamEater.intersects(eye,look,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),p,k);}
    private record PulsePrepared(PulsePermit permit,Contact c,NativeF023SlowLeaseBank.Target slow){}
    /** Mandatory independent native owner tick; exact +40/+80/+120 only, no catch-up, no potion poison or periodic damage. */
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;if(!live(t)){zone=null;marks.clear();return false;}
        busy=true;connection=mage.field_13987;
        try{
            var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t)){zone=null;marks.clear();return false;}clean(s,t);var z=zone;if(z==null)return false;
            int elapsed=t-z.placed;if(elapsed<=0||!duePulse(elapsed)||z.emitted==t){zone=new Zone(z.id,z.scope,z.connection,z.center,z.mode,z.placed,t,z.emitted);return false;}
            var target=area(s,z.center,3,t,false);if(target==null||!target.equals(area(s,z.center,3,t,false))){revoke();return false;}
            var pre=new ArrayList<PulsePrepared>();for(var c:target){
                if(z.mode==Mode.GREEN&&c.kind!=Kind.NORMAL)continue;NativeF023SlowLeaseBank.Target slow=null;
                if(z.mode==Mode.GREEN){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null){revoke();return false;}slow=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);
                    if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F049_GREEN_POWDER,slow,15,20,t)){revoke();return false;}}
                var p=authority.reservePulse(s,z,c,t);if(p==null||p.operation==null||p.operation==z||p.zone!=z||p.c!=c||p.t!=t||p.mode!=z.mode||pulseOps.size()>=65536||pulseOps.containsKey(p.operation)||!authority.stillPulse(p,t)){revoke();return false;}
                pulseOps.put(p.operation,Boolean.TRUE);pre.add(new PulsePrepared(p,c,slow));}
            if(!target.equals(area(s,z.center,3,t,false))){revoke();return false;}
            for(var i:pre){
                var c=i.c;var p=i.permit;if(!scope(s,t)||!wild(c.e)||!c.pokemon.equals(c.e.getPokemon().getUuid())||authority.classify(s,c.e,t)!=c.kind
                    ||!c.at.equals(NativeBeldumPolarity.nearest(z.center,body(c.e)))||!ray(s,z.center,c.at)||!authority.stillPulse(p,t)){revoke();return false;}
                Mark mark=null;NativeF023SlowLeaseBank.Result control=null;
                if(z.mode==Mode.GREEN){control=bank.apply(NativeF023SlowLeaseBank.Source.F049_GREEN_POWDER,i.slow,15,20,t);
                    if(control!=NativeF023SlowLeaseBank.Result.APPLIED&&control!=NativeF023SlowLeaseBank.Result.KEPT){revoke();return false;}}
                else{if(marks.size()>=1024&&!marks.containsKey(c.entity)){revoke();return false;}mark=new Mark(z.id,s,connection,c.e,c.entity,c.pokemon,t+80);}
                var r=authority.pulseSettled(s,p,mark,control,t);
                if(r==null||r.observer==null||r.observer==p.operation||r.permit!=p||r.tick!=t||r.mode!=z.mode||r.mark!=mark||r.slow!=control||!r.noDamage||!scope(s,t)){revoke();return false;}
                if(mark!=null)marks.put(c.entity,mark);}
            zone=elapsed==120?null:new Zone(z.id,z.scope,z.connection,z.center,z.mode,z.placed,t,t);return true;
        }catch(RuntimeException|LinkageError ex){revoke();return false;}finally{busy=false;connection=null;}}
    private record Prepared(Permit permit,Contact c){}
    private static Result no(State s){return new Result(s,0,0,null);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-280)return no(State.OFF);
        advance(t);if(!live(t))return no(State.OFF);if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED);
        busy=true;connection=mage.field_13987;
        try{
            var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);clean(s,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||(k==Skill.POWDER?a.target!=null||!point(s,a.point):k==Skill.ABSORB?a.target==null||a.point!=null:a.target!=null||a.point!=null)||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var eye=v(mage.method_33571());Contact d=k==Skill.ABSORB?direct(s,a.target,t):null;
            var targets=k==Skill.ACID?area(s,eye,7,t,true):k==Skill.ABSORB?(d==null?null:List.of(d)):List.<Contact>of();
            if(targets==null||k==Skill.ACID&&!targets.equals(area(s,eye,7,t,true))||k==Skill.ABSORB&&!d.equals(direct(s,a.target,t)))return no(State.REFUSED);
            long now=world.method_8510();var owner=mage.method_5667();
            if(step==Step.AIM){if(k==Skill.POWDER?!powderLedger.ready(owner,now):!directLedger.ready(owner,k.lane,now))return no(State.REFUSED);
                pending=new Pending(cue,s,a,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            if(k==Skill.POWDER){Mode mode=powderLedger.nextViolet(owner,now)?Mode.VIOLET:Mode.GREEN;
                if(!authority.reserveZone(s,a,a.point,mode,t,t+120))return no(State.REFUSED);ops.put(cue,Boolean.TRUE);
                var cd=powderLedger.reserve(owner,s.root,now);if(cd==null||cd.violet()!=(mode==Mode.VIOLET)||!powderLedger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!point(s,a.point)){revoke();return no(State.UNKNOWN);}
                var next=new Zone(a.id,s,connection,a.point,mode,t,t,-1);if(!authority.zoneSettled(s,a,next,t)||!scope(s,t)||!powderLedger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                zone=next;return new Result(State.ARMED,0,0,mode);}
            var pre=new ArrayList<Prepared>();for(var c:targets){
                var mark=k==Skill.ACID?marks.get(c.entity):null;if(mark!=null&&(!mark.pokemon.equals(c.pokemon)||mark.body!=c.e))mark=null;
                double exact=(double)a.milliB*percent(k,mark!=null)/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                var src=mage.method_48923().method_48802(mage);
                if(src.method_5526()!=mage||src.method_5529()!=mage||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)
                    ||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,mark,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount
                    ||p.mark!=mark||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||hitOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);hitOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c));}
            ops.put(cue,Boolean.TRUE);var cd=directLedger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!directLedger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||k==Skill.ACID&&!targets.equals(area(s,eye,7,t,true))||k==Skill.ABSORB&&!d.equals(direct(s,a.target,t))){revoke();return no(State.UNKNOWN);}
            int hits=0,healed=0;var look=v(mage.method_5828(1));float yaw=mage.method_36454();
            for(var i:pre){var c=i.c;var p=i.permit;var e=c.e;
                if(!scope(s,t)||!eye.equals(v(mage.method_33571()))||!look.equals(v(mage.method_5828(1)))||yaw!=mage.method_36454()||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||authority.classify(s,e,t)!=c.kind
                    ||!authority.stillReserved(p,t)||p.mark!=null&&marks.get(c.entity)!=p.mark){revoke();return no(State.UNKNOWN);}
                if(k==Skill.ABSORB&&!c.equals(direct(s,e,t))||k==Skill.ACID&&(!c.at.equals(NativeBeldumPolarity.nearest(eye,body(e)))||!ray(s,eye,c.at))){revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return no(State.UNKNOWN);}
                var r=authority.settled(s,p,did,field,t);
                if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.classifier||r.permit!=p||r.source!=p.source||r.target!=e||r.tick!=t||r.amount!=p.amount||r.accepted!=did||r.field!=field
                    ||r.element!=(k==Skill.ABSORB?Element.GRASS:Element.POISON)||!r.noProc||!scope(s,t)||!directLedger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss){hits++;if(p.mark!=null)marks.remove(c.entity);
                    if(k==Skill.ABSORB){float hp=mage.method_6032(),max=mage.method_6063(),grant=absorbGrant(field.worldHealthBefore(),field.worldHealthAfter(),hp,max);
                        if(grant>0){if(!authority.reserveHeal(s,a,grant,t)||hp!=mage.method_6032()||max!=mage.method_6063()||!scope(s,t)){revoke();return no(State.UNKNOWN);}
                            mage.method_6025(grant);float post=mage.method_6032();var h=authority.healSettled(s,a,hp,post,max,grant,t);
                            if(h==null||h.observer==null||h.observer==cue||h.observer==a.classifier||h.action!=a||h.tick!=t||h.hp!=hp||h.after!=post||h.max!=max||h.grant!=grant||!h.exact||!h.noProc||!scope(s,t)
                                ||mage.method_6032()!=post||mage.method_6063()!=max||!NativeSeelDivingRescue.exactHeal(hp,post,max,grant)){revoke();return no(State.UNKNOWN);}
                            healed=NativeHoothootDreamEater.milliFloor(post-hp);}}}}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,healed,zone==null?null:zone.mode);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;zone=null;marks.clear();}}
}
