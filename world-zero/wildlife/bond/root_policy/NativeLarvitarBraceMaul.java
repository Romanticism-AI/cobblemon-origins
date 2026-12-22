package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** F076 OFF: actual native cumulative stance, exclusive custom post-armor barrier and finite Rock Maul. */
final class NativeLarvitarBraceMaul{
    enum Skill{
        BRACE(13,SouthernDirectCooldownLedger.Lane.BRACE),MAUL(11,SouthernDirectCooldownLedger.Lane.MAUL);
        final int cast;final SouthernDirectCooldownLedger.Lane lane;Skill(int cast,SouthernDirectCooldownLedger.Lane lane){this.cast=cast;this.lane=lane;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,BRACED,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,boolean grit,int hits,int pct,int recoveryUntil){}
    record Scope(Object session,Object life,Object profile,Object bond,Object fight,UUID root,NativeLitwickWicklight.Room room,boolean rockOrGround,boolean noWedge){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&fight!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&rockOrGround&&noWedge;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&fight==s.fight&&root.equals(s.root)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}
    }
    record Action(UUID id,Object cue,Skill k,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&k!=null&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&k==a.k&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean rock,boolean noProc){}
    record Pending(Object cue,Scope scope,Action action,int begin,int due,Object connection,float yaw){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        /** One exclusive barrier ingress, not both Ralts and F076, complete combat recovery lock. */
        boolean exclusive(Scope s,LarvitarBraceBank bank,int t);
        boolean recovery(Scope s,Action a,int until,int t);
        boolean retainedRecovery(Scope s,Action a,int until,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final SouthernDirectCooldownLedger ledger;private final LarvitarBraceBank bank;private final NativeTeleportReceipt correction;
    private Pending pending;private Scope bound;private Object connection,boundConnection;private int last=-1,gritUntil=-1,recoveryUntil=-1;
    private V pose;private NativeTeleportReceipt.State prior;private double traveled;
    private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> cues=new IdentityHashMap<>(),ops=new IdentityHashMap<>();private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>();
    private NativeLarvitarBraceMaul(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,LarvitarBraceBank b,NativeTeleportReceipt c){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;bank=b;correction=c;}
    static NativeLarvitarBraceMaul candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,LarvitarBraceBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeLarvitarBraceMaul(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F076 native brace custody");
        return new NativeLarvitarBraceMaul(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||actor.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,actor,t))&&authority.exclusive(s,bank,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,actor,t,s.root);return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F076".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private LarvitarBraceBank.Seat seat(Scope s){return new LarvitarBraceBank.Seat(world,actor,s.session,s.life,s.bond,s.profile,s.room.generation(),s.root);}
    private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private void clear(){pending=null;bound=null;boundConnection=null;gritUntil=-1;pose=null;prior=null;traveled=0;if(bank!=null)bank.clear();}
    static double travel(double before,V from,V to){return !Double.isFinite(before)||before<0||from==null||to==null||!from.valid()||!to.valid()?Double.POSITIVE_INFINITY:before+Math.sqrt(from.distance2(to));}
    static boolean cone(V a,V b,double fx,double fz){if(a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>12.25||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);return n>1e-6&&x*fx+z*fz>=Math.cos(Math.toRadians(35))*n;}
    static int pct(boolean grit){return grit?160:135;}
    private void motion(Scope s,int t){
        if(pending==null||pending.action.k!=Skill.BRACE)return;
        var here=v(actor.method_19538());var now=correction.read(actor.field_13987);
        traveled=travel(traveled,pose,here);
        if(!ground()||!s.room.contains(here)||!NativeTeleportReceipt.sameIdle(prior,now)||traveled>.5||t>pending.due){pending=null;pose=null;prior=null;traveled=0;return;}
        pose=here;prior=now;
    }
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;
        if(!live(t)){clear();return false;}
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){clear();bound=s;boundConnection=connection;}
            last=t;if(t>=gritUntil)gritUntil=-1;
            if(!bank.advance(seat(s),t)){revoke();return false;}
            motion(s,t);return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;connection=null;}
    }
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private Contact contact(Scope s,PokemonEntity e,V eye,float yaw,int t){
        if(!wild(e))return null;var p=NativeBeldumPolarity.nearest(eye,body(e));double y=Math.toRadians(yaw);
        if(!cone(eye,p,-Math.sin(y),Math.cos(y))||!ray(s,eye,p))return null;
        var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),Kind.UNKNOWN,p);
        return k==Kind.EXCLUDED?null:new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
    private List<Contact> survey(Scope s,V eye,float yaw,int t){
        var bounds=box(eye,eye,3.5);if(!loaded(s,bounds))return null;
        var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=contact(s,(PokemonEntity)any,eye,yaw,t);if(c==null)continue;
            if(c.kind==Kind.UNKNOWN||out.size()>=128||!ids.add(c.entity)||!mons.add(c.pokemon))return null;out.add(c);}
        out.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(out):null;}
    private record Prepared(Permit p,Contact c){}
    private Result no(State s,int t){return new Result(s,gritUntil>t,0,0,recoveryUntil);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-200)return no(State.OFF,t);
        if(!advance(t))return no(State.REFUSED,t);if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||t<recoveryUntil)||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED,t);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)||!ground())return no(State.REFUSED,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||!a.valid()||a.cue!=cue||a.k!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED,t);
            long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||cues.containsKey(cue)||casts.contains(a.id))return no(State.REFUSED,t);
                if(k==Skill.BRACE){pose=v(actor.method_19538());prior=correction.read(actor.field_13987);if(!s.room.contains(pose)||!NativeTeleportReceipt.sameIdle(prior,prior))return no(State.REFUSED,t);traveled=0;}
                pending=new Pending(cue,s,a,t,t+k.cast,connection,actor.method_36454());return no(State.WINDUP,t);}
            var old=pending;pending=null;
            if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||old.begin!=t-k.cast||cues.size()>=65536||cues.containsKey(cue)||casts.size()>=65536||casts.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED,t);
            boolean grit=gritUntil>t;int recovery=grit?t+4:t;
            if(k==Skill.BRACE){
                if(pose==null||prior==null||traveled>.5||!pose.equals(v(actor.method_19538()))||!NativeTeleportReceipt.sameIdle(prior,correction.read(actor.field_13987)))return no(State.REFUSED,t);
                cues.put(cue,Boolean.TRUE);casts.add(a.id);var cd=ledger.reserve(owner,s.root,k.lane,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!ground()||!pose.equals(v(actor.method_19538()))||!NativeTeleportReceipt.sameIdle(prior,correction.read(actor.field_13987))){revoke();return no(State.UNKNOWN,t);}
                var amount=LarvitarBraceBank.braceUnits(a.milliB);var head=bank.install(seat(s),cue,amount,t);
                if(head==null||!bank.retains(head,seat(s),t)||world.method_8510()!=now||!scope(s,t)){revoke();return no(State.UNKNOWN,t);}
                gritUntil=t+140;pose=null;prior=null;traveled=0;return no(State.BRACED,t);
            }
            float yaw=actor.method_36454();if(old.yaw!=yaw)return no(State.REFUSED,t);
            var eye=v(actor.method_33571());var candidates=survey(s,eye,yaw,t);if(candidates==null||!candidates.equals(survey(s,eye,yaw,t)))return no(State.REFUSED,t);
            int pct=pct(grit);double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            var prepared=new ArrayList<Prepared>();
            for(var c:candidates){
                var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED,t);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||ops.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED,t);
                permits.add(p.id);ops.put(p.operation,Boolean.TRUE);prepared.add(new Prepared(p,c));}
            cues.put(cue,Boolean.TRUE);casts.add(a.id);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!candidates.equals(survey(s,eye,yaw,t))||grit&&!authority.recovery(s,a,recovery,t)){revoke();return no(State.UNKNOWN,t);}
            if(grit){gritUntil=-1;recoveryUntil=recovery;if(!authority.retainedRecovery(s,a,recovery,t)){revoke();return no(State.UNKNOWN,t);}}
            int hits=0;
            for(var q:prepared){var c=q.c;var p=q.p;
                if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||yaw!=actor.method_36454()||!c.equals(contact(s,c.e,eye,yaw,t))||!authority.stillReserved(p,t)||grit&&!authority.retainedRecovery(s,a,recovery,t)){revoke();return no(State.UNKNOWN,t);}
                var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null){revoke();return no(State.UNKNOWN,t);}
                boolean did=c.e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN,t);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN,t);}
                var r=authority.settled(s,p,pct,did,field,t);
                if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.source!=p.source||r.target!=c.e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did||r.field!=field||!r.rock||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)||grit&&!authority.retainedRecovery(s,a,recovery,t)){revoke();return no(State.UNKNOWN,t);}
                if(!miss)hits++;}
            return new Result(hits>0?State.HIT:State.CONSUMED,false,hits,pct,recoveryUntil);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN,t);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();bank.retire();}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
}
