package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F078 native Magma Pin, Pressure Check, Pressure Release and stationary Heat. */
final class NativeNumelPinArea {
    enum Skill{
        PIN(7,140,SouthernDirectCooldownLedger.Lane.MAGMA_PIN),CHECK(12,180,SouthernDirectCooldownLedger.Lane.PRESSURE_CHECK),RELEASE(14,380,SouthernDirectCooldownLedger.Lane.PRESSURE_RELEASE),STEAM(8,220,SouthernDirectCooldownLedger.Lane.STEAM_LEAK);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,PINNED,PLACED,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int pins,boolean heat,int hits,int pct){}
    record Action(UUID id,Object cue,Skill skill,V point,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(skill==Skill.PIN?point!=null&&point.valid():point==null)&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(point,a.point)&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V center,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,boolean exactElement,boolean noProc){}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,int due,Object connection){}
    record Steam(Action action,NativeSouthernDirect.Scope scope,List<NumelNativePins.Pin> anchors,V fallback,int begin,SouthernDirectCooldownLedger.Reservation cooldown,int next){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        boolean exclusive(NativeSouthernDirect.Scope s,NativeF023SlowLeaseBank bank,int t); // complete qualifying Heat and no alternate pin/area sources
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        default boolean pulseAccepted(NativeSouthernDirect.Scope s,Action a,int ordinal,int t){return false;}
        boolean stillReserved(Permit p,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;private final NativeTeleportReceipt correction;
    private final NumelNativePins pins=new NumelNativePins();private Pending pending;private Steam steam;private Object connection,boundConnection;private NativeSouthernDirect.Scope bound;private int last=-1,lastVisual=-1;private boolean busy,retired,stationary;
    private V pose;private NativeTeleportReceipt.State prior;
    private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>();
    private NativeNumelPinArea(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeF023SlowLeaseBank b,NativeTeleportReceipt c){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;bank=b;correction=c;}
    static NativeNumelPinArea candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeNumelPinArea(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F078 native pin custody");
        return new NativeNumelPinArea(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.NUMEL&&s.same(authority.current(server,world,actor,t))&&authority.exclusive(s,bank,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F078".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
    private void clear(){pending=null;steam=null;pins.clear();bound=null;boundConnection=null;stationary=false;pose=null;prior=null;}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){clear();bound=s;boundConnection=connection;}last=t;
            if(pending!=null&&stationary){var here=v(actor.method_19538());var current=correction.read(actor.field_13987);
                if(!ground()||!here.equals(pose)||!NativeTeleportReceipt.sameIdle(prior,current))stationary=false;pose=here;prior=current;}
            for(var p:pins.pins(t))if(!legal(s,p.point()))pins.drop(p);
            if(steam!=null){var st=steam;int due=pulseDue(st.begin,st.next);if(t>due){revoke();return false;}if(t==due){if(!pulse(s,st,t)){revoke();return false;}steam=st.next==3?null:new Steam(st.action,st.scope,st.anchors,st.fallback,st.begin,st.cooldown,st.next+1);}}
            if(t%10==0&&lastVisual!=t){lastVisual=t;var eye=v(actor.method_33571());for(var p:pins.pins(t))if(eye.distance2(p.point())<=144&&ray(s,eye,p.point()))world.method_14166(actor,class_2398.field_27783,false,p.point().x(),p.point().y(),p.point().z(),1,0,0,0,0);}
            return true;
        }catch(IOException|RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;connection=null;}}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int pulseDue(int begin,int ordinal){return begin<0||begin>Integer.MAX_VALUE-60||ordinal<1||ordinal>3?-1:begin+ordinal*20;}
    static int pct(Skill k,boolean anchors){return k==Skill.CHECK?75:k==Skill.RELEASE?anchors?150:105:k==Skill.STEAM?36:0;}
    static double radius(Skill k,boolean anchors){return k==Skill.CHECK?2:k==Skill.RELEASE?anchors?2.5:2:k==Skill.STEAM?anchors?2.25:2:0;}
    static int slow(Kind k){return k==Kind.NORMAL?25:k==Kind.ELITE?10:0;}static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private boolean legal(NativeSouthernDirect.Scope s,V p){return p!=null&&p.valid()&&loaded(s,box(p,p,.08))&&!world.method_20812(actor,box(p,p,.08)).iterator().hasNext()&&world.method_8320(class_2338.method_49637(p.x(),p.y(),p.z())).method_26227().method_15769();}
    private boolean point(NativeSouthernDirect.Scope s,V eye,V p){return legal(s,p)&&eye.distance2(p)<=144&&ray(s,eye,p);}
    /** True horizontal disc + finite +/-2 vertical extent, conservative body-nearest exact point. */
    static boolean within(V center,V at,double radius){if(center==null||at==null||!center.valid()||!at.valid()||radius<=0||radius>2.5)return false;
        double x=center.x()-at.x(),y=Math.abs(center.y()-at.y()),z=center.z()-at.z();return x*x+z*z<=radius*radius&&y<=2;}
    private Contact contact(NativeSouthernDirect.Scope s,PokemonEntity e,V eye,V center,double radius,int t){
        if(!wild(e))return null;var p=NativeBeldumPolarity.nearest(center,body(e));if(!within(center,p,radius)||!ray(s,center,p)||!ray(s,eye,p))return null;
        var kind=authority.classify(s,e,t);if(kind==Kind.EXCLUDED)return null;return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),kind==null?Kind.UNKNOWN:kind,center,p);}
    private List<Contact> survey(NativeSouthernDirect.Scope s,V eye,List<V> centers,double radius,int t){
        var out=new TreeMap<UUID,Contact>();var creatures=new HashMap<UUID,UUID>();
        for(var center:centers){var bounds=new class_238(center.x()-radius,center.y()-2,center.z()-radius,center.x()+radius,center.y()+2,center.z()+radius);if(!loaded(s,bounds))return null;
            for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=contact(s,(PokemonEntity)any,eye,center,radius,t);if(c==null)continue;
                if(c.kind==Kind.UNKNOWN)return null;var old=out.get(c.entity);var other=creatures.get(c.pokemon);
                if(old!=null){if(old.e!=c.e||!old.pokemon.equals(c.pokemon)||old.kind!=c.kind)return null;continue;}
                if(other!=null||out.size()>=128)return null;out.put(c.entity,c);creatures.put(c.pokemon,c.entity);}}
        return scope(s,t)?List.copyOf(out.values()):null;}
    private boolean pulse(NativeSouthernDirect.Scope s,Steam st,int t)throws IOException{
        long now=world.method_8510();int ordinal=st.next;if(ordinal<1||ordinal>3||!st.scope.same(s)||!authority.pulseAccepted(s,st.action,ordinal,t)||!ledger.retains(st.cooldown,now))return false;
        var current=pins.pins(t);var remaining=st.anchors.stream().filter(current::contains).filter(pin->legal(s,pin.point())).toList();
        var centers=st.anchors.isEmpty()?List.of(v(actor.method_19538())):remaining.stream().map(NumelNativePins.Pin::point).toList();
        if(centers.isEmpty())return true;
        var eye=v(actor.method_33571());double r=radius(Skill.STEAM,!st.anchors.isEmpty());var candidates=survey(s,eye,centers,r,t);
        if(candidates==null||!candidates.equals(survey(s,eye,centers,r,t)))return false;
        double exact=(double)st.action.milliB*36/100000;float damage=(float)exact;if(damage>exact)damage=Math.nextDown(damage);
        var prepared=new ArrayList<Prepared>();
        for(var c:candidates){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return false;
            var p=authority.reserve(s,st.action,c,src,damage,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==st.action.cue||p.action!=st.action||p.contact!=c||p.source!=src||p.amount!=damage||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||ops.size()>=65536||!ops.add(p.operation)||!authority.stillReserved(p,t))return false;
            prepared.add(new Prepared(p,c,null));}
        if(!scope(s,t)||!authority.pulseAccepted(s,st.action,ordinal,t)||!ledger.retains(st.cooldown,now)||!candidates.equals(survey(s,eye,centers,r,t)))return false;
        for(var q:prepared){var c=q.c;var p=q.p;if(!scope(s,t)||!authority.pulseAccepted(s,st.action,ordinal,t)||!authority.stillReserved(p,t)||!eye.equals(v(actor.method_33571()))||!c.equals(contact(s,c.e,eye,c.center,r,t))||!st.anchors.isEmpty()&&remaining.stream().noneMatch(pin->pin.point().equals(c.center)&&pins.pins(t).contains(pin)&&legal(s,pin.point())))return false;
            var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null)return false;boolean did=c.e.method_5643(p.source,damage);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null)return false;
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),damage))return false;
            var receipt=authority.settled(s,p,36,did,field,Control.NONE,t);
            if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==st.action.evaluator||receipt.permit!=p||receipt.source!=p.source||receipt.target!=c.e||receipt.tick!=t||receipt.amount!=damage||receipt.pct!=36||receipt.accepted!=did||receipt.field!=field||receipt.control!=Control.NONE||!receipt.exactElement||!receipt.noProc||!scope(s,t)||!ledger.retains(st.cooldown,now))return false;}
        return true;}
    private record Prepared(Permit p,Contact c,NativeF023SlowLeaseBank.Target slowTarget){}
    private Result no(State s,int t){return new Result(s,pins.pins(t).size(),pins.heat(t),0,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-380||!advance(t))return no(State.OFF,t);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED,t);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED,t);
            var eye=v(actor.method_33571());if(k==Skill.PIN&&!point(s,eye,a.point))return no(State.REFUSED,t);
            long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(k==Skill.STEAM&&steam!=null||!ledger.ready(owner,k.lane,now)||cues.contains(cue)||casts.contains(a.id))return no(State.REFUSED,t);
                pose=v(actor.method_19538());prior=correction.read(actor.field_13987);stationary=ground()&&NativeTeleportReceipt.sameIdle(prior,prior);
                pending=new Pending(cue,s,a,t+k.cast,connection);return no(State.WINDUP,t);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||cues.size()>=65536||cues.contains(cue)||casts.size()>=65536||casts.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED,t);
            if(k==Skill.PIN){
                cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!point(s,v(actor.method_33571()),a.point)){revoke();return no(State.UNKNOWN,t);}
                if(pins.install(a.id,a.point,t)==null){revoke();return no(State.UNKNOWN,t);}return no(State.PINNED,t);}
            if(k==Skill.STEAM){if(steam!=null)return no(State.REFUSED,t);var originals=pins.pins(t);var fallback=originals.isEmpty()?v(actor.method_19538()):null;
                var centers=originals.isEmpty()?List.of(fallback):originals.stream().map(NumelNativePins.Pin::point).toList();
                if(survey(s,eye,centers,radius(k,!originals.isEmpty()),t)==null)return no(State.REFUSED,t);
                cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!originals.equals(pins.pins(t))||!eye.equals(v(actor.method_33571()))){revoke();return no(State.UNKNOWN,t);}
                steam=new Steam(a,s,originals,fallback,t,cd,1);
                // Same grounded stationary cast qualifies native Heat; pulse hits themselves cannot farm Heat.
                if(stationary&&ground()&&pose.equals(v(actor.method_19538()))&&NativeTeleportReceipt.sameIdle(prior,correction.read(actor.field_13987))&&!pins.heat(t)&&ledger.ready(owner,SouthernDirectCooldownLedger.Lane.MAGMA_HEAT,now)){
                    var heat=ledger.reserve(owner,s.root(),SouthernDirectCooldownLedger.Lane.MAGMA_HEAT,now);if(heat==null||!ledger.retains(heat,now)||!pins.earn(t)){revoke();return no(State.UNKNOWN,t);}}
                return no(State.PLACED,t);}
            var original=pins.pins(t);boolean anchors=!original.isEmpty();var centers=anchors?original.stream().map(NumelNativePins.Pin::point).toList():List.of(v(actor.method_19538()));
            double radius=radius(k,anchors);int pct=pct(k,anchors);
            var candidates=survey(s,eye,centers,radius,t);if(candidates==null||!candidates.equals(survey(s,eye,centers,radius,t)))return no(State.REFUSED,t);
            double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            var prepared=new ArrayList<Prepared>();
            for(var c:candidates){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED,t);
                NativeF023SlowLeaseBank.Target control=null;if(k==Skill.CHECK&&slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED,t);control=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room().generation(),attr,true);if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F078_PRESSURE_CHECK,control,slow(c.kind),duration(c.kind),t))return no(State.REFUSED,t);}
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||ops.contains(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED,t);
                permits.add(p.id);ops.add(p.operation);prepared.add(new Prepared(p,c,control));}
            cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!original.equals(pins.pins(t))||original.stream().anyMatch(pin->!legal(s,pin.point()))||!eye.equals(v(actor.method_33571()))||!candidates.equals(survey(s,eye,centers,radius,t))){revoke();return no(State.UNKNOWN,t);}
            if(k==Skill.RELEASE&&!pins.consume(original,t)){revoke();return no(State.UNKNOWN,t);}
            int hits=0;
            for(var q:prepared){var c=q.c;var p=q.p;
                if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!c.equals(contact(s,c.e,eye,c.center,radius,t))||!authority.stillReserved(p,t)){revoke();return no(State.UNKNOWN,t);}
                var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null){revoke();return no(State.UNKNOWN,t);}
                boolean did=c.e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return no(State.UNKNOWN,t);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN,t);}
                Control control=Control.NONE;
                if(!miss&&q.slowTarget!=null){if(after.worldHealth()==0)control=Control.TERMINAL;else{
                    if(!wild(c.e)||authority.classify(s,c.e,t)!=c.kind||c.e.method_5996(class_5134.field_23719)!=q.slowTarget.attribute()){revoke();return no(State.UNKNOWN,t);}
                    var x=bank.apply(NativeF023SlowLeaseBank.Source.F078_PRESSURE_CHECK,q.slowTarget,slow(c.kind),duration(c.kind),t);
                    if(x==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(x==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{revoke();return no(State.UNKNOWN,t);}}}
                var r=authority.settled(s,p,pct,did,field,control,t);
                if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.source!=p.source||r.target!=c.e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did||r.field!=field||r.control!=control||!r.exactElement||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN,t);}
                if(!miss)hits++;}
            if(stationary&&ground()&&pose.equals(v(actor.method_19538()))&&NativeTeleportReceipt.sameIdle(prior,correction.read(actor.field_13987))&&!pins.heat(t)&&ledger.ready(owner,SouthernDirectCooldownLedger.Lane.MAGMA_HEAT,now)){
                var heat=ledger.reserve(owner,s.root(),SouthernDirectCooldownLedger.Lane.MAGMA_HEAT,now);if(heat==null||!ledger.retains(heat,now)||!pins.earn(t)){revoke();return no(State.UNKNOWN,t);}}
            return new Result(hits>0?State.HIT:State.CONSUMED,pins.pins(t).size(),pins.heat(t),hits,pct);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN,t);}finally{busy=false;connection=null;}}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
}
