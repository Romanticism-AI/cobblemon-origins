package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F085 native Pit Marker / Arena Trap / Jaw Signal / Sand Tomb, no forced movement. */
final class NativeTrapinchPit{
    enum Skill{PIT(7,200,SouthernDirectCooldownLedger.Lane.PIT_MARKER),JAW(8,180,SouthernDirectCooldownLedger.Lane.JAW_SIGNAL),TOMB(11,360,SouthernDirectCooldownLedger.Lane.SAND_TOMB);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,PIT,ENTRY,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int hits,int pitUntil,boolean marked){}
    record Target(UUID entity,UUID pokemon,PokemonEntity original){boolean same(Target k){return k!=null&&original==k.original&&entity.equals(k.entity)&&pokemon.equals(k.pokemon);}}
    record Pit(UUID id,V point,int armed,int until){}
    private record Mark(Target target,int until){}
    record Move(UUID id,Object callback,PokemonEntity original,V from,V to,Kind kind,int tick,boolean continuousNativeSweep){}
    record Action(UUID id,Object cue,Skill skill,V point,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(skill==Skill.PIT?point!=null&&point.valid():point==null)&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(point,a.point)&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(Target target,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,boolean ground,boolean noProc){}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,int due,Object connection){}
    static final class SandPlan{
        private final NativeTrapinchPit bank;private final NativeSouthernDirect.Scope scope;private final Target target;private final Mark mark;private final boolean consume;private final int tick;
        private SandPlan(NativeTrapinchPit b,NativeSouthernDirect.Scope s,Target target,Mark mark,boolean consume,int t){bank=b;scope=s;this.target=target;this.mark=mark;this.consume=consume;tick=t;}
        int bonus(){return consume?30:0;}
    }
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        Move movement(NativeSouthernDirect.Scope s,Object exactCallback,int t);
        boolean exclusive(NativeSouthernDirect.Scope s,NativeF023SlowLeaseBank bank,int t);
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;
    private Pending pending;private Pit pit;private boolean retreatExtended;private Mark mark;private Object connection,boundConnection;private NativeSouthernDirect.Scope bound;private int last=-1,lastVisual=-1;private boolean busy,retired;
    private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>()),movements=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>(),moves=new HashSet<>();
    private final Map<UUID,Target> entered=new HashMap<>();private final Set<PokemonEntity> enteredObjects=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> enteredPokemon=new HashSet<>();
    private NativeTrapinchPit(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeF023SlowLeaseBank b){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;bank=b;}
    static NativeTrapinchPit candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeTrapinchPit(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F085 native Pit custody");
        return new NativeTrapinchPit(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank);}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.TRAPINCH&&s.same(authority.current(server,world,actor,t))&&authority.exclusive(s,bank,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F085".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private void clearPit(){pit=null;retreatExtended=false;entered.clear();enteredObjects.clear();enteredPokemon.clear();}
    private void clear(){pending=null;clearPit();mark=null;bound=null;boundConnection=null;}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-360){clear();return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){clear();bound=s;boundConnection=connection;}last=t;
            if(pit!=null&&(t>=pit.until||!legal(s,pit.point)))clearPit();
            if(mark!=null&&(t>=mark.until||!wild(mark.target.original)))mark=null;
            if(pit!=null&&t%10==0&&lastVisual!=t){lastVisual=t;var eye=v(actor.method_33571());for(int i=0;i<12;i++){double rad=i*Math.PI/6;var q=new V(pit.point.x()+2.4*Math.cos(rad),pit.point.y()+.1,pit.point.z()+2.4*Math.sin(rad));if(eye.distance2(q)<=144&&ray(s,eye,q))world.method_14166(actor,class_2398.field_22247,false,q.x(),q.y(),q.z(),1,0,0,0,0);}}
            return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;connection=null;}}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private Target target(PokemonEntity e){return wild(e)?new Target(e.method_5667(),e.getPokemon().getUuid(),e):null;}
    static boolean enters(V center,V from,V to,double bodyRadius){
        if(center==null||from==null||to==null||!center.valid()||!from.valid()||!to.valid()||!Double.isFinite(bodyRadius)||bodyRadius<=0||bodyRadius>2||Math.abs(from.y()-center.y())>1||Math.abs(to.y()-center.y())>1)return false;
        double r=2.4+bodyRadius,ax=from.x()-center.x(),az=from.z()-center.z(),dx=to.x()-from.x(),dz=to.z()-from.z(),n=dx*dx+dz*dz;
        if(n<=1e-12||ax*ax+az*az<=r*r)return false;double t=Math.max(0,Math.min(1,-(ax*dx+az*dz)/n)),x=ax+t*dx,z=az+t*dz;return x*x+z*z<=r*r;}
    static int slow(Kind k,boolean tomb){return k==Kind.NORMAL?tomb?22:20:k==Kind.ELITE?tomb?10:9:0;}
    static int duration(Kind k,boolean tomb){return k==Kind.NORMAL?tomb?40:30:k==Kind.ELITE?20:0;}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private boolean legal(NativeSouthernDirect.Scope s,V p){if(p==null||!p.valid())return false;var b=new class_238(p.x()-.25,p.y()+.05,p.z()-.25,p.x()+.25,p.y()+1.85,p.z()+.25);
        if(!loaded(s,b)||world.method_20812(actor,b).iterator().hasNext())return false;
        for(int x=(int)Math.floor(b.field_1323);x<=(int)Math.floor(b.field_1320);x++)for(int y=(int)Math.floor(b.field_1322);y<=(int)Math.floor(b.field_1325);y++)for(int z=(int)Math.floor(b.field_1321);z<=(int)Math.floor(b.field_1324);z++)if(!world.method_8320(new class_2338(x,y,z)).method_26227().method_15769())return false;
        var top=new V(p.x(),p.y()+.1,p.z());var bottom=new V(p.x(),p.y()-.25,p.z());return loaded(s,box(top,bottom,0))&&world.method_17742(new class_3959(new class_243(top.x(),top.y(),top.z()),new class_243(bottom.x(),bottom.y(),bottom.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1332;}
    private boolean visible(NativeSouthernDirect.Scope s,V point){var eye=v(actor.method_33571());return eye.distance2(point)<=144&&legal(s,point)&&ray(s,eye,new V(point.x(),point.y()+.1,point.z()));}
    Result entry(Object callback,int t){
        if(callback==null||!advance(t)||busy||pit==null||t<pit.armed)return no(State.REFUSED);busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);var m=authority.movement(s,callback,t);
            if(!scope(s,t)||!owned(s,t)||m==null||m.id==null||m.id.equals(new UUID(0,0))||m.callback!=callback||m.tick!=t||!m.continuousNativeSweep||m.from==null||m.to==null||m.from.distance2(m.to)>16||!s.room().contains(m.from)||!s.room().contains(m.to)||!wild(m.original)||!m.to.equals(v(m.original.method_19538()))||m.kind==null||m.kind==Kind.UNKNOWN||m.kind==Kind.EXCLUDED||m.kind!=authority.classify(s,m.original,t))return no(State.REFUSED);
            var k=target(m.original);var hit=v(m.original.method_33571());
            if(k==null||!visible(s,pit.point)||!ray(s,v(actor.method_33571()),hit)||!ray(s,new V(pit.point.x(),pit.point.y()+.1,pit.point.z()),hit)||!enters(pit.point,m.from,m.to,m.original.method_17681()/2))return no(State.REFUSED);
            if(moves.size()>=65536||movements.size()>=65536||entered.size()>=128){retired=true;clear();return no(State.UNKNOWN);}
            if(!moves.add(m.id)||!movements.add(callback)||entered.containsKey(k.entity)||enteredObjects.contains(k.original)||enteredPokemon.contains(k.pokemon))return no(State.REFUSED);
            entered.put(k.entity,k);enteredObjects.add(k.original);enteredPokemon.add(k.pokemon);
            if(slow(m.kind,false)>0){var attr=m.original.method_5996(class_5134.field_23719);if(attr==null){retired=true;clear();return no(State.UNKNOWN);}
                var target=new NativeF023SlowLeaseBank.Target(world,m.original,k.entity,s.room().generation(),attr,true);var r=bank.apply(NativeF023SlowLeaseBank.Source.F085_PIT_MARKER,target,slow(m.kind,false),duration(m.kind,false),t);
                if(r!=NativeF023SlowLeaseBank.Result.APPLIED&&r!=NativeF023SlowLeaseBank.Result.KEPT){retired=true;clear();return no(State.UNKNOWN);}}
            long now=world.method_8510();var u=actor.method_5667();if(mark==null&&ledger.ready(u,SouthernDirectCooldownLedger.Lane.ARENA_TRAP,now)){
                var cd=ledger.reserve(u,s.root(),SouthernDirectCooldownLedger.Lane.ARENA_TRAP,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)){retired=true;clear();return no(State.UNKNOWN);}mark=new Mark(k,t+100);}
            return no(State.ENTRY);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    static int sandBonus(boolean marked,double range2){return marked&&Double.isFinite(range2)&&range2>=49?30:0;}
    SandPlan sandPlan(MinecraftServer server,class_3218 world,class_3222 actor,NativeSouthernDirect.Scope s,PokemonEntity e,double range2,int t){
        if(this.server!=server||this.world!=world||this.actor!=actor||s==null||!Double.isFinite(range2)||range2<0||!advance(t)||bound==null||!bound.same(s))return null;
        var k=target(e);return k==null?null:new SandPlan(this,s,k,mark,sandBonus(mark!=null&&mark.target.same(k),range2)>0,t);}
    boolean still(SandPlan p,NativeSouthernDirect.Scope s,PokemonEntity e,double range2,int t){
        if(p==null||p.bank!=this||p.tick!=t)return false;var n=sandPlan(server,world,actor,s,e,range2,t);return n!=null&&p.scope.same(n.scope)&&p.target.same(n.target)&&p.mark==n.mark&&p.consume==n.consume;}
    boolean settle(SandPlan p,NativeSouthernDirect.Scope s,NativeWildDamageEvidence.Evidence field,int t){
        if(p==null||p.bank!=this||p.tick!=t||field==null||!field.confirmedTarget(world,p.target.original,t)||!scope(s,t)||!p.scope.same(s)||p.mark!=mark)return false;
        if(p.consume)mark=null;else if(mark!=null&&!wild(mark.target.original))mark=null;return true;}
    private Contact contact(NativeSouthernDirect.Scope s,PokemonEntity e,V eye,V center,double radius,int t){
        var k=target(e);if(k==null)return null;var p=NativeBeldumPolarity.nearest(center,body(e));if(p==null||center.distance2(p)>radius*radius||!ray(s,eye,p)||!ray(s,center,p))return null;
        var kind=authority.classify(s,e,t);return kind==Kind.EXCLUDED?null:new Contact(k,kind==null?Kind.UNKNOWN:kind,p);}
    private List<Contact> survey(NativeSouthernDirect.Scope s,V eye,V center,double radius,int t){var b=box(center,center,radius);if(!loaded(s,b))return null;var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(actor,b,e->e instanceof PokemonEntity)){var c=contact(s,(PokemonEntity)any,eye,center,radius,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN||out.size()>=128||!ids.add(c.target.entity)||!mons.add(c.target.pokemon))return null;out.add(c);}out.sort(Comparator.comparing(c->c.target.entity));return scope(s,t)?List.copyOf(out):null;}
    private record Prepared(Permit p,Contact c,NativeF023SlowLeaseBank.Target target){}
    record RetreatView(NativeTrapinchPit issuer,NativeSouthernDirect.Scope scope,Pit exact,boolean extended,int tick){}
    enum RetreatResult{ABSENT,ALREADY,NOT_VISIBLE,EXTENDED,REFUSED}
    RetreatView retreatView(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){
        if(server!=s||world!=w||actor!=p||busy||!live(t)||last!=t||bound==null||!bound.same(expected)||!scope(expected,t)||pit!=null&&(t>=pit.until||!legal(expected,pit.point)))return null;
        return new RetreatView(this,bound,pit,retreatExtended,t);}
    RetreatResult extendRetreat(RetreatView v,NativeSouthernPaceStep.RetreatMotion motion,int t){
        if(v==null||v.issuer!=this||v.tick!=t||motion==null||!motion.current(server,world,actor,v.scope,t)||!live(t)||busy||bound==null||!bound.same(v.scope)||!scope(v.scope,t)||pit!=v.exact||retreatExtended!=v.extended)return RetreatResult.REFUSED;
        if(pit==null)return RetreatResult.ABSENT;if(retreatExtended)return RetreatResult.ALREADY;
        if(!visible(v.scope,pit.point))return RetreatResult.NOT_VISIBLE;
        if(pit.until>Integer.MAX_VALUE-20||t>=pit.until)return RetreatResult.REFUSED;pit=new Pit(pit.id,pit.point,pit.armed,pit.until+20);retreatExtended=true;return RetreatResult.EXTENDED;}
    private Result no(State s){return new Result(s,0,pit==null?0:pit.until,mark!=null);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-360||!advance(t))return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);var a=authority.action(s,cue,k,step,t);
            if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||k==Skill.PIT&&!visible(s,a.point))return no(State.REFUSED);
            long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||cues.contains(cue)||casts.contains(a.id))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||cues.size()>=65536||cues.contains(cue)||casts.size()>=65536||casts.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            if(k==Skill.PIT){cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!visible(s,a.point)){retired=true;clear();return no(State.UNKNOWN);}
                clearPit();pit=new Pit(a.id,a.point,t+12,t+120);return no(State.PIT);}
            var eye=v(actor.method_33571());var feet=v(actor.method_19538());var original=pit;boolean use=original!=null&&visible(s,original.point);
            var center=use?new V(original.point.x(),original.point.y()+.1,original.point.z()):new V(feet.x(),feet.y()+.1,feet.z());
            double radius=k==Skill.JAW?2.5:use?3:2;int pct=k==Skill.JAW?100:165;
            var candidates=survey(s,eye,center,radius,t);if(candidates==null||!candidates.equals(survey(s,eye,center,radius,t)))return no(State.REFUSED);
            double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);var prepared=new ArrayList<Prepared>();
            for(var c:candidates){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);
                NativeF023SlowLeaseBank.Target control=null;if(k==Skill.TOMB&&slow(c.kind,true)>0){var attr=c.target.original.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);control=new NativeF023SlowLeaseBank.Target(world,c.target.original,c.target.entity,s.room().generation(),attr,true);if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F085_SAND_TOMB,control,slow(c.kind,true),duration(c.kind,true),t))return no(State.REFUSED);}
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||ops.contains(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);ops.add(p.operation);prepared.add(new Prepared(p,c,control));}
            cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||original!=pit||use&&!visible(s,original.point)||!eye.equals(v(actor.method_33571()))||!candidates.equals(survey(s,eye,center,radius,t))){retired=true;clear();return no(State.UNKNOWN);}
            if(k==Skill.TOMB)clearPit();
            int hits=0;
            for(var q:prepared){var c=q.c;var p=q.p;var e=c.target.original;
                if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!c.equals(contact(s,e,eye,center,radius,t))||!authority.stillReserved(p,t)){retired=true;clear();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){retired=true;clear();return no(State.UNKNOWN);}
                boolean did=e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){retired=true;clear();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){retired=true;clear();return no(State.UNKNOWN);}
                Control control=Control.NONE;if(!miss&&q.target!=null){if(after.worldHealth()==0)control=Control.TERMINAL;else{if(!wild(e)||authority.classify(s,e,t)!=c.kind||e.method_5996(class_5134.field_23719)!=q.target.attribute()){retired=true;clear();return no(State.UNKNOWN);}
                        var r=bank.apply(NativeF023SlowLeaseBank.Source.F085_SAND_TOMB,q.target,slow(c.kind,true),duration(c.kind,true),t);if(r==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(r==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{retired=true;clear();return no(State.UNKNOWN);}}}
                var r=authority.settled(s,p,did,field,control,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.source!=p.source||r.target!=e||r.tick!=t||r.amount!=amount||r.accepted!=did||r.field!=field||r.control!=control||!r.ground||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){retired=true;clear();return no(State.UNKNOWN);}
                if(!miss)hits++;}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,pit==null?0:pit.until,mark!=null);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
