package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF actual F073 Trail Sweep and Keeper's Volley, one shared original Scent mark. */
final class NativeGrowlitheArea{
    enum Skill{TRAIL(7,160,SouthernDirectCooldownLedger.Lane.TRAIL_SWEEP),VOLLEY(10,340,SouthernDirectCooldownLedger.Lane.KEEPER_VOLLEY);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,boolean refreshed){}
    record Action(UUID id,Object cue,Skill skill,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean fire,boolean noProc){}
    static final class Refresh{private final PokemonEntity target;private final NativeWildDamageEvidence.Evidence field;private final int tick;private Refresh(PokemonEntity t,NativeWildDamageEvidence.Evidence f,int n){target=t;field=f;tick=n;}PokemonEntity target(){return target;}NativeWildDamageEvidence.Evidence field(){return field;}int tick(){return tick;}}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,int due,Object connection,V facing,float yaw){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        boolean exactSharedScent(NativeSouthernDirect.Scope s,NativeSouthernDirect direct,int t);
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeSouthernDirect direct;
    private Pending pending;private Object connection;private NativeSouthernDirect.Scope bound;private Object boundConnection;private int last=-1;private boolean busy,retired;
    private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>();
    private NativeGrowlitheArea(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeSouthernDirect d){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;direct=d;}
    static NativeGrowlitheArea candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeSouthernDirect direct,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeGrowlitheArea(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||direct==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F073 shared area custody");
        return new NativeGrowlitheArea(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,direct);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.GROWLITHE&&s.same(authority.current(server,world,actor,t))&&authority.exactSharedScent(s,direct,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F073".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){pending=null;bound=null;return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){pending=null;bound=null;return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){pending=null;bound=s;boundConnection=connection;}
            last=t;return direct.scentSnapshot(server,world,actor,s,t)!=null;
        }catch(RuntimeException|LinkageError ex){pending=null;bound=null;return false;}finally{busy=false;connection=null;}}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int pct(Skill k,boolean marked){return k==Skill.TRAIL?90:k==Skill.VOLLEY?marked?150:130:0;}
    static boolean cone(V a,V b,double fx,double fz){if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>64||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(42.5))*n;}
    static V volley(V eye,V direction,Body b){if(eye==null||direction==null||!eye.valid()||!direction.valid()||Math.abs(direction.distance2(new V(0,0,0))-1)>1e-6||b==null)return null;
        return DreepyLaneContact.growlitheVolleyContact(new DreepyDriftline.Lane(eye,new V(eye.x()+12*direction.x(),eye.y()+12*direction.y(),eye.z()+12*direction.z()),1.5),b.min(),b.max());}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private Contact contact(NativeSouthernDirect.Scope s,Skill k,PokemonEntity e,V eye,V facing,float yaw,int t){
        if(!wild(e))return null;var b=body(e);V at;
        if(k==Skill.TRAIL){at=NativeBeldumPolarity.nearest(eye,b);double rad=Math.toRadians(yaw);if(!cone(eye,at,-Math.sin(rad),Math.cos(rad)))return null;}else at=volley(eye,facing,b);
        if(at==null||!ray(s,eye,at))return null;var kind=authority.classify(s,e,t);if(kind==Kind.EXCLUDED)return null;
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),kind==null?Kind.UNKNOWN:kind,at);}
    private List<Contact> survey(NativeSouthernDirect.Scope s,Skill k,V eye,V facing,float yaw,int t){
        var bounds=k==Skill.TRAIL?box(eye,eye,8):box(eye,new V(eye.x()+12*facing.x(),eye.y()+12*facing.y(),eye.z()+12*facing.z()),1.5);if(!loaded(s,bounds))return null;
        var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=contact(s,k,(PokemonEntity)any,eye,facing,yaw,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN||out.size()>=128||!ids.add(c.entity)||!mons.add(c.pokemon))return null;out.add(c);}
        out.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(out):null;}
    private record Prepared(Permit permit,Contact c,int pct,boolean scented){}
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
            var snap=direct.scentSnapshot(server,world,actor,s,t);var candidates=survey(s,k,eye,facing,yaw,t);
            if(snap==null||candidates==null||!candidates.equals(survey(s,k,eye,facing,yaw,t)))return no(State.REFUSED);
            var prepared=new ArrayList<Prepared>();
            for(var c:candidates){boolean marked=snap.matches(c.e,c.entity,c.pokemon,t);int pct=pct(k,marked);double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||ops.contains(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);ops.add(p.operation);prepared.add(new Prepared(p,c,pct,marked));}
            cues.add(cue);casts.add(a.id);var cd=ledger.reserve(owner,s.root(),k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!authority.accepted(s,a,cue,step,t)||!a.same(authority.action(s,cue,k,step,t))||!direct.stillScent(snap,s,t)||!candidates.equals(survey(s,k,eye,facing,yaw,t))){retired=true;return no(State.UNKNOWN);}
            int hits=0;boolean refreshed=false;
            for(var p:prepared){var c=p.c;var permit=p.permit;
                if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||!facing.equals(v(actor.method_5828(1)))||yaw!=actor.method_36454()||!c.equals(contact(s,k,c.e,eye,facing,yaw,t))||!authority.stillReserved(permit,t)||p.scented&&!direct.stillScent(snap,s,t)){retired=true;return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null){retired=true;return no(State.UNKNOWN);}
                boolean did=c.e.method_5643(permit.source,permit.amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){retired=true;return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),permit.amount)){retired=true;return no(State.UNKNOWN);}
                var r=authority.settled(s,permit,p.pct,did,field,t);if(r==null||r.observer==null||r.observer==permit.operation||r.observer==a.evaluator||r.permit!=permit||r.source!=permit.source||r.target!=c.e||r.tick!=t||r.amount!=permit.amount||r.pct!=p.pct||r.accepted!=did||r.field!=field||!r.fire||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){retired=true;return no(State.UNKNOWN);}
                if(!miss){hits++;if(k==Skill.TRAIL&&p.scented&&after.worldHealth()>0){if(!direct.refreshScent(snap,s,new Refresh(c.e,field,t),t)){retired=true;return no(State.UNKNOWN);}refreshed=true;}}}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,refreshed);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;return no(State.UNKNOWN);}finally{busy=false;connection=null;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
