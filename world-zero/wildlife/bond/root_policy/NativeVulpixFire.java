package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F086 actual three ground markers, delayed deduped Foxfire and one exact own voluntary Flash Fire. */
final class NativeVulpixFire{
    enum Skill{BRUSH(7,140,SouthernDirectCooldownLedger.Lane.BRUSHFIRE),FOX(12,340,SouthernDirectCooldownLedger.Lane.FOXFIRE);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH,BURST}
    enum State{OFF,REFUSED,WINDUP,MARKED,TELEGRAPH,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,int marks,boolean flash){}
    record Whole(NativeSouthernDirect.Scope scope,Object classifier,Object pre,Object post,Object input,int tick,V from,V to,boolean complete,boolean grounded,boolean noExternal,boolean collisionResolved){}
    record Action(UUID id,Object cue,Skill skill,List<V> points,int milliB,Object evaluator,boolean exclusive){
        Action{if(points!=null)points=List.copyOf(points);}
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(skill==Skill.BRUSH?ordered(points):points==null)&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(points,a.points)&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Mark(UUID id,List<V> points,int expires){}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,Mark mark,int due,Object connection){}
    record Burst(NativeSouthernDirect.Scope scope,Action action,List<V> centers,double radius,int due,Object connection,SouthernDirectCooldownLedger.Reservation cd){}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V center,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean fire,boolean noProc){}
    static final class Flash{
        private final NativeVulpixFire bank;private final NativeSouthernDirect.Scope scope;private final long generation;private final int until;
        private Flash(NativeVulpixFire b,NativeSouthernDirect.Scope s,long g,int u){bank=b;scope=s;generation=g;until=u;}
        int multiplier(int t){return t<until?10800:10000;}}
    record Incoming(UUID id,Object operation,NativeSouthernDirect.Scope scope,long generation,int tick){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Whole movement(NativeSouthernDirect.Scope s,class_3222 p,int t);
        boolean exactMotion(NativeSouthernDirect.Scope s,Whole proof,int t);
        boolean complete(NativeSouthernDirect.Scope s,int t); // complete native Flash Fire and exclusive attack/mitigation ingress
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeTeleportReceipt correction;
    private NativeSouthernDirect.Scope bound;private Object connection,boundConnection;private Mark mark;private Pending pending;private Burst burst;private Incoming incoming;private int last=-1,lastVisual=-1,flashUntil=-1;private long flashGeneration;private boolean busy,retired;
    private V priorPos;private NativeTeleportReceipt.State prior;private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>()),incomingOps=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>(),incomingIds=new HashSet<>();
    private NativeVulpixFire(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeTeleportReceipt c){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;correction=c;}
    static NativeVulpixFire candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeVulpixFire(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F086 native foxfire custody");
        return new NativeVulpixFire(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,NativeTeleportReceipt.exact());}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.VULPIX&&s.same(authority.current(server,world,actor,t))&&authority.complete(s,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F086".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
    private void clearFlash(){if(flashUntil>=0){flashUntil=-1;flashGeneration++;}incoming=null;}
    private void clear(){bound=null;boundConnection=null;mark=null;pending=null;burst=null;priorPos=null;prior=null;clearFlash();}
    static boolean ordered(List<V> points){if(points==null||points.size()!=3)return false;for(var p:points)if(p==null||!p.valid())return false;
        var a=points.get(0);var b=points.get(1);var c=points.get(2);double dx=b.x()-a.x(),dz=b.z()-a.z();
        return Math.abs(Math.hypot(dx,dz)-1.4)<1e-7&&Math.abs(c.x()-b.x()-dx)<1e-7&&Math.abs(c.z()-b.z()-dz)<1e-7;}
    static boolean enters(V point,V from,V to,double radius){if(point==null||from==null||to==null||!point.valid()||!from.valid()||!to.valid()||!Double.isFinite(radius)||radius<=0||radius>1||Math.abs(from.y()-point.y())>.5||Math.abs(to.y()-point.y())>.5)return false;
        double x=from.x()-point.x(),z=from.z()-point.z(),u=to.x()-point.x(),v=to.z()-point.z();return x*x+z*z>radius*radius&&u*u+v*v<=radius*radius;}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-340){clear();return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}
            var here=v(actor.method_19538());var state=correction.read(actor.field_13987);
            if(t==last&&bound!=null&&bound.same(s)&&boundConnection==connection){if(!here.equals(priorPos)||!NativeTeleportReceipt.sameIdle(prior,state)){clear();return false;}return true;}
            if(incoming!=null&&t!=last){retired=true;clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&t!=last+1){clear();bound=s;boundConnection=connection;last=t;priorPos=here;prior=state;return true;}last=t;
            if(mark!=null&&(t>=mark.expires||mark.points.stream().anyMatch(p->!legal(s,p))))mark=null;
            if(t>=flashUntil)clearFlash();
            var m=authority.movement(s,actor,t);
            boolean valid=m!=null&&s.same(m.scope)&&m.classifier!=null&&m.pre!=null&&m.post!=null&&m.input!=null&&m.pre!=m.post&&m.classifier!=m.pre&&m.classifier!=m.post&&m.tick==t&&m.from!=null&&m.to!=null&&m.from.valid()&&m.to.valid()&&priorPos.equals(m.from)&&here.equals(m.to)&&m.complete&&m.collisionResolved&&NativeTeleportReceipt.sameIdle(prior,state)&&authority.exactMotion(s,m,t)&&scope(s,t)&&NativeTeleportReceipt.sameIdle(state,correction.read(actor.field_13987));
            if(!valid){mark=null;burst=null;pending=null;clearFlash();priorPos=here;prior=state;return false;}
            if(mark!=null&&flashUntil<0&&m.grounded&&m.noExternal&&ground()&&mark.points.stream().anyMatch(p->enters(p,m.from,m.to,.65)&&visible(s,p))){
                long now=world.method_8510();var owner=actor.method_5667();if(ledger.ready(owner,SouthernDirectCooldownLedger.Lane.VULPIX_FLASH,now)){var cd=ledger.reserve(owner,s.root(),SouthernDirectCooldownLedger.Lane.VULPIX_FLASH,now);
                    if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)){retired=true;clear();return false;}flashUntil=t+80;flashGeneration++;}}
            priorPos=here;prior=state;
            if(mark!=null&&t%10==0&&lastVisual!=t){lastVisual=t;emit(s,mark.points);}
            if(burst!=null&&t>=burst.due){var b=burst;burst=null;if(t!=b.due||!fire(s,b,t)){retired=true;clear();return false;}}
            return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;connection=null;}}
    Flash snapshot(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){return this.server==s&&this.world==w&&this.actor==p&&expected!=null&&advance(t)&&bound!=null&&bound.same(expected)&&incoming==null?new Flash(this,bound,flashGeneration,flashUntil):null;}
    boolean still(Flash f,NativeSouthernDirect.Scope s,int t){return f!=null&&f.bank==this&&advance(t)&&bound!=null&&bound.same(s)&&f.scope.same(s)&&f.generation==flashGeneration&&f.until==flashUntil&&incoming==null;}
    boolean consume(Flash f,NativeSouthernDirect.Scope s,int t){if(!still(f,s,t)||f.multiplier(t)!=10800)return false;clearFlash();return true;}
    Incoming beginIncoming(NativeSouthernDirect.Scope s,UUID id,Object operation,int t){
        if(id==null||id.equals(new UUID(0,0))||operation==null||!advance(t)||bound==null||!bound.same(s)||busy||incoming!=null||flashUntil<=t||incomingIds.size()>=65536||incomingOps.size()>=65536||incomingIds.contains(id)||incomingOps.contains(operation))return null;
        incomingIds.add(id);incomingOps.add(operation);incoming=new Incoming(id,operation,s,flashGeneration,t);return incoming;}
    boolean finishIncoming(Incoming p,NativeSouthernDirect.Scope s,int t){if(p==null||incoming!=p||p.tick!=t||p.generation!=flashGeneration||!p.scope.same(s)||!scope(s,t)||flashUntil<=t)return false;clearFlash();return true;}
    void uncertain(Incoming p){if(server!=null&&server.method_18854()&&p!=null&&incoming==p){retired=true;clear();}}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private boolean legal(NativeSouthernDirect.Scope s,V p){if(p==null||!p.valid())return false;var b=new class_238(p.x()-.25,p.y()+.05,p.z()-.25,p.x()+.25,p.y()+1.85,p.z()+.25);
        if(!loaded(s,b)||world.method_20812(actor,b).iterator().hasNext())return false;for(int x=(int)Math.floor(b.field_1323);x<=(int)Math.floor(b.field_1320);x++)for(int y=(int)Math.floor(b.field_1322);y<=(int)Math.floor(b.field_1325);y++)for(int z=(int)Math.floor(b.field_1321);z<=(int)Math.floor(b.field_1324);z++)if(!world.method_8320(new class_2338(x,y,z)).method_26227().method_15769())return false;
        var top=new V(p.x(),p.y()+.1,p.z());var bottom=new V(p.x(),p.y()-.25,p.z());return loaded(s,box(top,bottom,0))&&world.method_17742(new class_3959(new class_243(top.x(),top.y(),top.z()),new class_243(bottom.x(),bottom.y(),bottom.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1332;}
    private boolean visible(NativeSouthernDirect.Scope s,V p){var eye=v(actor.method_33571());return eye.distance2(p)<=121&&legal(s,p)&&ray(s,eye,new V(p.x(),p.y()+.1,p.z()));}
    private void emit(NativeSouthernDirect.Scope s,List<V> points){for(int i=0;i<points.size();i++){var p=points.get(i);if(visible(s,p))world.method_14166(actor,class_2398.field_27783,false,p.x(),p.y()+.15,p.z(),i+1,0,0,0,0);}}
    private Contact contact(NativeSouthernDirect.Scope s,PokemonEntity e,V eye,V center,double radius,int t){
        if(!wild(e))return null;var p=NativeBeldumPolarity.nearest(center,body(e));if(p==null||center.distance2(p)>radius*radius||!ray(s,eye,p)||!ray(s,center,p))return null;var k=authority.classify(s,e,t);return k==Kind.EXCLUDED?null:new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k==null?Kind.UNKNOWN:k,center,p);}
    private List<Contact> survey(NativeSouthernDirect.Scope s,V eye,List<V> centers,double radius,int t){
        var out=new TreeMap<UUID,Contact>();var mons=new HashMap<UUID,UUID>();for(var p:centers){var bounds=box(p,p,radius);if(!loaded(s,bounds))return null;
            for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=contact(s,(PokemonEntity)any,eye,p,radius,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN)return null;var old=out.get(c.entity);if(old!=null){if(old.e!=c.e||!old.pokemon.equals(c.pokemon)||old.kind!=c.kind)return null;continue;}
                if(mons.containsKey(c.pokemon)||out.size()>=128)return null;out.put(c.entity,c);mons.put(c.pokemon,c.entity);}}
        return scope(s,t)?List.copyOf(out.values()):null;}
    private record Prepared(Permit p,Contact c){}
    private boolean fire(NativeSouthernDirect.Scope s,Burst b,int t){
        var a=b.action;var eye=v(actor.method_33571());long now=world.method_8510();
        try{if(!b.scope.same(s)||b.connection!=connection||!ledger.retains(b.cd,now)||!scope(s,t)||!a.same(authority.action(s,a.cue,Skill.FOX,Step.BURST,t))||!authority.accepted(s,a,a.cue,Step.BURST,t))return false;
            var centers=new ArrayList<V>();for(var p:b.centers)if(visible(s,new V(p.x(),p.y()-.1,p.z())))centers.add(p);if(centers.isEmpty())return false;
            var candidates=survey(s,eye,centers,b.radius,t);if(candidates==null||!candidates.equals(survey(s,eye,centers,b.radius,t)))return false;
            double exact=(double)a.milliB*125/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);var prepared=new ArrayList<Prepared>();
            for(var c:candidates){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return false;
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==a.cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||ops.contains(p.operation)||!authority.stillReserved(p,t))return false;
                permits.add(p.id);ops.add(p.operation);prepared.add(new Prepared(p,c));}
            if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!candidates.equals(survey(s,eye,centers,b.radius,t)))return false;
            for(var q:prepared){var p=q.p;var c=q.c;if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!c.equals(contact(s,c.e,eye,c.center,b.radius,t))||!authority.stillReserved(p,t))return false;
                var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null)return false;boolean did=c.e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null)return false;
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount))return false;
                var r=authority.settled(s,p,did,field,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.source!=p.source||r.target!=c.e||r.tick!=t||r.amount!=amount||r.accepted!=did||r.field!=field||!r.fire||!r.noProc||!scope(s,t)||!ledger.retains(b.cd,now)||world.method_8510()!=now)return false;}
            return true;
        }catch(IOException|RuntimeException|LinkageError ex){return false;}}
    private Result no(State s,int t){return new Result(s,0,mark==null?0:3,flashUntil>t);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||step==Step.BURST||k==null||t>Integer.MAX_VALUE-340||!advance(t))return no(State.OFF,t);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&(pending!=null||burst!=null)||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED,t);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||k==Skill.BRUSH&&a.points.stream().anyMatch(p->!visible(s,p)))return no(State.REFUSED,t);
            long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||cues.contains(cue)||casts.contains(a.id))return no(State.REFUSED,t);pending=new Pending(cue,s,a,mark,t+k.cast,connection);return no(State.WINDUP,t);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||k==Skill.FOX&&old.mark!=mark||cues.size()>=65536||cues.contains(cue)||casts.size()>=65536||casts.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED,t);
            var centers=new ArrayList<V>();double radius=mark==null?2:2.2;if(k==Skill.FOX){if(mark==null)centers.add(v(actor.method_19538()));else for(var p:mark.points)if(visible(s,p))centers.add(p);if(centers.isEmpty())return no(State.REFUSED,t);}
            cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)){retired=true;clear();return no(State.UNKNOWN,t);}
            if(k==Skill.BRUSH){if(a.points.stream().anyMatch(p->!visible(s,p))){retired=true;clear();return no(State.UNKNOWN,t);}mark=new Mark(a.id,List.copyOf(a.points),t+120);return no(State.MARKED,t);}
            if(centers.stream().anyMatch(p->!visible(s,p))){retired=true;clear();return no(State.UNKNOWN,t);}
            emit(s,centers);mark=null;burst=new Burst(s,a,centers.stream().map(p->new V(p.x(),p.y()+.1,p.z())).toList(),radius,t+9,connection,cd);return no(State.TELEGRAPH,t);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN,t);}finally{busy=false;connection=null;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
