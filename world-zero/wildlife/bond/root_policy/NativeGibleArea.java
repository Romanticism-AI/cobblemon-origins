package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF actual F072 Dust Bank / Crosscut actual native cone and intersecting ground lanes. */
final class NativeGibleArea{
    enum Skill{DUST(6,220,SouthernDirectCooldownLedger.Lane.DUST_BANK),CROSS(9,340,SouthernDirectCooldownLedger.Lane.CROSSCUT);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,boolean markedCenter){}
    record Action(UUID id,Object cue,Skill skill,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean ground,Control control,boolean noProc){}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,int due,Object connection,V facing,float yaw){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        boolean exactSharedFissure(NativeSouthernDirect.Scope s,NativeGibleFissureLine line,NativeF023SlowLeaseBank bank,int t);
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeGibleFissureLine line;private final NativeF023SlowLeaseBank bank;
    private Pending pending;private Object connection;private NativeSouthernDirect.Scope bound;private Object boundConnection;private int last=-1;private boolean busy,retired;
    private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>();
    private NativeGibleArea(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeGibleFissureLine f,NativeF023SlowLeaseBank b){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;line=f;bank=b;}
    static NativeGibleArea candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeGibleFissureLine line,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeGibleArea(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||line==null||!line.boundLedger(l)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F072 shared Fissure and area custody");
        return new NativeGibleArea(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,line,bank);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.GIBLE&&s.same(authority.current(server,world,actor,t))&&authority.exactSharedFissure(s,line,bank,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F072".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){pending=null;bound=null;return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){pending=null;bound=null;return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){pending=null;bound=s;boundConnection=connection;}
            last=t;return line.snapshot(server,world,actor,s,t)!=null;
        }catch(RuntimeException|LinkageError ex){pending=null;bound=null;return false;}finally{busy=false;connection=null;}}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int pct(Skill k){return k==Skill.DUST?85:135;}
    static int slow(Kind k){return k==Kind.NORMAL?25:k==Kind.ELITE?10:0;}
    static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    static boolean cone(V a,V b,double fx,double fz){if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>12.25||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(37.5))*n;}
    static V cross(V center,float yaw,Body b){if(center==null||!center.valid()||!Float.isFinite(yaw)||b==null)return null;
        double r=Math.toRadians(yaw),x=-Math.sin(r),z=Math.cos(r);
        var a=new V(center.x()-2*x,center.y(),center.z()-2*z);var end=new V(center.x()+2*x,center.y(),center.z()+2*z);
        var hit=DreepyLaneContact.contact(new DreepyDriftline.Lane(a,end,.5),b.min(),b.max());if(hit!=null)return hit;
        a=new V(center.x()-2*z,center.y(),center.z()+2*x);end=new V(center.x()+2*z,center.y(),center.z()-2*x);
        return DreepyLaneContact.contact(new DreepyDriftline.Lane(a,end,.5),b.min(),b.max());}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private Contact contact(NativeSouthernDirect.Scope s,Skill k,PokemonEntity e,V eye,V facing,float yaw,int t){
        if(!wild(e))return null;var b=body(e);V at;
        if(k==Skill.DUST){at=NativeBeldumPolarity.nearest(eye,b);double rad=Math.toRadians(yaw);if(!cone(eye,at,-Math.sin(rad),Math.cos(rad)))return null;}else at=cross(facing,yaw,b);
        if(at==null||!ray(s,eye,at)||k==Skill.CROSS&&!ray(s,facing,at))return null;var kind=authority.classify(s,e,t);if(kind==Kind.EXCLUDED)return null;
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),kind==null?Kind.UNKNOWN:kind,at);}
    private List<Contact> survey(NativeSouthernDirect.Scope s,Skill k,V eye,V facing,float yaw,int t){
        var bounds=k==Skill.DUST?box(eye,eye,3.5):box(facing,facing,3);if(!loaded(s,bounds))return null;
        var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=contact(s,k,(PokemonEntity)any,eye,facing,yaw,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN||out.size()>=128||!ids.add(c.entity)||!mons.add(c.pokemon))return null;out.add(c);}
        out.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(out):null;}
    private record Prepared(Permit permit,Contact c,int pct,NativeF023SlowLeaseBank.Target control){}
    private static Result no(State s){return new Result(s,0,false);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-340||!advance(t))return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);
            var a=authority.action(s,cue,k,step,t);if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var eye=v(actor.method_33571());var facing=v(actor.method_5828(1));float yaw=actor.method_36454();long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||cues.contains(cue)||casts.contains(a.id))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection,facing,yaw);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||!old.facing.equals(facing)||old.yaw!=yaw||cues.size()>=65536||cues.contains(cue)||casts.size()>=65536||casts.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            var snap=line.snapshot(server,world,actor,s,t);if(snap==null)return no(State.REFUSED);
            var feet=v(actor.method_19538());var center=new V(feet.x(),feet.y()+.1,feet.z());boolean marked=false;
            if(k==Skill.CROSS&&snap.line()!=null){var pair=snap.line().ends();var mid=new V((pair.a().x()+pair.b().x())/2,(pair.a().y()+pair.b().y())/2+.1,(pair.a().z()+pair.b().z())/2);
                if(eye.distance2(mid)<=49&&ray(s,eye,mid)){center=mid;marked=true;}}
            var candidates=survey(s,k,eye,center,yaw,t);
            if(snap==null||candidates==null||!candidates.equals(survey(s,k,eye,center,yaw,t)))return no(State.REFUSED);
            var prepared=new ArrayList<Prepared>();
            for(var c:candidates){int pct=pct(k);double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);
                NativeF023SlowLeaseBank.Target control=null;
                if(k==Skill.DUST&&slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);
                    control=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room().generation(),attr,true);
                    if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F072_DUST_BANK,control,slow(c.kind),duration(c.kind),t))return no(State.REFUSED);}
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||ops.contains(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);ops.add(p.operation);prepared.add(new Prepared(p,c,pct,control));}
            cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!authority.accepted(s,a,cue,step,t)||!a.same(authority.action(s,cue,k,step,t))||!line.still(snap,s,t)||!candidates.equals(survey(s,k,eye,center,yaw,t))){retired=true;return no(State.UNKNOWN);}
            int hits=0;
            for(var p:prepared){var c=p.c;var permit=p.permit;
                if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!facing.equals(v(actor.method_5828(1)))||yaw!=actor.method_36454()||!c.equals(contact(s,k,c.e,eye,center,yaw,t))||!authority.stillReserved(permit,t)||!line.still(snap,s,t)){retired=true;return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null){retired=true;return no(State.UNKNOWN);}
                boolean did=c.e.method_5643(permit.source,permit.amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){retired=true;return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),permit.amount)){retired=true;return no(State.UNKNOWN);}
                Control control=Control.NONE;
                if(!miss&&p.control!=null){if(after.worldHealth()==0)control=Control.TERMINAL;else{
                    if(!wild(c.e)||c.kind!=authority.classify(s,c.e,t)||c.e.method_5996(class_5134.field_23719)!=p.control.attribute()){retired=true;return no(State.UNKNOWN);}
                    var q=bank.apply(NativeF023SlowLeaseBank.Source.F072_DUST_BANK,p.control,slow(c.kind),duration(c.kind),t);
                    if(q==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(q==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{retired=true;return no(State.UNKNOWN);}}}
                var r=authority.settled(s,permit,p.pct,did,field,control,t);if(r==null||r.observer==null||r.observer==permit.operation||r.observer==a.evaluator||r.permit!=permit||r.source!=permit.source||r.target!=c.e||r.tick!=t||r.amount!=permit.amount||r.pct!=p.pct||r.accepted!=did||r.field!=field||!r.ground||r.control!=control||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){retired=true;return no(State.UNKNOWN);}
                if(!miss)hits++;}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,marked);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;return no(State.UNKNOWN);}finally{busy=false;connection=null;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
