package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F076 Mountain Break: temporary native root, fixed frontal ground corridor and one legal normal-target displacement. */
final class NativeLarvitarMountain{
    enum Skill{MOUNTAIN(15,380,SouthernDirectCooldownLedger.Lane.MOUNTAIN_BREAK);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,boolean displaced){}
    record Action(UUID id,Object cue,Skill skill,int milliB,Object evaluator,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&milliB==a.milliB&&evaluator==a.evaluator;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean ground,Control control,V from,V to,boolean noProc){}
    enum Control{NONE,MOVED,BLOCKED,TERMINAL}
    record Pending(Object cue,NativeSouthernDirect.Scope scope,Action action,int due,Object connection,V origin,float yaw,SouthernDirectCooldownLedger.Reservation cooldown){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(NativeSouthernDirect.Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Action a,Object cue,Step step,int t);
        Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        boolean exactMountain(NativeSouthernDirect.Scope s,int t);
        boolean rootPermit(NativeSouthernDirect.Scope s,Action a,class_1324 attr,int t);
        boolean rootedMotion(NativeSouthernDirect.Scope s,Action a,V exactOrigin,int tick);
        Object reservePush(NativeSouthernDirect.Scope s,Action a,Contact c,V from,V to,int t);
        boolean retainPush(NativeSouthernDirect.Scope s,Action a,Contact c,Object operation,int t);
        Permit reserve(NativeSouthernDirect.Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Permit p,int pct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeTeleportReceipt bank;private Root activeRoot;
    private Pending pending;private Object connection;private NativeSouthernDirect.Scope bound;private Object boundConnection;private int last=-1;private boolean busy,retired;
    private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> permits=new HashSet<>(),casts=new HashSet<>();
    private NativeLarvitarMountain(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeTeleportReceipt b){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;bank=b;}
    static NativeLarvitarMountain candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeLarvitarMountain(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F076 native Mountain custody");
        return new NativeLarvitarMountain(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){return live(t)&&(!busy||connection==actor.field_13987)&&s!=null&&s.valid()&&s.family()==NativeSouthernDirect.Family.LARVITAR&&s.same(authority.current(server,world,actor,t))&&authority.exactMountain(s,t);}
    private boolean owned(NativeSouthernDirect.Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F076".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private record Root(class_1324 attr,class_1322 modifier,int until,NativeTeleportReceipt.State state){}
    static class_2960 rootId(){return class_2960.method_60654("origins_private:larvitar_mountain_root");}
    private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
    private boolean releaseRoot(){var root=activeRoot;activeRoot=null;if(root==null)return true;var attr=root.attr;if(attr.method_6199(rootId())!=root.modifier)return false;var nbt=attr.method_26839();attr.method_6202(root.modifier);return attr.method_6199(rootId())==null&&nbt.equals(attr.method_26839());}
    private void clear(){pending=null;bound=null;boundConnection=null;if(!releaseRoot())retired=true;}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=connection||last>=0&&(t<last||t>last+1)){clear();bound=s;boundConnection=connection;}last=t;
            if(activeRoot!=null){var root=activeRoot;if(pending==null||t>root.until||root.attr!=actor.method_5996(class_5134.field_23719)||root.attr.method_6199(rootId())!=root.modifier||root.attr.method_6194()!=0||!ground()||!pending.origin.equals(v(actor.method_19538()))||!NativeTeleportReceipt.sameIdle(root.state,bank.read(actor.field_13987))||!authority.rootedMotion(s,pending.action,pending.origin,t)){clear();return false;}
                if(t==root.until&&!releaseRoot()){retired=true;return false;}}
            if(pending!=null&&t>pending.due){clear();return false;}return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;connection=null;}}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int pct(Skill k){return 175;}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(NativeSouthernDirect.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
    private Contact contact(NativeSouthernDirect.Scope s,PokemonEntity e,V eye,V origin,V end,int t){
        if(!wild(e))return null;var b=body(e);if(!SouthernDashGeometry.mountainCorridor(origin,end,b))return null;var c=SouthernDashGeometry.closest(origin,end,b);var at=c.at();
        if(!ray(s,eye,at)||!ray(s,c.center(),at))return null;var kind=authority.classify(s,e,t);if(kind==Kind.EXCLUDED)return null;return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),kind==null?Kind.UNKNOWN:kind,at);}
    private List<Contact> survey(NativeSouthernDirect.Scope s,V eye,V origin,V end,int t){
        var bounds=box(origin,end,2);if(!loaded(s,bounds))return null;
        var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity)){var c=contact(s,(PokemonEntity)any,eye,origin,end,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN||out.size()>=128||!ids.add(c.entity)||!mons.add(c.pokemon))return null;out.add(c);}
        out.sort(Comparator.comparing(Contact::entity));return scope(s,t)?List.copyOf(out):null;}
    private record Prepared(Permit permit,Contact contact, V from,V to,Object push){}
    private static Result no(State s){return new Result(s,0,false);}
    private boolean pushPath(NativeSouthernDirect.Scope s,PokemonEntity e,V from,V to){
        if(!wild(e)||!e.method_24828()||Math.abs(from.y()-Math.rint(from.y()))>1e-8||from.y()!=to.y()||Math.abs(Math.hypot(to.x()-from.x(),to.z()-from.z())-1)>1e-8)return false;
        var b=e.method_5829();double dx=to.x()-from.x(),dz=to.z()-from.z();
        var sweep=new class_238(Math.min(b.field_1323,b.field_1323+dx),b.field_1322,Math.min(b.field_1321,b.field_1321+dz),Math.max(b.field_1320,b.field_1320+dx),b.field_1325,Math.max(b.field_1324,b.field_1324+dz));
        if(!loaded(s,sweep)||world.method_20812(e,sweep).iterator().hasNext()||!world.method_8333(e,sweep,q->q instanceof class_1309&&q.method_5805()).isEmpty())return false;
        int floor=(int)Math.rint(from.y());for(int x=(int)Math.floor(sweep.field_1323);x<=(int)Math.floor(Math.nextDown(sweep.field_1320));x++)for(int z=(int)Math.floor(sweep.field_1321);z<=(int)Math.floor(Math.nextDown(sweep.field_1324));z++){
            var support=new class_2338(x,floor-1,z);var st=world.method_8320(support);if(!st.method_26227().method_15769()||!st.method_26206(world,support,class_2350.field_11036))return false;
            for(int y=floor;y<=(int)Math.floor(Math.nextDown(sweep.field_1325));y++){var block=world.method_8320(new class_2338(x,y,z));if(!block.method_26215()||!block.method_26227().method_15769())return false;}}
        return true;}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k!=Skill.MOUNTAIN||t>Integer.MAX_VALUE-380||!advance(t))return no(State.OFF);
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||activeRoot!=null))return no(State.REFUSED);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);var a=authority.action(s,cue,k,step,t);
            if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var feet=v(actor.method_19538());var eye=v(actor.method_33571());float yaw=actor.method_36454();if(!Float.isFinite(yaw)||!ground())return no(State.REFUSED);
            long now=world.method_8510();var owner=actor.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||cues.contains(cue)||cues.size()>=65536||casts.contains(a.id)||casts.size()>=65536)return no(State.REFUSED);var attr=actor.method_5996(class_5134.field_23719);var transport=bank.read(actor.field_13987);if(attr==null||!Double.isFinite(attr.method_6194())||attr.method_6194()<=0||attr.method_6199(rootId())!=null||!NativeTeleportReceipt.idle(transport)||!authority.rootPermit(s,a,attr,t))return no(State.REFUSED);
                var nbt=attr.method_26839();var cd=ledger.reserve(owner,s.root(),k.lane,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!authority.rootPermit(s,a,attr,t)||!feet.equals(v(actor.method_19538()))||!NativeTeleportReceipt.sameIdle(transport,bank.read(actor.field_13987))||attr.method_6199(rootId())!=null){revoke();return no(State.UNKNOWN);}
                casts.add(a.id);cues.add(cue);var mod=new class_1322(rootId(),-1,class_1322.class_1323.field_6331);attr.method_26835(mod);activeRoot=new Root(attr,mod,t+9,transport);pending=new Pending(cue,s,a,t+15,connection,feet,yaw,cd);
                if(attr.method_6199(rootId())!=mod||attr.method_6194()!=0||!nbt.equals(attr.method_26839())||!authority.rootedMotion(s,a,feet,t)){revoke();return no(State.UNKNOWN);}return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||!old.origin.equals(feet)||old.yaw!=yaw||!ledger.retains(old.cooldown,now))return no(State.REFUSED);
            double rad=Math.toRadians(yaw),dx=-Math.sin(rad),dz=Math.cos(rad);var origin=new V(feet.x(),feet.y()+.9,feet.z());var end=new V(origin.x()+6*dx,origin.y(),origin.z()+6*dz);
            var candidates=survey(s,eye,origin,end,t);if(candidates==null||!candidates.equals(survey(s,eye,origin,end,t)))return no(State.REFUSED);
            var prepared=new ArrayList<Prepared>();double raw=(double)a.milliB*175/100000;float amount=(float)raw;if(amount>raw)amount=Math.nextDown(amount);
            for(var c:candidates){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);var permit=authority.reserve(s,a,c,src,amount,t);if(permit==null||permit.id==null||permit.id.equals(new UUID(0,0))||permit.operation==null||permit.operation==cue||permit.action!=a||permit.contact!=c||permit.source!=src||permit.amount!=amount||permit.tick!=t||!permit.exclusive||permits.size()>=65536||!permits.add(permit.id)||ops.size()>=65536||!ops.add(permit.operation)||!authority.stillReserved(permit,t))return no(State.REFUSED);
                V from=null,to=null;Object push=null;if(c.kind==Kind.NORMAL){from=v(c.e.method_19538());to=new V(from.x()+dx,from.y(),from.z()+dz);if(pushPath(s,c.e,from,to)){push=authority.reservePush(s,a,c,from,to,t);if(push==null||push==permit.operation||push==cue||ops.size()>=65536||!ops.add(push)||!authority.retainPush(s,a,c,push,t))return no(State.REFUSED);}}
                prepared.add(new Prepared(permit,c,from,to,push));}
            if(!ledger.retains(old.cooldown,now)||world.method_8510()!=now||!scope(s,t)||!authority.accepted(s,a,cue,step,t)||!a.same(authority.action(s,cue,k,step,t))||!candidates.equals(survey(s,eye,origin,end,t))){revoke();return no(State.UNKNOWN);}
            int hits=0;boolean moved=false;
            for(var q:prepared){var c=q.contact;var p=q.permit;if(!scope(s,t)||!eye.equals(v(actor.method_33571()))||yaw!=actor.method_36454()||!c.equals(contact(s,c.e,eye,origin,end,t))||!authority.stillReserved(p,t)){revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}boolean did=c.e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return no(State.UNKNOWN);}
                Control control=Control.NONE;V movedFrom=null,movedTo=null;
                if(!miss&&c.kind==Kind.NORMAL){if(after.worldHealth()==0)control=Control.TERMINAL;else if(!wild(c.e)||authority.classify(s,c.e,t)!=Kind.NORMAL){revoke();return no(State.UNKNOWN);}else if(q.push==null||!q.from.equals(v(c.e.method_19538()))||!pushPath(s,c.e,q.from,q.to))control=Control.BLOCKED;else{
                    if(!authority.retainPush(s,a,c,q.push,t)){revoke();return no(State.UNKNOWN);}c.e.method_5784(class_1313.field_6308,new class_243(q.to.x()-q.from.x(),0,q.to.z()-q.from.z()));var at=v(c.e.method_19538());
                    if(at.distance2(q.to)>1e-10||!authority.retainPush(s,a,c,q.push,t)||!wild(c.e)||c.e.method_6032()!=after.worldHealth()){revoke();return no(State.UNKNOWN);}control=Control.MOVED;movedFrom=q.from;movedTo=at;moved=true;}}
                var r=authority.settled(s,p,175,did,field,control,t);
                if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.source!=p.source||r.target!=c.e||r.tick!=t||r.amount!=p.amount||r.pct!=175||r.accepted!=did||r.field!=field||!r.ground||r.control!=control||!Objects.equals(r.from,movedFrom)||!Objects.equals(r.to,movedTo)||!r.noProc||!scope(s,t)||!ledger.retains(old.cooldown,now)){revoke();return no(State.UNKNOWN);}if(!miss)hits++;}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,moved);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
