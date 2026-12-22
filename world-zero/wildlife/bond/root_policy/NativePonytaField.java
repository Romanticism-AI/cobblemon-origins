package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F080 actual Hoof Spark and dry legal Trail Gate; exact shared voluntary movement evidence. */
final class NativePonytaField{
    enum Skill{HOOF(8,180,SouthernDirectCooldownLedger.Lane.HOOF_SPARK),GATE(8,260,SouthernDirectCooldownLedger.Lane.TRAIL_GATE);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,GATE,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int hits,int gateUntil){}
    record Line(V a,V b){}
    record Gate(UUID cast,Line line,int since,int until,boolean crossed){}
    record Action(UUID id,Object cue,Skill skill,V point,Line line,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(skill==Skill.HOOF?point!=null&&point.valid()&&line==null:point==null&&length(line))&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(point,a.point)&&Objects.equals(line,a.line)&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,boolean fire,boolean noProc){}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,int due,Object connection){}
    static final class Crossing{
        private final NativePonytaStride.MotionProof motion;private final int tick;
        private Crossing(NativePonytaStride.MotionProof m,int t){motion=m;tick=t;}
        NativePonytaStride.MotionProof motion(){return motion;}int tick(){return tick;}}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        boolean exclusive(NativeSouthernDirect.Scope s,NativeF023SlowLeaseBank bank,NativePonytaStride stride,int t);
        NativeSouthernDirect.Recovery recovery(NativeSouthernDirect.Scope s,Action a,int t);
        Object reserveRecovery(NativeSouthernDirect.Scope s,Action a,int ticks,int t);
        boolean retainedRecovery(NativeSouthernDirect.Scope s,Action a,Object op,int ticks,int t);
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;private final NativePonytaStride stride;
    private Pending pending;private Gate gate;private int touchSide,touchTick=-1;private V touchPoint;private Object connection,boundConnection;private NativeSouthernDirect.Scope bound;private int last=-1,lastVisual=-1;private boolean busy,retired;
    private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>();
    private NativePonytaField(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeF023SlowLeaseBank b,NativePonytaStride stride){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;bank=b;this.stride=stride;}
    static NativePonytaField candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank bank,NativePonytaStride stride,Path roots,Path catalog)throws IOException{
        if(!on)return new NativePonytaField(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||stride==null||!stride.boundLedger(l)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F080 native field custody");
        return new NativePonytaField(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank,stride);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.PONYTA&&s.same(authority.current(server,world,actor,t))&&authority.exclusive(s,bank,stride,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F080".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private void resetTouch(){touchSide=0;touchTick=-1;touchPoint=null;}
    private void clear(){pending=null;gate=null;bound=null;boundConnection=null;resetTouch();}
    static boolean length(Line l){return l!=null&&l.a!=null&&l.b!=null&&l.a.valid()&&l.b.valid()&&l.a.y()==l.b.y()&&Math.abs(l.a.distance2(l.b)-16)<=1e-9;}
    static boolean crosses(Line line,V from,V to){
        if(!length(line)||from==null||to==null||!from.valid()||!to.valid()||Math.abs(from.y()-line.a.y())>.5||Math.abs(to.y()-line.a.y())>.5)return false;
        double ux=line.b.x()-line.a.x(),uz=line.b.z()-line.a.z();
        double d1=ux*(from.z()-line.a.z())-uz*(from.x()-line.a.x()),d2=ux*(to.z()-line.a.z())-uz*(to.x()-line.a.x());
        if(d1*d2>=0)return false;double t=d1/(d1-d2),x=from.x()+t*(to.x()-from.x()),z=from.z()+t*(to.z()-from.z());
        double along=((x-line.a.x())*ux+(z-line.a.z())*uz)/16;return along>0&&along<1;}
    private static int side(Line l,V p){double x=l.b.x()-l.a.x(),z=l.b.z()-l.a.z(),d=x*(p.z()-l.a.z())-z*(p.x()-l.a.x());return Math.abs(d)<=1e-9?0:d>0?1:-1;}
    private static boolean inside(Line l,V p){if(p==null||Math.abs(p.y()-l.a.y())>.5)return false;double x=l.b.x()-l.a.x(),z=l.b.z()-l.a.z(),along=((p.x()-l.a.x())*x+(p.z()-l.a.z())*z)/16;return along>0&&along<1;}
    static boolean touchCompletes(Line l,V from,V to,int previousSide){return length(l)&&from!=null&&to!=null&&from.valid()&&to.valid()&&previousSide!=0&&side(l,from)==0&&inside(l,from)&&side(l,to)==-previousSide&&Math.abs(to.y()-l.a.y())<=.5;}
    private boolean crossed(Line l,NativePonytaStride.MotionProof m,int t){
        if(m==null||m.tick()!=t){resetTouch();return false;}
        if(crosses(l,m.from(),m.to())){resetTouch();return true;}
        int before=side(l,m.from()),after=side(l,m.to());boolean continuous=touchPoint!=null&&touchTick==t-1&&touchPoint.equals(m.from())&&inside(l,m.from());
        if(continuous&&touchCompletes(l,m.from(),m.to(),touchSide)){resetTouch();return true;}
        if(after==0&&inside(l,m.to())&&(before!=0||continuous)){touchSide=before!=0?before:touchSide;touchTick=t;touchPoint=m.to();}else resetTouch();
        return false;
    }
    static int slow(Kind k){return k==Kind.NORMAL?18:k==Kind.ELITE?8:0;}static int duration(Kind k){return k==Kind.NORMAL?30:k==Kind.ELITE?20:0;}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){clear();bound=s;boundConnection=connection;}last=t;
            if(gate!=null&&(t>=gate.until||!legalLine(s,gate.line))){gate=null;resetTouch();}
            var movement=stride.motion(server,world,actor,s,t);
            if(gate!=null&&!gate.crossed&&t>gate.since&&t>touchTick&&crossed(gate.line,movement,t)){
                gate=new Gate(gate.cast,gate.line,gate.since,gate.until,true); // first genuine crossing, even if ICD or active charge refuses a fresh gain
                stride.gate(movement,s,new Crossing(movement,t),t);}
            if(gate!=null&&t%10==0&&lastVisual!=t){lastVisual=t;emit(s,gate.line);}
            return stride.snapshot(server,world,actor,s,t)!=null;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;connection=null;}}
    record GateView(NativePonytaField issuer,NativeSouthernDirect.Scope scope,Gate gate,int tick){}
    GateView gateView(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){if(server!=s||world!=w||actor!=p||busy||!live(t)||last!=t||bound==null||!bound.same(expected)||!scope(expected,t)||gate!=null&&(t>=gate.until||!legalLine(expected,gate.line)))return null;return new GateView(this,bound,gate,t);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private boolean dryGround(NativeSouthernDirect.Scope s,V p){if(p==null||!p.valid())return false;var b=new class_238(p.x()-.25,p.y()+.05,p.z()-.25,p.x()+.25,p.y()+1.85,p.z()+.25);
        if(!loaded(s,b)||world.method_20812(actor,b).iterator().hasNext())return false;
        for(int x=(int)Math.floor(b.field_1323);x<=(int)Math.floor(b.field_1320);x++)for(int y=(int)Math.floor(b.field_1322);y<=(int)Math.floor(b.field_1325);y++)for(int z=(int)Math.floor(b.field_1321);z<=(int)Math.floor(b.field_1324);z++)if(!world.method_8320(new class_2338(x,y,z)).method_26227().method_15769())return false;
        var top=new V(p.x(),p.y()+.1,p.z());var bottom=new V(p.x(),p.y()-.25,p.z());return loaded(s,box(top,bottom,0))&&world.method_17742(new class_3959(new class_243(top.x(),top.y(),top.z()),new class_243(bottom.x(),bottom.y(),bottom.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1332;}
    private boolean legalLine(NativeSouthernDirect.Scope s,Line line){if(!length(line))return false;for(int i=0;i<=8;i++){double t=i/8d;var q=new V(line.a.x()+t*(line.b.x()-line.a.x()),line.a.y(),line.a.z()+t*(line.b.z()-line.a.z()));if(!dryGround(s,q))return false;}return true;}
    private boolean aim(NativeSouthernDirect.Scope s,Action a,V eye){
        if(a.skill==Skill.HOOF)return dryGround(s,a.point)&&eye.distance2(a.point)<=169&&ray(s,eye,new V(a.point.x(),a.point.y()+.1,a.point.z()));
        if(!legalLine(s,a.line))return false;var line=a.line;var center=new V((line.a.x()+line.b.x())/2,line.a.y(),(line.a.z()+line.b.z())/2);
        return eye.distance2(center)<=49&&ray(s,eye,new V(line.a.x(),line.a.y()+.1,line.a.z()))&&ray(s,eye,new V(line.b.x(),line.b.y()+.1,line.b.z()));}
    private void emit(NativeSouthernDirect.Scope s,Line l){var eye=v(actor.method_33571());for(int i=0;i<=8;i++){double t=i/8d;var q=new V(l.a.x()+t*(l.b.x()-l.a.x()),l.a.y()+.15,l.a.z()+t*(l.b.z()-l.a.z()));if(eye.distance2(q)<=100&&ray(s,eye,q))world.method_14166(actor,class_2398.field_27783,false,q.x(),q.y(),q.z(),1,0,0,0,0);}}
    static boolean inSpark(V center,V q){return center!=null&&q!=null&&center.valid()&&q.valid()&&center.distance2(q)<=2.2*2.2;}
    private Contact contact(NativeSouthernDirect.Scope s,PokemonEntity e,V eye,V center,int t){
        if(!wild(e))return null;var p=NativeBeldumPolarity.nearest(center,body(e));if(!inSpark(center,p)||!ray(s,center,p)||!ray(s,eye,p))return null;
        var k=authority.classify(s,e,t);return k==Kind.EXCLUDED?null:new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k==null?Kind.UNKNOWN:k,p);}
    private List<Contact> survey(NativeSouthernDirect.Scope s,V eye,V center,int t){var bounds=box(center,center,2.2);if(!loaded(s,bounds))return null;
        var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=contact(s,(PokemonEntity)any,eye,center,t);if(c==null)continue;
            if(c.kind==Kind.UNKNOWN||out.size()>=128||!ids.add(c.entity)||!mons.add(c.pokemon))return null;out.add(c);}out.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(out):null;}
    private record Prepared(Permit p,Contact c,NativeF023SlowLeaseBank.Target target){}
    private Result no(State s){return new Result(s,0,gate==null?0:gate.until);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-260||!advance(t))return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);
            var a=authority.action(s,cue,k,step,t);var eye=v(actor.method_33571());if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!aim(s,a,eye))return no(State.REFUSED);
            long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||cues.contains(cue)||casts.contains(a.id))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||cues.size()>=65536||cues.contains(cue)||casts.size()>=65536||casts.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            if(k==Skill.GATE){
                cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!aim(s,a,v(actor.method_33571()))){retired=true;clear();return no(State.UNKNOWN);}
                gate=new Gate(a.id,a.line,t,t+100,false);resetTouch();return no(State.GATE);}
            var strideProof=stride.snapshot(server,world,actor,s,t);var recovery=authority.recovery(s,a,t);
            if(strideProof==null||recovery==null||!recovery.valid()||recovery.evaluator()==cue)return no(State.REFUSED);
            int recover=NativePonytaStride.recovery(recovery.base(),strideProof.active(t));
            var center=new V(a.point.x(),a.point.y()+.1,a.point.z());var candidates=survey(s,eye,center,t);
            if(candidates==null||!candidates.equals(survey(s,eye,center,t)))return no(State.REFUSED);
            double exact=(double)a.milliB/1000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            var prepared=new ArrayList<Prepared>();
            for(var c:candidates){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);
                NativeF023SlowLeaseBank.Target control=null;if(slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);control=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room().generation(),attr,true);if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F080_HOOF_SPARK,control,slow(c.kind),duration(c.kind),t))return no(State.REFUSED);}
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||ops.contains(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);ops.add(p.operation);prepared.add(new Prepared(p,c,control));}
            cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
            if(cd==null||!ledger.retains(cd,now)){retired=true;clear();return no(State.UNKNOWN);}
            var recoveryToken=authority.reserveRecovery(s,a,recover,t);
            if(recoveryToken==null||recoveryToken==cue||recoveryToken==recovery.evaluator()||ops.contains(recoveryToken)||!authority.retainedRecovery(s,a,recoveryToken,recover,t)||!stride.still(strideProof,s,t)||!recovery.same(authority.recovery(s,a,t))){retired=true;clear();return no(State.UNKNOWN);}
            if(world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!aim(s,a,eye)||!eye.equals(v(actor.method_33571()))||!candidates.equals(survey(s,eye,center,t))){retired=true;clear();return no(State.UNKNOWN);}
            int hits=0;
            for(var q:prepared){var c=q.c;var p=q.p;
                if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!c.equals(contact(s,c.e,eye,center,t))||!authority.stillReserved(p,t)||!authority.retainedRecovery(s,a,recoveryToken,recover,t)){retired=true;clear();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null){retired=true;clear();return no(State.UNKNOWN);}
                boolean did=c.e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){retired=true;clear();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){retired=true;clear();return no(State.UNKNOWN);}
                Control control=Control.NONE;
                if(!miss&&q.target!=null){if(after.worldHealth()==0)control=Control.TERMINAL;else{
                    if(!wild(c.e)||authority.classify(s,c.e,t)!=c.kind||c.e.method_5996(class_5134.field_23719)!=q.target.attribute()){retired=true;clear();return no(State.UNKNOWN);}
                    var x=bank.apply(NativeF023SlowLeaseBank.Source.F080_HOOF_SPARK,q.target,slow(c.kind),duration(c.kind),t);
                    if(x==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(x==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{retired=true;clear();return no(State.UNKNOWN);}}}
                var r=authority.settled(s,p,did,field,control,t);
                if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.source!=p.source||r.target!=c.e||r.tick!=t||r.amount!=amount||r.accepted!=did||r.field!=field||r.control!=control||!r.fire||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){retired=true;clear();return no(State.UNKNOWN);}
                if(!miss)hits++;}
            if(!authority.retainedRecovery(s,a,recoveryToken,recover,t)||!stride.still(strideProof,s,t)||strideProof.active(t)&&!stride.consume(strideProof,s,t)){retired=true;clear();return no(State.UNKNOWN);}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,gate==null?0:gate.until);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
