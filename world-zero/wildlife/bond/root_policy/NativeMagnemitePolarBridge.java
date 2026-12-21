package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.DreepyDriftline.Lane;
/** OFF F047 real virtual Polar Pins, straight Thunder Shock and finite clipped two-pole Flux Bridge. */
final class NativeMagnemitePolarBridge{
    enum Skill{PIN(5,80,MagnemitePolarCooldownLedger.Lane.PIN),SHOCK(5,80,MagnemitePolarCooldownLedger.Lane.SHOCK),BRIDGE(10,300,MagnemitePolarCooldownLedger.Lane.BRIDGE);
        final int cast,cd;final MagnemitePolarCooldownLedger.Lane lane;Skill(int c,int d,MagnemitePolarCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,PLACED,HIT,MISS,CONSUMED,CLOSED_POLICY,UNKNOWN}
    enum Affinity{ELECTRIC,STEEL}
    enum Classification{HOSTILE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,int poles,int pct){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Affinity affinity,int slot,class_1799 hand,boolean knownBase){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&affinity!=null&&slot>=0&&slot<=8&&hand!=null&&knownBase;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity&&slot==s.slot&&hand==s.hand;}}
    record Action(UUID id,Object cue,Skill k,V point,PokemonEntity target,int milliB,Object classifier,boolean exclusive,boolean straightOnly){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&Objects.equals(point,a.point)&&target==a.target&&milliB==a.milliB
            &&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive&&straightOnly==a.straightOnly;}}
    record Pole(UUID id,V point,int expires,Scope scope,Object connection){}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,V at){}
    record Plan(List<Pole> poles,Lane lane,List<Contact> targets,boolean magnet,int pct){}
    record Pending(Object cue,Scope scope,Action action,List<Pole> poles,int due,Object connection){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,boolean electric,boolean noOtherProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 mage,int tick);
        Action action(Scope s,Object cue,Skill k,Step phase,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Classification classify(Scope s,PokemonEntity e,int t);
        /** Independent every actual direct owner cast provider: no hidden earlier shared Magnet Pull receipt. */
        boolean baseMagnetLaneKnown(Scope s,int t);
        boolean reservePin(Scope s,Action a,V point,int tick,int until);
        boolean pinSettled(Scope s,Action a,Pole pole,int tick);
        Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;private final NativeRootBondEligibility eligibility;private final Authority authority;private final MagnemitePolarCooldownLedger ledger;
    private final ArrayList<Pole> poles=new ArrayList<>(2);private Pending pending;private Object connection;private boolean busy,retired;private int lastCue=-1;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>();
    private NativeMagnemitePolarBridge(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,MagnemitePolarCooldownLedger l){
        server=s;world=w;mage=p;eligibility=e;authority=a;ledger=l;}
    static NativeMagnemitePolarBridge candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,MagnemitePolarCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeMagnemitePolarBridge(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing independent native F047 scope");
        return new NativeMagnemitePolarBridge(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world&&mage.method_5805()&&!mage.method_31481()
        &&mage.field_13987!=null&&mage.field_13987.method_32311()==mage&&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||mage.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,mage,t))
        &&mage.method_31548().field_7545==s.slot&&mage.method_6047()==s.hand;}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,mage,t,s.root);return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F047".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()
            &&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){
        if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private class_239 rayResult(Scope s,V a,V b){
        if(a.distance2(b)>128*128||!loaded(s,box(a,b,0)))return null;
        return world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,mage));}
    private boolean ray(Scope s,V a,V b){var r=rayResult(s,a,b);return r!=null&&r.method_17783()==class_239.class_240.field_1333;}
    private boolean placeable(Scope s,V x){if(x==null||!x.valid()||!loaded(s,box(x,x,0)))return false;var p=class_2338.method_49637(x.x(),x.y(),x.z());return world.method_8320(p).method_26218(world,p).method_1110();}
    static int percent(Skill k,boolean dual,boolean magnet){return k==Skill.SHOCK?(magnet?123:105):k==Skill.BRIDGE?(dual?160:105):0;}
    static boolean separation(V a,V b){return a!=null&&b!=null&&a.valid()&&b.valid()&&a.distance2(b)>=4&&a.distance2(b)<=64;}
    static boolean crosses(V a,V b,V p){if(a==null||b==null||p==null||!a.valid()||!b.valid()||!p.valid())return false;
        double x=b.x()-a.x(),y=b.y()-a.y(),z=b.z()-a.z(),n=x*x+y*y+z*z;if(n<=1e-12||!Double.isFinite(n))return false;
        double t=((p.x()-a.x())*x+(p.y()-a.y())*y+(p.z()-a.z())*z)/n;
        return t>=0&&t<=1&&new V(a.x()+x*t,a.y()+y*t,a.z()+z*t).distance2(p)<=1e-12;}
    static V clip(V a,V b,V obstacle){
        if(a==null||b==null||obstacle==null||!a.valid()||!b.valid()||!obstacle.valid()||!crosses(a,b,obstacle))return null;
        double full=Math.sqrt(a.distance2(b)),n=Math.sqrt(a.distance2(obstacle));if(n<=.001||full<=1e-9)return null;
        double t=(n-.001)/full;return new V(a.x()+(b.x()-a.x())*t,a.y()+(b.y()-a.y())*t,a.z()+(b.z()-a.z())*t);}
    private void clean(Scope s,int t){poles.removeIf(p->t>=p.expires||p.connection!=mage.field_13987||!p.scope.same(s)||v(mage.method_33571()).distance2(p.point)>121||!placeable(s,p.point));}
    private Contact direct(Scope s,PokemonEntity e,int t){
        if(!wild(e)||authority.classify(s,e,t)!=Classification.HOSTILE)return null;var a=v(mage.method_33571());var d=v(mage.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(a,d,b.min(),b.max(),13);
        if(p==null||a.distance2(p)<=1e-12||!ray(s,a,p))return null;double n=Math.sqrt(a.distance2(p));
        for(var other:world.method_8333(mage,box(a,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){var q=other.method_5829();
            if(NativeHoothootDreamEater.intersects(a,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),p);}
    private Plan plan(Scope s,Action a,int t,long now)throws IOException{
        var current=List.copyOf(poles);var eye=v(mage.method_33571());
        if(a.k==Skill.PIN)return placeable(s,a.point)&&eye.distance2(a.point)<=121&&eye.distance2(a.point)>1e-12&&ray(s,eye,a.point)
            &&(current.isEmpty()||separation(current.getLast().point,a.point))?new Plan(current,null,List.of(),false,0):null;
        if(a.k==Skill.SHOCK){
            if(!a.straightOnly)return null;var c=direct(s,a.target,t);if(c==null)return null;
            boolean bonus=current.size()==2&&crosses(eye,c.at,current.get(0).point)&&crosses(eye,c.at,current.get(1).point)
                &&authority.baseMagnetLaneKnown(s,t)&&ledger.ready(mage.method_5667(),MagnemitePolarCooldownLedger.Lane.MAGNET,now);
            return new Plan(current,new Lane(eye,c.at,0),List.of(c),bonus,percent(a.k,current.size()==2,bonus));}
        boolean dual=current.size()==2;V start,end;
        if(dual){start=current.get(0).point;end=current.get(1).point;if(!separation(start,end)||!ray(s,eye,start))return null;}
        else{start=eye;var d=v(mage.method_5828(1));end=new V(eye.x()+5*d.x(),eye.y()+5*d.y(),eye.z()+5*d.z());}
        double width=dual?1.3:0;
        if(!loaded(s,box(start,end,width)))return null;var r=rayResult(s,start,end);if(r==null)return null;
        if(r.method_17783()!=class_239.class_240.field_1333){end=clip(start,end,v(r.method_17784()));if(end==null)return null;}
        if(!ray(s,start,end))return null;var line=new Lane(start,end,width);
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(mage,box(start,end,Math.max(width,.001)),x->x instanceof PokemonEntity)){
            var e=(PokemonEntity)any;if(!wild(e))continue;var b=body(e);var p=dual?DreepyLaneContact.fluxBridgeContact(line,b.min(),b.max()):DreepyLaneContact.contact(line,b.min(),b.max());
            if(p==null||!ray(s,start,p))continue;var k=authority.classify(s,e,t);if(k==null||k==Classification.UNKNOWN)return null;if(k!=Classification.HOSTILE)continue;
            if(!ids.add(e.method_5667())||!mons.add(e.getPokemon().getUuid())||list.size()>=128)return null;list.add(new Contact(e,e.method_5667(),e.getPokemon().getUuid(),p));}
        list.sort(Comparator.comparing(Contact::entity));return scope(s,t)?new Plan(current,line,List.copyOf(list),false,percent(a.k,dual,false)):null;}
    private static Result no(State s){return new Result(s,0,0,0);}
    record Prepared(Permit p,Contact target){}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-300)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED);
        busy=true;connection=mage.field_13987;
        try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);clean(s,t);
            var a=authority.action(s,cue,k,step,t);
            if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||(k==Skill.PIN?a.point==null||a.target!=null:k==Skill.SHOCK?a.point!=null||a.target==null:a.point!=null||a.target!=null)||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            long now=world.method_8510();var owner=mage.method_5667();var plan=plan(s,a,t,now);if(plan==null||!plan.equals(plan(s,a,t,now)))return no(State.REFUSED);
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,plan.poles,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||!old.poles.equals(plan.poles)||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            if(k==Skill.PIN&&!authority.reservePin(s,a,a.point,t,t+240))return no(State.REFUSED);
            var pre=new ArrayList<Prepared>();double exact=(double)a.milliB*plan.pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            for(var c:plan.targets){var src=mage.method_48923().method_48802(mage);
                if(src.method_5526()!=mage||src.method_5529()!=mage||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)
                    ||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive
                    ||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c));}
            ops.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!plan.equals(plan(s,a,t,now))){revoke();return no(State.UNKNOWN);}
            if(k==Skill.PIN){var pole=new Pole(a.id,a.point,t+240,s,connection);if(!authority.pinSettled(s,a,pole,t)||!ledger.retains(cd,now)||!scope(s,t)){revoke();return no(State.UNKNOWN);}
                if(poles.size()==2)poles.removeFirst();poles.add(pole);return new Result(State.PLACED,0,poles.size(),0);}
            int hits=0;var eye=v(mage.method_33571());var look=v(mage.method_5828(1));boolean dual=plan.poles.size()==2;
            for(var i:pre){var c=i.target;var e=c.e;
                if(!scope(s,t)||!eye.equals(v(mage.method_33571()))||!look.equals(v(mage.method_5828(1)))||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||authority.classify(s,e,t)!=Classification.HOSTILE||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                if(k==Skill.SHOCK){if(!c.equals(direct(s,e,t))){revoke();return no(State.UNKNOWN);}}
                else{var b=body(e);var contact=dual?DreepyLaneContact.fluxBridgeContact(plan.lane,b.min(),b.max()):DreepyLaneContact.contact(plan.lane,b.min(),b.max());
                    if(contact==null||!contact.equals(c.at)||!ray(s,plan.lane.from(),c.at)||!ray(s,plan.lane.from(),plan.lane.to())){revoke();return no(State.UNKNOWN);}}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                var r=authority.settled(s,i.p,plan.pct,did,field,t);
                if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.permit!=i.p||r.source!=i.p.source||r.target!=e||r.tick!=t||r.amount!=amount||r.pct!=plan.pct||r.accepted!=did
                    ||r.field!=field||!r.electric||!r.noOtherProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss)hits++;}
            if(plan.magnet&&hits>0){var magnet=ledger.reserve(owner,s.root,MagnemitePolarCooldownLedger.Lane.MAGNET,now);
                if(magnet==null||!ledger.retains(magnet,now)||world.method_8510()!=now){revoke();return no(State.UNKNOWN);}}
            if(k==Skill.BRIDGE&&dual){if(!poles.equals(plan.poles)){revoke();return no(State.UNKNOWN);}poles.removeFirst();}
            return new Result(hits>0?State.HIT:k==Skill.BRIDGE?State.CONSUMED:State.MISS,hits,poles.size(),plan.pct);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    void cuePoles(int t){
        if(!live(t)||busy||poles.isEmpty())return;try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t)){poles.clear();return;}clean(s,t);
            if(t%10==0&&lastCue!=t){lastCue=t;var eye=v(mage.method_33571());for(var p:poles)if(ray(s,eye,p.point))world.method_14166(mage,class_2398.field_11207,false,p.point.x(),p.point.y(),p.point.z(),1,0,0,0,0);}}
        catch(RuntimeException|LinkageError ex){poles.clear();}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;poles.clear();}}
}
