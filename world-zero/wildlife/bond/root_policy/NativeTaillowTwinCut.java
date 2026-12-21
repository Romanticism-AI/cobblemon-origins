package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F060 actual two native base pulses, one positive hit per exact hostile, no Guts or alternate relic inferred. */
final class NativeTaillowTwinCut{
    static final int CAST=7,CD=280,INTERVAL=5;
    enum Step{AIM,FIRST,SECOND}
    enum State{OFF,REFUSED,WINDUP,FIRST,HIT,CONSUMED,UNKNOWN}
    enum Kind{HOSTILE,EXCLUDED,UNKNOWN}
    record Result(State state,int total){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean normalFlying){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&normalFlying;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}}
    record Action(UUID id,Object cue,Object classifier,int milliB,boolean exclusive,boolean noAlternateRelic){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&classifier!=null&&classifier==a.classifier&&milliB==a.milliB&&exclusive&&a.exclusive&&noAlternateRelic&&a.noAlternateRelic;}}
    record DamageMode(Object evaluator,boolean knownBase,NativeTaillowGuts.Bonus guts,boolean exactFormula){
        boolean same(DamageMode m){return m!=null&&evaluator!=null&&evaluator==m.evaluator&&knownBase==m.knownBase&&guts==m.guts&&exactFormula&&m.exactFormula;}}
    record Contact(PokemonEntity e,SolosisPressureBook.Key key,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float base,float extra,int pulse,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,PokemonEntity e,class_1282 source,float amount,int directBonus,int extraB,int pulse,int tick,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean flying,boolean noOtherProc){}
    record Pending(Object cue,Scope scope,Action action,Object connection,int due,TaillowTwinMask mask,TaillowTwinCooldownLedger.Reservation cooldown,int total){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        DamageMode damageMode(Scope s,Action a,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 src,float base,float extra,int pulse,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,float amount,int directBonus,int extraB,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 rogue;private final NativeRootBondEligibility eligibility;private final Authority authority;private final TaillowTwinCooldownLedger ledger;private final NativeTaillowGuts guts;
    private final IdentityHashMap<Object,Boolean> cues=new IdentityHashMap<>(),ops=new IdentityHashMap<>();private final Set<UUID> casts=new HashSet<>(),permits=new HashSet<>();private Pending pending;private boolean busy,retired;private Object connection;
    private NativeTaillowTwinCut(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,TaillowTwinCooldownLedger l,NativeTaillowGuts g){server=s;world=w;rogue=p;eligibility=e;authority=a;ledger=l;guts=g;}
    static NativeTaillowTwinCut candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,TaillowTwinCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        return candidateOnly(on,s,w,p,admitted,a,l,worldId,roots,catalog,null);}
    static NativeTaillowTwinCut candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,TaillowTwinCooldownLedger l,UUID worldId,Path roots,Path catalog,NativeTaillowGuts guts)throws IOException{
        if(!on)return new NativeTaillowTwinCut(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||guts!=null&&!guts.boundTo(s,w,p)||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F060 native base custody");
        return new NativeTaillowTwinCut(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,guts);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&rogue.method_37908()==world&&rogue.method_5805()&&!rogue.method_31481()
        &&rogue.field_13987!=null&&rogue.field_13987.method_32311()==rogue&&rogue.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(rogue.method_5667())==rogue;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||rogue.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,rogue,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,rogue,t,s.root);return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F060".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static boolean cone(V a,V b,double fx,double fz){if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>3.2*3.2||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(30))*n;}
    static int nominal(int b){return nominal(b,false,false);}
    static int nominal(int b,boolean guts,boolean extra){if(b<=0||b>1_000_000||extra&&!guts)return 0;return (int)((long)b*(82+(extra?25:0))*(guts?108:100)/10000);}
    private DamageMode mode(Scope s,Action a,int t){var m=authority.damageMode(s,a,t);if(m==null||m.evaluator==null||m.evaluator==a.classifier||m.evaluator==a.cue||!m.exactFormula||(m.knownBase!=(m.guts==null)))return null;
        if(m.knownBase)return guts==null||guts.read(t)==null?m:null;return guts!=null&&guts.retains(m.guts,t)?m:null;}
    private boolean modeExact(DamageMode m,Scope s,Action a,int t){return m!=null&&m.same(mode(s,a,t));}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,rogue)).method_17783()==class_239.class_240.field_1333;}
    private List<Contact> survey(Scope s,TaillowTwinMask mask,int t,V eye,float yaw){double d=Math.toRadians(yaw),fx=-Math.sin(d),fz=Math.cos(d);var bounds=box(eye,eye,3.2);if(!loaded(s,bounds))return null;
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(rogue,bounds,e->e instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var q=NativeBeldumPolarity.nearest(eye,body(e));if(q==null||!cone(eye,q,fx,fz)||!ray(s,eye,q))continue;
            var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;var key=new SolosisPressureBook.Key(e.method_5667(),e.getPokemon().getUuid(),e);if(!ids.add(key.entity())||!mons.add(key.pokemon()))return null;
            var prior=mask.prior(key);if(prior==TaillowTwinMask.Prior.ALIAS)return null;if(prior==TaillowTwinMask.Prior.HIT)continue;if(list.size()>=128)return null;list.add(new Contact(e,key,q));}
        list.sort(Comparator.comparing(c->c.key.entity()));return scope(s,t)?List.copyOf(list):null;}
    private static Result no(State s){return new Result(s,0);}
    Result cast(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||t>Integer.MAX_VALUE-CD)return no(State.OFF);
        if(pending!=null&&t>pending.due){if(pending.cooldown!=null){revoke();return no(State.UNKNOWN);}pending=null;}
        if(step==Step.AIM&&pending!=null||step!=Step.AIM&&(pending==null||pending.cue!=cue||pending.due!=t||(step==Step.FIRST)!=(pending.cooldown==null)))return no(State.REFUSED);
        busy=true;connection=rogue.field_13987;try{var s=authority.current(server,world,rogue,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);
            var a=authority.action(s,cue,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.classifier==null||a.classifier==cue||a.milliB<=0||a.milliB>1_000_000||!a.exclusive||!a.noAlternateRelic||!authority.accepted(s,a,cue,step,t) )return no(State.REFUSED);
            var mode=mode(s,a,t);if(mode==null)return no(State.REFUSED);
            var owner=rogue.method_5667();long now=world.method_8510();var eye=v(rogue.method_33571());float yaw=rogue.method_36454();if(!Float.isFinite(yaw))return no(State.REFUSED);
            if(step==Step.AIM){if(!ledger.ready(owner,TaillowTwinCooldownLedger.Lane.TWIN,now)||cues.containsKey(cue)||casts.contains(a.id))return no(State.REFUSED);
                var mask=new TaillowTwinMask();if(survey(s,mask,t,eye,yaw)==null)return no(State.REFUSED);pending=new Pending(cue,s,a,connection,t+CAST,mask,null,0);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a))return no(State.REFUSED);
            if(step==Step.SECOND&&!ledger.retains(old.cooldown,now)){revoke();return no(State.UNKNOWN);}
            if(step==Step.FIRST&&(!ledger.ready(owner,TaillowTwinCooldownLedger.Lane.TWIN,now)||cues.size()>=65536||casts.size()>=65536||cues.containsKey(cue)||casts.contains(a.id)))return no(State.REFUSED);
            int pulse=step==Step.FIRST?0:1;var targets=survey(s,old.mask,t,eye,yaw);if(targets==null||!targets.equals(survey(s,old.mask,t,eye,yaw)))return no(State.REFUSED);
            boolean empowered=mode.guts!=null;double exact=nominal(a.milliB,empowered,false)/1000d,upper=nominal(a.milliB,empowered,empowered&&old.total==0)/1000d;float base=(float)exact,extra=(float)upper;if(base>exact)base=Math.nextDown(base);if(extra>upper)extra=Math.nextDown(extra);if(base<=0||extra<base)return no(State.REFUSED);
            var work=new ArrayList<Permit>();for(var c:targets){var src=rogue.method_48923().method_48802(rogue);
                if(src.method_5526()!=rogue||src.method_5529()!=rogue||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,base,extra,pulse,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.base!=base||p.extra!=extra||p.pulse!=pulse||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||ops.put(p.operation,Boolean.TRUE)!=null||!authority.stillReserved(p,t))return no(State.REFUSED);work.add(p);}
            var cd=old.cooldown;if(step==Step.FIRST){cues.put(cue,Boolean.TRUE);casts.add(a.id);cd=ledger.reserve(owner,s.root,TaillowTwinCooldownLedger.Lane.TWIN,now);}
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!modeExact(mode,s,a,t)||!targets.equals(survey(s,old.mask,t,eye,yaw))){revoke();return no(State.UNKNOWN);}
            int total=old.total;for(var p:work){var c=p.contact;var e=c.e;
                if(!scope(s,t)||!modeExact(mode,s,a,t)||!eye.equals(v(rogue.method_33571()))||yaw!=rogue.method_36454()||!wild(e)||!c.key.pokemon().equals(e.getPokemon().getUuid())||authority.classify(s,e,t)!=Kind.HOSTILE||!authority.stillReserved(p,t)||!c.at.equals(NativeBeldumPolarity.nearest(eye,body(e)))||!ray(s,eye,c.at)){revoke();return no(State.UNKNOWN);}
                int extraB=empowered&&total==0?25:0;int directBonus=empowered?8:0;float amount=extraB==25?extra:base;
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}boolean accepted=e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}boolean miss=!accepted&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(accepted,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                var r=authority.settled(s,p,amount,directBonus,extraB,accepted,field,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.classifier||r.permit!=p||r.e!=e||r.source!=p.source||r.amount!=amount||r.directBonus!=directBonus||r.extraB!=extraB||r.pulse!=pulse||r.tick!=t||r.accepted!=accepted||r.field!=field||!r.flying||!r.noOtherProc||!scope(s,t)||!ledger.retains(cd,now)||!old.mask.settle(c.key,!miss)){revoke();return no(State.UNKNOWN);}
                if(!miss)total++;}
            if(step==Step.FIRST){pending=new Pending(cue,s,a,connection,t+INTERVAL,old.mask,cd,total);return new Result(State.FIRST,total);}
            return new Result(total>0?State.HIT:State.CONSUMED,total);
        }catch(IOException|RuntimeException|LinkageError e){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&rogue==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
