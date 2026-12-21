package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F052 actual base Peck, Power Trip and Feather Rush only when authoritative bonus/alternate stance absent. */
final class NativeRookideeStrike{
    enum Element{FLYING,DARK}
    enum Skill{PECK(0,80,2.8,RookideeStrikeCooldownLedger.Lane.PECK,Element.FLYING),RUSH(9,280,5,RookideeStrikeCooldownLedger.Lane.RUSH,Element.FLYING),TRIP(7,160,3.5,RookideeStrikeCooldownLedger.Lane.TRIP,Element.DARK);
        final int cast,cd;final double range;final RookideeStrikeCooldownLedger.Lane lane;final Element element;Skill(int c,int d,double r,RookideeStrikeCooldownLedger.Lane l,Element e){cast=c;cd=d;range=r;lane=l;element=e;}}
    enum Step{AIM,FINISH,INSTANT}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,int pct){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Object fight,boolean flying,boolean inCombat){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&fight!=null&&flying&&inCombat;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&fight==s.fight;}}
    record Action(UUID id,Object cue,Skill k,PokemonEntity target,int milliB,Object classifier,boolean exclusive,boolean baseOnly){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive&&baseOnly&&a.baseOnly;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit p,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,
                   Element element,boolean noProc){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection,V forward){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean baseOnly(Scope scope,Action action,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 warrior;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final RookideeStrikeCooldownLedger ledger;
    private Pending pending;private Object connection;private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>();
    private NativeRookideeStrike(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,RookideeStrikeCooldownLedger l){
        server=s;world=w;warrior=p;eligibility=e;authority=a;ledger=l;}
    static NativeRookideeStrike candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,RookideeStrikeCooldownLedger l,UUID worldId,
        Path roots,Path catalog)throws IOException{
        if(!on)return new NativeRookideeStrike(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F052 native combat custody");
        return new NativeRookideeStrike(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&warrior.method_37908()==world&&warrior.method_5805()&&!warrior.method_31481()
        &&warrior.field_13987!=null&&warrior.field_13987.method_32311()==warrior&&warrior.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(warrior.method_5667())==warrior;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||warrior.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,warrior,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,warrior,t,s.root);return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F052".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int percent(Skill k){return k==null?0:k==Skill.PECK?110:k==Skill.RUSH?147:126;}
    static boolean cone(V a,V b,double fx,double fz){if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>12.25||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(40))*n;}
    static V rush(V eye,V forward,Body b){if(eye==null||forward==null||!eye.valid()||!forward.valid()||Math.abs(forward.distance2(new V(0,0,0))-1)>1e-6||b==null)return null;
        var end=new V(eye.x()+5*forward.x(),eye.y()+5*forward.y(),eye.z()+5*forward.z());
        return DreepyLaneContact.featherRushContact(new DreepyDriftline.Lane(eye,end,.85),b.min(),b.max());}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,warrior))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(Scope s,PokemonEntity e,int t,double range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(warrior.method_33571());var d=v(warrior.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(warrior,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
    private List<Contact> survey(Scope s,Action a,int t){
        if(a.k==Skill.PECK){var q=direct(s,a.target,t,a.k.range);return q==null?null:List.of(q);}
        var eye=v(warrior.method_33571());double yaw=Math.toRadians(warrior.method_36454()),fx=-Math.sin(yaw),fz=Math.cos(yaw);var bounds=box(eye,eye,a.k.range+.85);if(!loaded(s,bounds))return null;
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(warrior,bounds,x->x instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var p=a.k==Skill.RUSH?rush(eye,v(warrior.method_5828(1)),body(e)):NativeBeldumPolarity.nearest(eye,body(e));
            if(p==null||a.k==Skill.TRIP&&!cone(eye,p,fx,fz)||!ray(s,eye,p))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;
            if(!ids.add(e.method_5667())||!mons.add(e.getPokemon().getUuid())||list.size()>=128)return null;list.add(new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p));}
        list.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(list):null;}
    private record Prepared(Permit p,Contact target){}
    private static Result no(State s){return new Result(s,0,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-280)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if((k==Skill.PECK)!=(step==Step.INSTANT)||step==Step.INSTANT&&pending!=null||step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED);
        busy=true;connection=warrior.field_13987;
        try{var s=authority.current(server,world,warrior,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||!a.baseOnly||(k!=Skill.PECK?a.target!=null:a.target==null)||!authority.accepted(s,a,cue,step,t)||!authority.baseOnly(s,a,t))return no(State.REFUSED);
            var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return no(State.REFUSED);
            var forward=v(warrior.method_5828(1));long now=world.method_8510();var owner=warrior.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection,forward);return new Result(State.WINDUP,0,0);}
            var old=pending;pending=null;if(step!=Step.INSTANT&&(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||!old.forward.equals(forward))||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            int pct=percent(k);var pre=new ArrayList<Prepared>();double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            for(var c:target){
                var src=warrior.method_48923().method_48802(warrior);
                if(src.method_5526()!=warrior||src.method_5529()!=warrior||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)
                    ||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive
                    ||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c));}
            ops.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!authority.baseOnly(s,a,t)||!target.equals(survey(s,a,t))){revoke();return no(State.UNKNOWN);}
            int hits=0;var eye=v(warrior.method_33571());float yaw=warrior.method_36454();
            for(var i:pre){var c=i.target;var e=c.e;
                if(!scope(s,t)||!authority.baseOnly(s,a,t)||!eye.equals(v(warrior.method_33571()))||!forward.equals(v(warrior.method_5828(1)))||yaw!=warrior.method_36454()||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())
                    ||authority.classify(s,e,t)!=c.kind||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                if(k==Skill.PECK&&!c.equals(direct(s,e,t,k.range))||k==Skill.TRIP&&(!c.at.equals(NativeBeldumPolarity.nearest(eye,body(e)))||!ray(s,eye,c.at))
                    ||k==Skill.RUSH&&(!c.at.equals(rush(eye,forward,body(e)))||!ray(s,eye,c.at))){revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                var r=authority.settled(s,i.p,pct,did,field,t);
                if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.p!=i.p||r.source!=i.p.source||r.target!=e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did
                    ||r.field!=field||r.element!=k.element||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss)hits++;}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,pct);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&warrior==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
