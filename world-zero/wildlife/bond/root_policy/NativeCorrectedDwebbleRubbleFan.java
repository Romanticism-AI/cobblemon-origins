package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F069 selected Guardian Rubble Fan Rock damage and shared slow; no selector, threat or mitigation authority. */
final class NativeCorrectedDwebbleRubbleFan{
    static final int CAST=8,CD=180;
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int hits){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Object affinity,boolean bugRock){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity!=null&&bugRock;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity;}}
    record Action(UUID id,Object cue,PokemonEntity target,int milliB,Object classifier,boolean exclusive){boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&target==a.target&&milliB==a.milliB
        &&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit p,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,boolean rock,boolean noProc){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean exclusiveBank(class_3218 w,NativeF023SlowLeaseBank bank,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 guardian;private final PrivateNativeCombatInputGate gate;private final Authority authority;
    private final CorrectedDwebbleRubbleCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;private Pending pending;private Object connection;private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>(),castIds=new HashSet<>();
    private NativeCorrectedDwebbleRubbleFan(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedDwebbleRubbleCooldownLedger l,NativeF023SlowLeaseBank b){
        server=s;world=w;guardian=p;gate=g;authority=a;ledger=l;bank=b;}
    static NativeCorrectedDwebbleRubbleFan candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,Authority a,CorrectedDwebbleRubbleCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeCorrectedDwebbleRubbleFan(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||gate==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||!gate.boundTo(s,w,p)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!a.exclusiveBank(w,bank,s.method_3780())||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F069 native shared slow custody");
        RootBondPolicy.readExact(roots);
        return new NativeCorrectedDwebbleRubbleFan(s,w,p,gate,a,l,bank);}
    private boolean live(int t){return !retired&&server!=null&&gate!=null&&gate.boundTo(server,world,guardian)&&server.method_18854()&&server.method_3780()==t&&guardian.method_37908()==world&&guardian.method_5805()&&!guardian.method_31481()
        &&guardian.field_13987!=null&&guardian.field_13987.method_32311()==guardian&&guardian.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(guardian.method_5667())==guardian;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||guardian.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,guardian,t))&&authority.exclusiveBank(world,bank,t)&&owned(s,t);}
    private boolean owned(Scope s,int t){var selected=gate.selectedBond(t);
        return selected!=null&&selected.role()==Role.GUARDIAN&&"F069".equals(selected.family())&&
            selected.matches(new PrivateCombatInputScheduler.Scope(server,world,guardian,guardian.field_13987,s.session,s.life,s.profile,s.room.generation(),s.bond,guardian.method_5667(),s.root,"F069",Role.GUARDIAN,s.affinity),t);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()
            &&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int slow(Kind k){return k==Kind.NORMAL?25:k==Kind.ELITE?10:0;}
    static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    static int nominal(int b){return b<=0||b>1_000_000?0:(int)((long)b*110/100);}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,guardian))
        .method_17783()==class_239.class_240.field_1333;}
    static boolean cone(V eye,V p,double fx,double fz){if(eye==null||p==null||!eye.valid()||!p.valid()||eye.distance2(p)>16||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=p.x()-eye.x(),z=p.z()-eye.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(47.5))*n;}
    private V contact(PokemonEntity e,V eye){double yaw=Math.toRadians(guardian.method_36454());var q=NativeBeldumPolarity.nearest(eye,body(e));return cone(eye,q,-Math.sin(yaw),Math.cos(yaw))?q:null;}
    private List<Contact> survey(Scope s,Action a,int t){var eye=v(guardian.method_33571());var bounds=box(eye,eye,4);if(!loaded(s,bounds))return null;
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(guardian,bounds,x->x instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var p=contact(e,eye);if(p==null||!ray(s,eye,p))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;
            var c=new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);if(!ids.add(c.entity)||!mons.add(c.pokemon)||list.size()>=128)return null;list.add(c);}
        list.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(list):null;}
    private record Prepared(Permit p,Contact target,NativeF023SlowLeaseBank.Target slowTarget){}
    private static Result no(State s){return new Result(s,0);}
    Result cast(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||!gate.dispatchWitness(cue,Skill.CORRECTED_DWEBBLE_RUBBLE_FAN,step==Step.AIM?Phase.START:Phase.FINISH,t)||t>Integer.MAX_VALUE-CD)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t))return no(State.REFUSED);
        busy=true;connection=guardian.field_13987;
        try{var s=authority.current(server,world,guardian,t);if(!scope(s,t))return no(State.REFUSED);
            var a=authority.action(s,cue,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.target!=null||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target||!a.exclusive||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return no(State.REFUSED);
            long now=world.method_8510();var owner=guardian.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,CorrectedDwebbleRubbleCooldownLedger.Lane.FAN,now))return no(State.REFUSED);pending=new Pending(cue,s,a,t+CAST,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||ops.size()>=65536||ops.containsKey(cue)||castIds.size()>=65536||castIds.contains(a.id))return no(State.REFUSED);
            var pre=new ArrayList<Prepared>();double exact=nominal(a.milliB)/1000d;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            for(var c:target){NativeF023SlowLeaseBank.Target control=null;if(slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);
                    control=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);
                    if(!bank.canOffer(NativeF023SlowLeaseBank.Source.CORRECTED_F069_RUBBLE_FAN,control,slow(c.kind),duration(c.kind),t))return no(State.REFUSED);}
                var src=guardian.method_48923().method_48802(guardian);
                if(src.method_5526()!=guardian||src.method_5529()!=guardian||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)
                    ||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive
                    ||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c,control));}
            ops.put(cue,Boolean.TRUE);castIds.add(a.id);var cd=ledger.reserve(owner,s.root,CorrectedDwebbleRubbleCooldownLedger.Lane.FAN,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!authority.accepted(s,a,cue,step,t)||!a.same(authority.action(s,cue,step,t))||!target.equals(survey(s,a,t))){revoke();return no(State.UNKNOWN);}
            int hits=0;var eye=v(guardian.method_33571());float yaw=guardian.method_36454();
            for(var i:pre){var c=i.target;var e=c.e;
                if(!scope(s,t)||!eye.equals(v(guardian.method_33571()))||yaw!=guardian.method_36454()||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||authority.classify(s,e,t)!=c.kind
                    ||!c.at.equals(contact(e,eye))||!ray(s,eye,c.at)||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();Control control=Control.NONE;
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                if(!miss&&i.slowTarget!=null){
                    if(after.worldHealth()==0)control=Control.TERMINAL;
                    else{if(!wild(e)||authority.classify(s,e,t)!=c.kind||e.method_5996(class_5134.field_23719)!=i.slowTarget.attribute()){revoke();return no(State.UNKNOWN);}
                        var r=bank.apply(NativeF023SlowLeaseBank.Source.CORRECTED_F069_RUBBLE_FAN,i.slowTarget,slow(c.kind),duration(c.kind),t);
                        if(r==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(r==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{revoke();return no(State.UNKNOWN);}}}
                var r=authority.settled(s,i.p,did,field,control,t);if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.p!=i.p||r.source!=i.p.source||r.target!=e
                    ||r.tick!=t||r.amount!=amount||r.accepted!=did||r.field!=field||r.control!=control||!r.rock||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss)hits++;}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&guardian==p&&gate.boundTo(s,w,p);}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
