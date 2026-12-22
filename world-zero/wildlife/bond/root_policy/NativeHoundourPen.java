package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F075 native Dusk Pen first swept-entry Fire65 and finite slow, no forced movement. */
final class NativeHoundourPen{
    enum Skill{PEN(8,220,SouthernDirectCooldownLedger.Lane.DUSK_PEN),VOICE(10,400,SouthernDirectCooldownLedger.Lane.GATHERING_VOICE),FENCE(7,200,SouthernDirectCooldownLedger.Lane.FENCE_FLARE);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,PEN,ENTRY,HIT,PACED,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int hits,int penUntil){}
    record Target(UUID entity,UUID pokemon,PokemonEntity original){boolean same(Target k){return k!=null&&original==k.original&&entity.equals(k.entity)&&pokemon.equals(k.pokemon);}}
    record Pen(Action action,V point,int armed,int until){}
    record Move(UUID id,Object callback,PokemonEntity original,V from,V to,Kind kind,int tick,boolean continuousNativeSweep){}
    record Action(UUID id,Object cue,Skill skill,V point,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(skill==Skill.PEN?point!=null&&point.valid():point==null)&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(point,a.point)&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(Target target,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,boolean fire,boolean noProc){}
    record VoiceAlly(class_3222 actor,Object session,Object life,Object party,Object revision,Object consent,Object room,boolean eligible){}
    record VoiceAdmission(boolean complete,VoiceAlly candidate){}
    record VoiceReceipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean dark,boolean noProc){}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,int due,Object connection){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        Move movement(NativeSouthernDirect.Scope s,Object exactCallback,int t);
        boolean exclusive(NativeSouthernDirect.Scope s,NativeF023SlowLeaseBank bank,int t);
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        default NativeFenceInterruptBank fence(NativeSouthernDirect.Scope s,int t){return null;}
        default boolean exactFence(NativeSouthernDirect.Scope s,NativeFenceInterruptBank b,int t){return false;}
        default NativeStage33ClassPaceBank voicePace(NativeSouthernDirect.Scope s,int t){return null;}
        default boolean exactVoicePace(NativeSouthernDirect.Scope s,NativeStage33ClassPaceBank p,int t){return false;}
        default VoiceAdmission voiceAlly(NativeSouthernDirect.Scope s,class_3222 p,int t){return null;}
        default Object reserveVoicePace(NativeSouthernDirect.Scope s,Action a,VoiceAlly ally,NativeStage33ClassPaceBank bank,NativeStage33ClassPaceBank.Seat seat,int t){return null;}
        default boolean retainVoicePace(NativeSouthernDirect.Scope s,Action a,VoiceAlly x,Object op,int t){return false;}
        default VoiceReceipt voiceSettled(NativeSouthernDirect.Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,int t){return null;}
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;
    private Pending pending;private Pen pen;private NativeStage33ClassPaceBank voicePace;private NativeFenceInterruptBank fenceBank;private Object connection,boundConnection;private NativeSouthernDirect.Scope bound;private int last=-1,lastVisual=-1;private boolean busy,retired;
    private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>()),movements=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>(),moves=new HashSet<>();
    private final Map<UUID,Target> entered=new HashMap<>();private final Set<PokemonEntity> enteredObjects=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> enteredPokemon=new HashSet<>();
    private NativeHoundourPen(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeF023SlowLeaseBank b){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;bank=b;}
    static NativeHoundourPen candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeHoundourPen(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F075 native Dusk Pen custody");
        return new NativeHoundourPen(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank);}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.HOUNDOUR&&s.same(authority.current(server,world,actor,t))&&authority.exclusive(s,bank,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F075".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private void clearPen(){pen=null;entered.clear();enteredObjects.clear();enteredPokemon.clear();}
    private void clear(){if(fenceBank!=null&&bound!=null)fenceBank.retireDonor(actor,bound.session());fenceBank=null;if(voicePace!=null&&bound!=null)voicePace.retireDonor(NativeStage33ClassPaceBank.Source.F075_VOICE,actor,bound.session());voicePace=null;pending=null;clearPen();bound=null;boundConnection=null;}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-400){clear();return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){clear();bound=s;boundConnection=connection;}last=t;
            if(fenceBank!=null&&(!authority.exactFence(s,fenceBank,t)||authority.fence(s,t)!=fenceBank||!fenceBank.advance(t))){clear();return false;}
            if(voicePace!=null&&(!authority.exactVoicePace(s,voicePace,t)||authority.voicePace(s,t)!=voicePace||!voicePace.advance(t))){clear();return false;}
            if(pen!=null&&(t>=pen.until||!legal(s,pen.point)))clearPen();
            if(pen!=null&&t%10==0&&lastVisual!=t){lastVisual=t;var eye=v(actor.method_33571());for(int i=0;i<12;i++){double rad=i*Math.PI/6;var q=new V(pen.point.x()+3*Math.cos(rad),pen.point.y()+.1,pen.point.z()+3*Math.sin(rad));if(eye.distance2(q)<=144&&ray(s,eye,q))world.method_14166(actor,class_2398.field_27783,false,q.x(),q.y(),q.z(),1,0,0,0,0);}}
            return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;connection=null;}}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private Target target(PokemonEntity e){return wild(e)?new Target(e.method_5667(),e.getPokemon().getUuid(),e):null;}
    static boolean enters(V center,V from,V to,double bodyRadius){
        if(center==null||from==null||to==null||!center.valid()||!from.valid()||!to.valid()||!Double.isFinite(bodyRadius)||bodyRadius<=0||bodyRadius>2||Math.abs(from.y()-center.y())>1||Math.abs(to.y()-center.y())>1)return false;
        double r=3+bodyRadius,ax=from.x()-center.x(),az=from.z()-center.z(),dx=to.x()-from.x(),dz=to.z()-from.z(),n=dx*dx+dz*dz;
        if(n<=1e-12||ax*ax+az*az<=r*r)return false;double t=Math.max(0,Math.min(1,-(ax*dx+az*dz)/n)),x=ax+t*dx,z=az+t*dz;return x*x+z*z<=r*r;}
    static int slow(Kind k){return k==Kind.NORMAL?20:k==Kind.ELITE?10:0;}
    static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private boolean legal(NativeSouthernDirect.Scope s,V p){if(p==null||!p.valid())return false;var b=new class_238(p.x()-.25,p.y()+.05,p.z()-.25,p.x()+.25,p.y()+1.85,p.z()+.25);
        if(!loaded(s,b)||world.method_20812(actor,b).iterator().hasNext())return false;
        for(int x=(int)Math.floor(b.field_1323);x<=(int)Math.floor(b.field_1320);x++)for(int y=(int)Math.floor(b.field_1322);y<=(int)Math.floor(b.field_1325);y++)for(int z=(int)Math.floor(b.field_1321);z<=(int)Math.floor(b.field_1324);z++)if(!world.method_8320(new class_2338(x,y,z)).method_26227().method_15769())return false;
        var top=new V(p.x(),p.y()+.1,p.z());var bottom=new V(p.x(),p.y()-.25,p.z());return loaded(s,box(top,bottom,0))&&world.method_17742(new class_3959(new class_243(top.x(),top.y(),top.z()),new class_243(bottom.x(),bottom.y(),bottom.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1332;}
    private boolean visible(NativeSouthernDirect.Scope s,V point){var eye=v(actor.method_33571());return eye.distance2(point)<=81&&legal(s,point)&&ray(s,eye,new V(point.x(),point.y()+.1,point.z()));}
    Result entry(Object callback,int t){
        if(callback==null||!advance(t)||busy||pen==null||t<pen.armed)return no(State.REFUSED);busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);var m=authority.movement(s,callback,t);
            if(!scope(s,t)||!owned(s,t)||m==null||m.id==null||m.id.equals(new UUID(0,0))||m.callback!=callback||m.tick!=t||!m.continuousNativeSweep||m.from==null||m.to==null||m.from.distance2(m.to)>16||!s.room().contains(m.from)||!s.room().contains(m.to)||!wild(m.original)||!m.to.equals(v(m.original.method_19538()))||m.kind==null||m.kind==Kind.UNKNOWN||m.kind==Kind.EXCLUDED||m.kind!=authority.classify(s,m.original,t))return no(State.REFUSED);
            var k=target(m.original);var hit=v(m.original.method_33571());
            if(k==null||!visible(s,pen.point)||!ray(s,v(actor.method_33571()),hit)||!ray(s,new V(pen.point.x(),pen.point.y()+.1,pen.point.z()),hit)||!enters(pen.point,m.from,m.to,m.original.method_17681()/2))return no(State.REFUSED);
            if(moves.size()>=65536||movements.size()>=65536||entered.size()>=128){retired=true;clear();return no(State.UNKNOWN);}
            if(!moves.add(m.id)||!movements.add(callback)||entered.containsKey(k.entity)||enteredObjects.contains(k.original)||enteredPokemon.contains(k.pokemon))return no(State.REFUSED);
            entered.put(k.entity,k);enteredObjects.add(k.original);enteredPokemon.add(k.pokemon);
            var a=pen.action;var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor)){retired=true;clear();return no(State.UNKNOWN);}
            var c=new Contact(k,m.kind,hit);double exact=(double)a.milliB*65/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            NativeF023SlowLeaseBank.Target control=null;
            if(slow(m.kind)>0){var attr=m.original.method_5996(class_5134.field_23719);if(attr==null){retired=true;clear();return no(State.UNKNOWN);}
                control=new NativeF023SlowLeaseBank.Target(world,m.original,k.entity,s.room().generation(),attr,true);
                if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F075_DUSK_PEN,control,slow(m.kind),duration(m.kind),t)){retired=true;clear();return no(State.UNKNOWN);}}
            var p=authority.reserve(s,a,c,src,amount,t);
            if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==a.cue||p.operation==callback||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||ops.size()>=65536||!ops.add(p.operation)||!authority.stillReserved(p,t)||!scope(s,t)||!m.equals(authority.movement(s,callback,t))||!wild(m.original)||!m.to.equals(v(m.original.method_19538()))||!hit.equals(v(m.original.method_33571()))){retired=true;clear();return no(State.UNKNOWN);}
            var before=NativeWildDamageEvidence.observe(world,m.original,t,true);if(before==null){retired=true;clear();return no(State.UNKNOWN);}
            boolean did=m.original.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,m.original,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){retired=true;clear();return no(State.UNKNOWN);}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
            if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){retired=true;clear();return no(State.UNKNOWN);}
            Control result=Control.NONE;
            if(!miss&&control!=null){if(after.worldHealth()==0)result=Control.TERMINAL;else{
                if(!wild(m.original)||m.kind!=authority.classify(s,m.original,t)||m.original.method_5996(class_5134.field_23719)!=control.attribute()){retired=true;clear();return no(State.UNKNOWN);}
                var r=bank.apply(NativeF023SlowLeaseBank.Source.F075_DUSK_PEN,control,slow(m.kind),duration(m.kind),t);
                if(r==NativeF023SlowLeaseBank.Result.APPLIED)result=Control.APPLIED;else if(r==NativeF023SlowLeaseBank.Result.KEPT)result=Control.KEPT;else{retired=true;clear();return no(State.UNKNOWN);}}}
            var r=authority.settled(s,p,did,field,result,t);
            if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.source!=src||r.target!=m.original||r.tick!=t||r.amount!=amount||r.accepted!=did||r.field!=field||r.control!=result||!r.fire||!r.noProc||!scope(s,t)||!authority.stillReserved(p,t)){retired=true;clear();return no(State.UNKNOWN);}
            return new Result(miss?State.ENTRY:State.HIT,miss?0:1,pen.until);
        }catch(RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    private Contact fenceContact(NativeSouthernDirect.Scope s,PokemonEntity e,V eye,V end,int t){
        var k=target(e);if(k==null)return null;var b=body(e);double dx=(end.x()-eye.x())/7,dz=(end.z()-eye.z())/7;double min=Double.POSITIVE_INFINITY,max=Double.NEGATIVE_INFINITY;for(double x:new double[]{b.min().x(),b.max().x()})for(double z:new double[]{b.min().z(),b.max().z()}){double q=(x-eye.x())*dx+(z-eye.z())*dz;min=Math.min(min,q);max=Math.max(max,q);}if(max<0||min>7)return null;var c=SouthernDashGeometry.closest(eye,end,b);if(c==null||c.horizontalSquared()>1+1e-10||Math.abs(c.center().y()-c.at().y())>1.5||!ray(s,eye,c.at()))return null;
        var kind=authority.classify(s,e,t);return kind==Kind.EXCLUDED?null:new Contact(k,kind==null?Kind.UNKNOWN:kind,c.at());}
    private List<Contact> fenceSurvey(NativeSouthernDirect.Scope s,V eye,V end,int t){
        var bounds=box(eye,end,2);if(!loaded(s,bounds))return null;var union=new TreeMap<UUID,Contact>();var specimens=new HashSet<UUID>();
        for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=fenceContact(s,(PokemonEntity)any,eye,end,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN||union.size()>=128||union.putIfAbsent(c.target.entity,c)!=null||!specimens.add(c.target.pokemon))return null;}return List.copyOf(union.values());}
    static final class FenceHit{
        private final NativeHoundourPen issuer;private final NativeFenceInterruptBank.Origin origin;private final NativeWildDamageEvidence.Evidence field;private final int tick;
        private FenceHit(NativeHoundourPen issuer,NativeFenceInterruptBank.Origin origin,NativeWildDamageEvidence.Evidence field,int t){this.issuer=issuer;this.origin=origin;this.field=field;tick=t;}
        boolean exact(MinecraftServer s,class_3218 w,NativeFenceInterruptBank.Origin o,int t){
            return issuer.server==s&&issuer.world==w&&issuer.busy&&origin==o&&t==tick&&issuer.live(t)&&issuer.scope(o.scope(),t)&&o.donor()==issuer.actor&&issuer.authority.classify(o.scope(),o.target().original(),t)==Kind.NORMAL&&field.confirmedTarget(w,o.target().original(),t);}}
    private record FencePrepared(Permit permit,NativeFenceInterruptBank.Origin interrupt){}
    private Result fence(NativeSouthernDirect.Scope s,Action a,Object cue,int t,long now,UUID owner)throws IOException{
        var interrupt=authority.fence(s,t);if(interrupt==null||!interrupt.bound(server,world)||!authority.exactFence(s,interrupt,t)||fenceBank!=null&&fenceBank!=interrupt||!interrupt.advance(t))return no(State.REFUSED);fenceBank=interrupt;
        var eye=v(actor.method_33571());float yaw=actor.method_36454();if(!Float.isFinite(yaw))return no(State.REFUSED);double rad=Math.toRadians(yaw);var end=new V(eye.x()-Math.sin(rad)*7,eye.y(),eye.z()+Math.cos(rad)*7);
        var targets=fenceSurvey(s,eye,end,t);if(targets==null||!targets.equals(fenceSurvey(s,eye,end,t)))return no(State.REFUSED);
        var prepared=new ArrayList<FencePrepared>();double raw=(double)a.milliB*105/100000;float amount=(float)raw;if(amount>raw)amount=Math.nextDown(amount);
        for(var c:targets){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);var p=authority.reserve(s,a,c,src,amount,t);
            if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||ops.size()>=65536||!ops.add(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
            var origin=c.kind==Kind.NORMAL?new NativeFenceInterruptBank.Origin(s,actor,new NativeFenceInterruptBank.Target(c.target.original,c.target.entity,c.target.pokemon,s.room().generation()),cue,t):null;
            if(origin!=null&&!interrupt.canArm(origin,t))return no(State.REFUSED);prepared.add(new FencePrepared(p,origin));}
        cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),Skill.FENCE.lane,now);
        if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,Skill.FENCE,Step.FINISH,t))||!authority.accepted(s,a,cue,Step.FINISH,t)||!eye.equals(v(actor.method_33571()))||yaw!=actor.method_36454()||!targets.equals(fenceSurvey(s,eye,end,t))||!authority.exactFence(s,interrupt,t)){revoke();return no(State.UNKNOWN);}
        int hits=0;for(var q:prepared){var p=q.permit;var e=p.contact.target.original;
            if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||yaw!=actor.method_36454()||!p.contact.equals(fenceContact(s,e,eye,end,t))||!authority.stillReserved(p,t)){revoke();return no(State.UNKNOWN);}
            var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return no(State.UNKNOWN);}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return no(State.UNKNOWN);}
            var receipt=authority.settled(s,p,did,field,Control.NONE,t);
            if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==a.evaluator||receipt.permit!=p||receipt.source!=p.source||receipt.target!=e||receipt.tick!=t||receipt.amount!=p.amount||receipt.accepted!=did||receipt.field!=field||receipt.control!=Control.NONE||!receipt.fire||!receipt.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            if(!miss){hits++;if(q.interrupt!=null&&after.worldHealth()>0){if(!wild(e)||authority.classify(s,e,t)!=Kind.NORMAL||!authority.exactFence(s,interrupt,t)){revoke();return no(State.UNKNOWN);}var r=interrupt.arm(q.interrupt,new FenceHit(this,q.interrupt,field,t),t);if(r!=NativeFenceInterruptBank.State.ARMED&&r!=NativeFenceInterruptBank.State.INTERRUPTED){revoke();return no(State.UNKNOWN);}}}}
        return new Result(hits>0?State.HIT:State.CONSUMED,hits,pen==null?0:pen.until);}
    static double voiceRadius(boolean pen){return pen?4:3;}
    static boolean voiceWithin(V center,V at,double radius){return center!=null&&at!=null&&center.valid()&&at.valid()&&(radius==3||radius==4)&&Math.abs(at.y()-center.y())<=2&&Math.hypot(at.x()-center.x(),at.z()-center.z())<=radius;}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private Contact voiceContact(NativeSouthernDirect.Scope s,PokemonEntity e,V eye,V center,double radius,int t){
        var k=target(e);if(k==null)return null;var at=NativeBeldumPolarity.nearest(center,body(e));if(!voiceWithin(center,at,radius)||!ray(s,eye,at)||!ray(s,center,at))return null;var kind=authority.classify(s,e,t);return kind==Kind.EXCLUDED?null:new Contact(k,kind==null?Kind.UNKNOWN:kind,at);}
    private record VoiceSurvey(List<Contact> hostile,List<VoiceAlly> allies){}
    private static boolean sameAlly(VoiceAlly a,VoiceAlly b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.room==b.room&&a.eligible==b.eligible;}
    private VoiceAlly ally(NativeSouthernDirect.Scope s,class_3222 p,int t){
        var proof=authority.voiceAlly(s,p,t);if(proof==null||!proof.complete)throw new IllegalStateException("incomplete Gathering Voice party classification");var a=proof.candidate;if(a==null||!a.eligible)return null;
        if(p==actor||p!=a.actor||p.method_37908()!=world||!p.method_5805()||p.method_31481()||p.field_13987==null||p.field_13987.method_32311()!=p||server.method_3760().method_14602(p.method_5667())!=p||a.session==null||a.life==null||a.party==null||a.revision==null||a.consent==null||a.room!=s.room().generation())throw new IllegalStateException("invalid native Gathering Voice ally");
        return a;}
    private VoiceSurvey surveyVoice(NativeSouthernDirect.Scope s,V eye,V center,double radius,int t){
        var bounds=box(center,center,radius);if(!loaded(s,bounds))return null;
        var hostile=new TreeMap<UUID,Contact>();var mons=new HashSet<UUID>();var allies=new TreeMap<UUID,VoiceAlly>();
        for(var e:world.method_8333(actor,bounds,x->x instanceof PokemonEntity||x instanceof class_3222)){
            if(e instanceof PokemonEntity p){var c=voiceContact(s,p,eye,center,radius,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN||hostile.size()>=128||hostile.putIfAbsent(c.target.entity,c)!=null||!mons.add(c.target.pokemon))return null;}
            else if(e instanceof class_3222 p){var at=v(p.method_33571());if(!voiceWithin(center,at,radius)||!ray(s,eye,at)||!ray(s,center,at))continue;var a=ally(s,p,t);if(a==null)continue;if(allies.size()>=64||allies.putIfAbsent(p.method_5667(),a)!=null)return null;}}
        return new VoiceSurvey(List.copyOf(hostile.values()),List.copyOf(allies.values()));}
    private static boolean sameVoice(VoiceSurvey a,VoiceSurvey b){if(a==null||b==null||!a.hostile.equals(b.hostile)||a.allies.size()!=b.allies.size())return false;for(int i=0;i<a.allies.size();i++)if(!sameAlly(a.allies.get(i),b.allies.get(i)))return false;return true;}
    private record VoicePace(VoiceAlly ally,NativeStage33ClassPaceBank.Seat seat,Object operation){}
    private Result voice(NativeSouthernDirect.Scope s,Action a,Object cue,int t,long now,UUID owner)throws IOException{
        var exactPen=pen;var center=exactPen==null?v(actor.method_19538()):new V(exactPen.point.x(),exactPen.point.y()+.1,exactPen.point.z());var eye=v(actor.method_33571());double radius=voiceRadius(exactPen!=null);
        if(exactPen!=null&&!visible(s,exactPen.point))return no(State.REFUSED);
        var pace=authority.voicePace(s,t);if(pace==null||!authority.exactVoicePace(s,pace,t)||voicePace!=null&&voicePace!=pace||!pace.advance(t))return no(State.REFUSED);voicePace=pace;
        var survey=surveyVoice(s,eye,center,radius,t);if(survey==null||!sameVoice(survey,surveyVoice(s,eye,center,radius,t)))return no(State.REFUSED);
        var damagePermits=new ArrayList<Permit>();var allyPermits=new ArrayList<VoicePace>();double raw=(double)a.milliB*140/100000;float amount=(float)raw;if(amount>raw)amount=Math.nextDown(amount);
        for(var c:survey.hostile){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);var p=authority.reserve(s,a,c,src,amount,t);
          if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||ops.size()>=65536||!ops.add(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);damagePermits.add(p);}
        for(var x:survey.allies){var attr=x.actor.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);var seat=new NativeStage33ClassPaceBank.Seat(world,actor,x.actor,s.session(),s.life(),s.profile(),x.session,x.life,x.party,x.revision,x.consent,x.room,attr);if(!pace.canOffer(NativeStage33ClassPaceBank.Source.F075_VOICE,seat,10,t))return no(State.REFUSED);
          var op=authority.reserveVoicePace(s,a,x,pace,seat,t);if(op==null||op==cue||op==a.evaluator||ops.size()>=65536||!ops.add(op)||!authority.retainVoicePace(s,a,x,op,t))return no(State.REFUSED);allyPermits.add(new VoicePace(x,seat,op));}
        cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),Skill.VOICE.lane,now);
        if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,Skill.VOICE,Step.FINISH,t))||!authority.accepted(s,a,cue,Step.FINISH,t)||pen!=exactPen||!eye.equals(v(actor.method_33571()))||!sameVoice(survey,surveyVoice(s,eye,center,radius,t))||!authority.exactVoicePace(s,pace,t)){revoke();return no(State.UNKNOWN);}
        if(exactPen!=null)clearPen();int hits=0,paced=0;
        for(var p:damagePermits){var c=p.contact;var e=c.target.original;
          if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!c.equals(voiceContact(s,e,eye,center,radius,t))||!authority.stillReserved(p,t)){revoke();return no(State.UNKNOWN);}
          var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return no(State.UNKNOWN);}
          boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return no(State.UNKNOWN);}
          var receipt=authority.voiceSettled(s,p,did,field,t);if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==a.evaluator||receipt.permit!=p||receipt.source!=p.source||receipt.target!=e||receipt.tick!=t||receipt.amount!=p.amount||receipt.accepted!=did||receipt.field!=field||!receipt.dark||!receipt.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}if(!miss)hits++;}
        for(var q:allyPermits){var x=q.ally;var at=v(x.actor.method_33571());
          if(!scope(s,t)||!sameAlly(x,ally(s,x.actor,t))||!voiceWithin(center,at,radius)||!ray(s,center,at)||!ray(s,eye,at)||!authority.exactVoicePace(s,pace,t)||!authority.retainVoicePace(s,a,x,q.operation,t)||!pace.canOffer(NativeStage33ClassPaceBank.Source.F075_VOICE,q.seat,10,t)){revoke();return no(State.UNKNOWN);}
          var r=pace.apply(NativeStage33ClassPaceBank.Source.F075_VOICE,q.seat,10,t);if(r!=NativeStage33ClassPaceBank.Result.APPLIED&&r!=NativeStage33ClassPaceBank.Result.KEPT||!authority.retainVoicePace(s,a,x,q.operation,t)||!ledger.retains(cd,now)||!scope(s,t)){revoke();return no(State.UNKNOWN);}paced++;}
        return new Result(hits>0?State.HIT:paced>0?State.PACED:State.CONSUMED,hits,0);}
    private Result no(State s){return new Result(s,0,pen==null?0:pen.until);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-400||!advance(t))return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);var a=authority.action(s,cue,k,step,t);
            if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||k==Skill.PEN&&!visible(s,a.point))return no(State.REFUSED);
            long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||cues.contains(cue)||casts.contains(a.id))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||cues.size()>=65536||cues.contains(cue)||casts.size()>=65536||casts.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            if(k==Skill.PEN){cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!visible(s,a.point)){retired=true;clear();return no(State.UNKNOWN);}
                clearPen();pen=new Pen(a,a.point,t,t+80);return no(State.PEN);}
            if(k==Skill.VOICE)return voice(s,a,cue,t,now,owner);if(k==Skill.FENCE)return fence(s,a,cue,t,now,owner);
            return no(State.REFUSED);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
