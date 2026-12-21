package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.FletchlingGaleWings.Affinity;
/** OFF F042 base Gale Peck/Closing Pass; empowered tier only exact rolling ground proof and saved-world Gale custody. */
final class NativeFletchlingDirect{
    enum Skill{PECK(4,100,11,FletchlingRallyLedger.Lane.PECK),PASS(8,300,12,FletchlingRallyLedger.Lane.PASS);
        final int cast,cd,range;final FletchlingRallyLedger.Lane lane;Skill(int c,int d,int r,FletchlingRallyLedger.Lane l){cast=c;cd=d;range=r;lane=l;}}
    enum Step{AIM,FINISH}
    enum Tier{BASE,GALE_PECK,MATCHED_PASS}
    enum State{OFF,REFUSED,WINDUP,HIT,MISS,UNKNOWN}
    record Result(State state,Tier tier){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Affinity affinity,
                 class_1799 feet,boolean independentlyBaseFeet){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null
            &&room.collider()!=null&&(affinity==Affinity.NORMAL||affinity==Affinity.FLYING)&&feet!=null&&independentlyBaseFeet;}
        boolean rootSame(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)
            &&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity;}
        boolean same(Scope s){return rootSame(s)&&feet==s.feet;}}
    record Action(UUID id,Object cue,Skill skill,PokemonEntity target,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Receipt(Object observer,Action action,class_1282 source,PokemonEntity target,int tick,Tier tier,float amount,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,boolean flying,boolean noAdditionalProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 h,int t);
        Action action(Scope s,Object cue,Skill skill,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        boolean hostile(Scope s,PokemonEntity e,int t);
        boolean reserve(Scope s,Action a,class_1282 src,Tier tier,float amount,int tick);
        Receipt settled(Scope s,Action a,class_1282 src,Tier tier,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,int tick);
    }
    private record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    private record Peck(Scope scope,Object connection,PokemonEntity target,UUID entity,UUID pokemon,int tick,NativeWildDamageEvidence.Evidence proof){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final FletchlingRallyLedger ledger;private final NativeFletchlingGroundMotion motion;private final IdentityHashMap<Object,Boolean> spent=new IdentityHashMap<>();
    private Pending pending;private Peck peck;private Object connection;private boolean busy,retired;
    private NativeFletchlingDirect(MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility e,Authority a,FletchlingRallyLedger l,NativeFletchlingGroundMotion m){
        server=s;world=w;hunter=h;eligibility=e;authority=a;ledger=l;motion=m;}
    static NativeFletchlingDirect candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,
        FletchlingRallyLedger ledger,UUID worldId,NativeFletchlingGroundMotion motion,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeFletchlingDirect(null,null,null,null,null,null,null);
        if(s==null||w==null||h==null||admitted==null||a==null||ledger==null||!ledger.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||h.method_37908()!=w
            ||motion!=null&&!motion.boundTo(s,w,h)||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing independent F042 direct native scope");
        return new NativeFletchlingDirect(s,w,h,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,ledger,motion);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world&&hunter.method_5805()&&!hunter.method_31481()
        &&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    private boolean scope(Scope s,int t){return live(t)&&hunter.field_13987==connection&&s!=null&&s.valid()&&s.same(authority.current(server,world,hunter,t))
        &&hunter.method_31548().method_7372(0)==s.feet;}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,hunter,t,s.root);return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F042".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private boolean target(Scope s,PokemonEntity e,int t){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0&&authority.hostile(s,e,t);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private V contact(Scope s,PokemonEntity e,int t,int range){
        if(!target(s,e,t))return null;var eye=v(hunter.method_33571());var d=v(hunter.method_5828(1));var b=e.method_5829();
        var p=NativeVanilliteIceBeam.contact(eye,d,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),range);
        if(p==null||!s.room.contains(eye)||!s.room.contains(p)||eye.distance2(p)<=1e-12)return null;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(p.x(),p.z()))return null;
        for(int x=(int)Math.floor(Math.min(eye.x(),p.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),p.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(eye.z(),p.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),p.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return null;
        var box=new class_238(Math.min(eye.x(),p.x())-.001,Math.min(eye.y(),p.y())-.001,Math.min(eye.z(),p.z())-.001,Math.max(eye.x(),p.x())+.001,Math.max(eye.y(),p.y())+.001,Math.max(eye.z(),p.z())+.001);
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(hunter,box,x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(p.x(),p.y(),p.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter))
            .method_17783()==class_239.class_240.field_1333?p:null;
    }
    private FletchlingVoluntaryGroundRoute.Scope motionScope(Scope s){return new FletchlingVoluntaryGroundRoute.Scope(world,hunter,connection,s.session,hunter.method_5667(),s.life,s.room.generation(),s.profile,s.bond,s.root);}
    static boolean qualifies(FletchlingGaleWings.Route a,FletchlingGaleWings.Route b,int earliest,int t,double required,Object actor,Object life,Object room){
        return a!=null&&b!=null&&a.equals(b)&&a.evaluator()!=null&&a.evaluator()==b.evaluator()&&a.actor()==actor&&a.life()==life&&a.room()==room
            &&a.began()>=Math.max(0,earliest)&&a.began()<a.end()&&a.end()==t&&a.sampled()==t&&Double.isFinite(a.voluntaryDistance())&&a.voluntaryDistance()>=required
            &&a.continuous()&&a.allGround()&&!a.disqualifiedMovement();}
    private boolean ground(Scope s,int earliest,int t,double required){
        if(motion==null)return false;var m=motionScope(s);var a=motion.read(m,Math.max(0,earliest),t);var b=motion.read(m,Math.max(0,earliest),t);
        return qualifies(a,b,earliest,t,required,hunter,s.life,s.room.generation());}
    static int nominalMilli(int b,Skill k,Tier tier){
        if(b<=0||b>1_000_000||k==null||tier==null||k==Skill.PECK&&tier==Tier.MATCHED_PASS||k==Skill.PASS&&tier==Tier.GALE_PECK)return 0;
        return (int)((long)b*(k==Skill.PECK?(tier==Tier.GALE_PECK?125:110):(tier==Tier.MATCHED_PASS?165:125))/100);}
    private static float amount(int b,Skill k,Tier tier){double n=nominalMilli(b,k,tier)/1000d;float f=(float)n;return f>n?Math.nextDown(f):f;}
    private static Result no(State s){return new Result(s,null);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-300)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(peck!=null&&(t-peck.tick>=80||peck.connection!=hunter.field_13987))peck=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=hunter.field_13987;
        try{
            var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);if(peck!=null&&!peck.scope.rootSame(s))peck=null;
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.skill!=k||a.milliB<=0||a.milliB>1_000_000
                ||a.classifier==null||a.classifier==cue||a.classifier==a.target||!a.exclusive||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var p=contact(s,a.target,t,k.range);if(p==null||!p.equals(contact(s,a.target,t,k.range)))return no(State.REFUSED);
            long now=world.method_8510();var account=hunter.method_5667();
            if(step==Step.AIM){if(!ledger.ready(account,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||spent.size()>=65536||spent.containsKey(cue))return no(State.REFUSED);
            Tier tier=k==Skill.PECK&&ledger.ready(account,FletchlingRallyLedger.Lane.GALE,now)&&ground(s,t-40,t,3)?Tier.GALE_PECK:
                k==Skill.PASS&&peck!=null&&peck.target==a.target&&peck.entity.equals(a.target.method_5667())&&peck.pokemon.equals(a.target.getPokemon().getUuid())&&peck.proof.confirmedTarget(world,a.target,peck.tick)&&ground(s,peck.tick,t,2)?Tier.MATCHED_PASS:Tier.BASE;
            var src=hunter.method_48923().method_48802(hunter);float dmg=amount(a.milliB,k,tier);
            if(src.method_5526()!=hunter||src.method_5529()!=hunter||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)
                ||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116)||!authority.reserve(s,a,src,tier,dmg,t))return no(State.REFUSED);
            spent.put(cue,Boolean.TRUE);var cd=ledger.reserve(account,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!p.equals(contact(s,a.target,t,k.range))){revoke();return no(State.UNKNOWN);}
            var before=NativeWildDamageEvidence.observe(world,a.target,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
            boolean did=a.target.method_5643(src,dmg);var after=NativeWildDamageEvidence.observe(world,a.target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            if(field==null){revoke();return no(State.UNKNOWN);}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
            if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),dmg)){revoke();return no(State.UNKNOWN);}
            var r=authority.settled(s,a,src,tier,dmg,did,field,t);
            if(r==null||r.observer==null||r.observer==cue||r.observer==a.classifier||r.action!=a||r.source!=src||r.target!=a.target||r.tick!=t||r.tier!=tier||r.amount!=dmg||r.accepted!=did
                ||r.field!=field||!r.flying||!r.noAdditionalProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            if(miss)return no(State.MISS);
            if(tier==Tier.GALE_PECK){var gale=ledger.reserve(account,s.root,FletchlingRallyLedger.Lane.GALE,now);
                if(gale==null||!ledger.retains(gale,now)||world.method_8510()!=now){revoke();return no(State.UNKNOWN);}}
            if(k==Skill.PECK)peck=target(s,a.target,t)?new Peck(s,connection,a.target,a.target.method_5667(),a.target.getPokemon().getUuid(),t,field):null;
            else if(tier==Tier.MATCHED_PASS)peck=null;
            return new Result(State.HIT,tier);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 h){return !retired&&server!=null&&server==s&&world==w&&hunter==h;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;peck=null;}}
}
