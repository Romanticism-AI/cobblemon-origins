package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F056 actual Signal mark, Rake and exact motion-qualified Pursuit; native temporary Static Coat. */
final class NativeShinxPursuit{
    enum Skill{SIGNAL(3,160,11,ShinxPursuitCooldownLedger.Lane.SIGNAL),RAKE(3,80,3,ShinxPursuitCooldownLedger.Lane.RAKE),PURSUIT(7,300,4,ShinxPursuitCooldownLedger.Lane.PURSUIT);
        final int cast,cd;final double range;final ShinxPursuitCooldownLedger.Lane lane;Skill(int c,int d,double r,ShinxPursuitCooldownLedger.Lane l){cast=c;cd=d;range=r;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,int pct){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Object fight,boolean electric,boolean inCombat){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&fight!=null&&electric&&inCombat;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&fight==s.fight;}}
    record Action(UUID id,Object cue,Skill k,PokemonEntity target,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit p,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,
                   boolean electric,boolean noProc){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    record Mark(UUID id,Contact target,Scope scope,Object connection,int since,int expires){}
    record Speed(Scope scope,Object connection,NativeF056StaticAttribute.Lease physical,int until,int last){}
    record SpeedReceipt(Object observer,Permit permit,NativeF056StaticAttribute.Lease lease,int tick,int until,boolean exclusive){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        ShinxPursuitGround.Tick motion(Scope scope,Mark mark,int t);
        boolean markSettled(Scope scope,Permit exact,Mark mark,int t);
        boolean reserveSpeed(Scope scope,Action action,class_1324 attr,int t,int until);
        boolean exclusiveSpeed(Scope scope,class_1324 attr,int t);
        SpeedReceipt speedSettled(Scope scope,Permit exact,NativeF056StaticAttribute.Lease lease,int t,int until);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 rogue;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final ShinxPursuitCooldownLedger ledger;private final NativeTeleportReceipt correction;private final ShinxPursuitGround motion=new ShinxPursuitGround();
    private Pending pending;private Mark mark;private int markTick=-1,lastCue=-1;private NativeTeleportReceipt.State prior;private Speed speed;private NativeF056StaticAttribute.Lease cleanup;private Object connection;private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>();
    private NativeShinxPursuit(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,ShinxPursuitCooldownLedger l,NativeTeleportReceipt c){
        server=s;world=w;rogue=p;eligibility=e;authority=a;ledger=l;correction=c;}
    static NativeShinxPursuit candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,ShinxPursuitCooldownLedger l,UUID worldId,
        Path roots,Path catalog)throws IOException{
        if(!on)return new NativeShinxPursuit(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F056 native combat custody");
        return new NativeShinxPursuit(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&rogue.method_37908()==world&&rogue.method_5805()&&!rogue.method_31481()
        &&rogue.field_13987!=null&&rogue.field_13987.method_32311()==rogue&&rogue.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(rogue.method_5667())==rogue;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||rogue.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,rogue,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,rogue,t,s.root);return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F056".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int percent(Skill k,boolean eligible){return k==null?0:k==Skill.SIGNAL?70:k==Skill.RAKE?(eligible?120:95):eligible?170:145;}
    private boolean ground(){return rogue.method_24828()&&!rogue.method_5765()&&!rogue.method_5799()&&rogue.method_5854()==null;}
    private void clearMark(){mark=null;markTick=-1;prior=null;motion.clear();}
    private boolean marked(Contact c){return mark!=null&&c!=null&&mark.target.e==c.e&&mark.target.entity.equals(c.entity)&&mark.target.pokemon.equals(c.pokemon);}
    private void cleanupOwned(){if(cleanup==null)return;try{if(!NativeF056StaticAttribute.owns(cleanup)){cleanup=null;return;}NativeF056StaticAttribute.remove(cleanup);if(!NativeF056StaticAttribute.owns(cleanup))cleanup=null;}catch(RuntimeException|LinkageError ignored){}}
    private boolean clearSpeed(){if(speed!=null){cleanup=speed.physical;speed=null;}cleanupOwned();return cleanup==null;}
    private boolean speedTick(Scope s,int t){if(speed==null)return cleanup==null;
        if(t<speed.last||t>speed.last+1||t>=speed.until||speed.connection!=rogue.field_13987||!speed.scope.same(s)||rogue.method_5996(class_5134.field_23719)!=speed.physical.nativeAttribute()||!NativeF056StaticAttribute.owns(speed.physical)||!authority.exclusiveSpeed(s,speed.physical.nativeAttribute(),t))return clearSpeed();
        speed=new Speed(speed.scope,speed.connection,speed.physical,speed.until,t);return true;}
    private void markTick(Scope s,int t){
        if(mark==null)return;var prey=mark.target.e;if(t>=mark.expires||mark.connection!=rogue.field_13987||!mark.scope.same(s)||!wild(prey)||!mark.target.pokemon.equals(prey.getPokemon().getUuid())||!s.room.contains(v(prey.method_19538()))){clearMark();return;}var kind=authority.classify(s,prey,t);if(kind==null||kind==Kind.UNKNOWN||kind==Kind.EXCLUDED){clearMark();return;}
        if(t!=markTick){if(t!=markTick+1||t-mark.since>80||!ground()||!NativeTeleportReceipt.sameIdle(prior,correction.read(rogue.field_13987))){motion.clear();prior=null;}
            else{var proof=authority.motion(s,mark,t);var here=v(rogue.method_19538());var target=v(prey.method_19538());if(proof==null||proof.mark()!=mark||proof.t()!=t||!here.equals(proof.post())||!target.equals(proof.prey())||!motion.advance(proof)||!NativeTeleportReceipt.sameIdle(prior,correction.read(rogue.field_13987))){motion.clear();prior=null;}}
            markTick=t;}
        if(t%10==0&&lastCue!=t){var point=NativeBeldumPolarity.nearest(v(rogue.method_33571()),body(prey));if(point!=null&&ray(s,v(rogue.method_33571()),point)){lastCue=t;world.method_14166(rogue,class_2398.field_11207,false,point.x(),point.y(),point.z(),1,0,0,0,0);}}
    }
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;busy=true;connection=rogue.field_13987;
        try{if(retired){cleanupOwned();return false;}if(!live(t)){clearMark();if(!clearSpeed())revoke();return false;}var s=authority.current(server,world,rogue,t);
            if(!scope(s,t)||!owned(s,t)){clearMark();if(!clearSpeed())revoke();return false;}if(!speedTick(s,t)){revoke();return false;}markTick(s,t);return true;}
        catch(RuntimeException|LinkageError e){revoke();return false;}finally{busy=false;connection=null;}}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,rogue))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(Scope s,PokemonEntity e,int t,double range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(rogue.method_33571());var d=v(rogue.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(rogue,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
    private Contact survey(Scope s,Action a,int t){return direct(s,a.target,t,a.k.range);}
    private record Prepared(Permit p,Contact target){}
    private static Result no(State s){return new Result(s,0,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-300||!advance(t))return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED);
        busy=true;connection=rogue.field_13987;
        try{var s=authority.current(server,world,rogue,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||a.target==null||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return no(State.REFUSED);
            long now=world.method_8510();var owner=rogue.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection);return new Result(State.WINDUP,0,0);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            boolean own=marked(target),enhance=k==Skill.RAKE&&own;if(k==Skill.PURSUIT&&own&&t-mark.since<=80){var result=motion.qualifies(mark,v(rogue.method_19538()),v(target.e.method_19538()),t);if(result==null)return no(State.REFUSED);enhance=result;}
            int pct=percent(k,enhance);double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            boolean coat=own&&ledger.ready(owner,ShinxPursuitCooldownLedger.Lane.STATIC,now);class_1324 attr=null;
            if(coat){attr=rogue.method_5996(class_5134.field_23719);if(attr==null||speed!=null||cleanup!=null||attr.method_6199(NativeF056StaticAttribute.id())!=null||attr.method_6199(NativeF042RallyAttribute.id())!=null||attr.method_6199(NativeF060GutsAttribute.id())!=null
                ||!authority.exclusiveSpeed(s,attr,t)||!authority.reserveSpeed(s,a,attr,t,t+40))return no(State.REFUSED);}
            var src=rogue.method_48923().method_48802(rogue);
            if(src.method_5526()!=rogue||src.method_5529()!=rogue||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
            var p=authority.reserve(s,a,target,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=target||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive
                ||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
            permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);ops.put(cue,Boolean.TRUE);
            var cd=ledger.reserve(owner,s.root,k.lane,now);if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!target.equals(survey(s,a,t))||own!=marked(target)||!authority.stillReserved(p,t)){revoke();return no(State.UNKNOWN);}
            ShinxPursuitCooldownLedger.Reservation staticDebit=null;if(coat){staticDebit=ledger.reserve(owner,s.root,ShinxPursuitCooldownLedger.Lane.STATIC,now);if(staticDebit==null||!ledger.retains(staticDebit,now)){revoke();return no(State.UNKNOWN);}}
            var e=target.e;var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
            boolean did=e.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            if(field==null){revoke();return no(State.UNKNOWN);}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
            if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
            var r=authority.settled(s,p,pct,did,field,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.classifier||r.p!=p||r.source!=src||r.target!=e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did||r.field!=field||!r.electric||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            if(miss){if(staticDebit!=null&&!ledger.releaseMiss(staticDebit,now)){revoke();return no(State.UNKNOWN);}return new Result(State.CONSUMED,0,pct);}
            if(coat){if(!ledger.retains(staticDebit,now)||rogue.method_5996(class_5134.field_23719)!=attr||!authority.exclusiveSpeed(s,attr,t)){revoke();return no(State.UNKNOWN);}
                var effect=NativeF056StaticAttribute.add(attr,12);if(effect.result()!=NativeF056StaticAttribute.Result.APPLIED){cleanup=effect.lease();revoke();return no(State.UNKNOWN);}
                speed=new Speed(s,connection,effect.lease(),t+40,t);var sr=authority.speedSettled(s,p,effect.lease(),t,t+40);
                if(sr==null||sr.observer==null||sr.observer==p.operation||sr.observer==a.classifier||sr.permit!=p||sr.lease!=effect.lease()||sr.tick!=t||sr.until!=t+40||!sr.exclusive||!NativeF056StaticAttribute.owns(effect.lease())||!scope(s,t)){revoke();return no(State.UNKNOWN);}}
            if(k==Skill.SIGNAL){clearMark();if(after.worldHealth()>0&&wild(e)){var current=new Mark(a.id,target,s,connection,t,t+120);
                if(!authority.markSettled(s,p,current,t)||!scope(s,t)){revoke();return no(State.UNKNOWN);}mark=current;markTick=t;prior=correction.read(rogue.field_13987);motion.clear();if(ground()&&NativeTeleportReceipt.idle(prior))motion.begin(mark,v(rogue.method_19538()),t);}
            }else if(k==Skill.PURSUIT&&enhance||own&&after.worldHealth()==0)clearMark();
            return new Result(State.HIT,1,pct);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&rogue==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;clearMark();clearSpeed();}}
}
