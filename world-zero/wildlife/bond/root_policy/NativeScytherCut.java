package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F054 native alternating cuts and actual Carve Arc, with strict exact receipt and Technician debit. Side bias requires independent geometry policy approval. */
final class NativeScytherCut{
    enum Element{FLYING,BUG}
    enum Skill{CROSS(0,80,2.6,ScytherCutCooldownLedger.Lane.CROSS,Element.BUG,ScytherCutWindow.Side.LEFT),COUNTER(3,100,2.6,ScytherCutCooldownLedger.Lane.COUNTER,Element.FLYING,ScytherCutWindow.Side.RIGHT),CARVE(10,280,4,ScytherCutCooldownLedger.Lane.CARVE,Element.BUG,null);
        final int cast,cd;final double range;final ScytherCutCooldownLedger.Lane lane;final Element element;final ScytherCutWindow.Side side;
        Skill(int c,int d,double r,ScytherCutCooldownLedger.Lane l,Element e,ScytherCutWindow.Side side){cast=c;cd=d;range=r;lane=l;element=e;this.side=side;}}
    enum Step{AIM,FINISH,INSTANT}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,int pct){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Object fight,boolean bugFlying,boolean inCombat){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&fight!=null&&bugFlying&&inCombat;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&fight==s.fight;}}
    record Action(UUID id,Object cue,Skill k,PokemonEntity target,int milliB,Object classifier,boolean exclusive,boolean frontCarve){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive&&frontCarve&&a.frontCarve;}}
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float base,float boosted,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit p,class_1282 source,PokemonEntity target,int tick,float amount,int pct,int bonusBug,boolean accepted,NativeWildDamageEvidence.Evidence field,
                   Element element,boolean noProc){}
    record Pending(Object cue,Scope scope,Action action,int due,Object connection,float torso){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        /** Signed exact LEFT/RIGHT front-adjacent 50-degree interpretation and exclusive complete F054 sequence. */
        boolean geometryAndSequenceAccepted(Scope scope,Action action,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float base,float boosted,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,int bonusBug,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 rogue;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final ScytherCutCooldownLedger ledger;
    private Pending pending;private Scope windowScope;private Object connection,windowConn;private final ScytherCutWindow window=new ScytherCutWindow();private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>();
    private NativeScytherCut(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,ScytherCutCooldownLedger l){
        server=s;world=w;rogue=p;eligibility=e;authority=a;ledger=l;}
    static NativeScytherCut candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,ScytherCutCooldownLedger l,UUID worldId,
        Path roots,Path catalog)throws IOException{
        if(!on)return new NativeScytherCut(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F054 native combat custody");
        return new NativeScytherCut(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&rogue.method_37908()==world&&rogue.method_5805()&&!rogue.method_31481()
        &&rogue.field_13987!=null&&rogue.field_13987.method_32311()==rogue&&rogue.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(rogue.method_5667())==rogue;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||rogue.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,rogue,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,rogue,t,s.root);return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F054".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int percent(Skill k,int edges){return k==null||edges<0||edges>2?0:k==Skill.CROSS?95:k==Skill.COUNTER?100:120+20*edges;}
    static boolean cone(Skill k,V a,V b,double fx,double fz){if(k==null||a==null||b==null||!a.valid()||!b.valid()||a.distance2(b)>k.range*k.range||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);if(n<=1e-6)return false;
        if(k==Skill.CARVE)return x*fx+z*fz>=Math.cos(Math.toRadians(47.5))*n;
        double side=fz*x-fx*z;return x*fx+z*fz>=Math.cos(Math.toRadians(50))*n&&(k==Skill.CROSS?side>=0:side<=0);}
    private void sync(Scope s,int t){if(windowScope==null||!windowScope.same(s)||windowConn!=rogue.field_13987){window.clear();windowScope=s;windowConn=rogue.field_13987;}window.advance(t);}
    private void clearWindow(){window.clear();windowScope=null;windowConn=null;}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clearWindow();return false;}
        busy=true;connection=rogue.field_13987;try{var s=authority.current(server,world,rogue,t);if(!scope(s,t)||!owned(s,t)){clearWindow();return false;}sync(s,t);return true;}
        catch(RuntimeException|LinkageError e){clearWindow();return false;}finally{busy=false;connection=null;}}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,rogue))
        .method_17783()==class_239.class_240.field_1333;}
    private List<Contact> survey(Scope s,Action a,int t,float torso){
        var eye=v(rogue.method_33571());double yaw=Math.toRadians(torso),fx=-Math.sin(yaw),fz=Math.cos(yaw);
        var bounds=box(eye,eye,a.k.range);if(!loaded(s,bounds))return null;
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(rogue,bounds,e->e instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var p=NativeBeldumPolarity.nearest(eye,body(e));
            if(p==null||!cone(a.k,eye,p,fx,fz)||!ray(s,eye,p))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;
            if(!ids.add(e.method_5667())||!mons.add(e.getPokemon().getUuid())||list.size()>=128)return null;list.add(new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p));}
        list.sort(Comparator.comparingDouble((Contact c)->eye.distance2(c.at)).thenComparing(Contact::entity));return scope(s,t)?List.copyOf(list):null;}
    static float amount(int milliB,int pct){double exact=(double)milliB*pct/100000;float amount=(float)exact;return amount>exact?Math.nextDown(amount):amount;}
    private record Prepared(Permit p,Contact target){}
    private static Result no(State s){return new Result(s,0,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-280)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if((k==Skill.CROSS)!=(step==Step.INSTANT)||step==Step.INSTANT&&pending!=null||step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.k!=k))return no(State.REFUSED);
        busy=true;connection=rogue.field_13987;
        try{var s=authority.current(server,world,rogue,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);sync(s,t);
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.k!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||!a.frontCarve||a.target!=null||!authority.accepted(s,a,cue,step,t)||!authority.geometryAndSequenceAccepted(s,a,t))return no(State.REFUSED);
            float torso=rogue.field_6283;if(!Float.isFinite(torso))return no(State.REFUSED);var target=survey(s,a,t,torso);if(target==null||!target.equals(survey(s,a,t,torso)))return no(State.REFUSED);long now=world.method_8510();var owner=rogue.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,t+k.cast,connection,torso);return new Result(State.WINDUP,0,0);}
            var old=pending;pending=null;if(step!=Step.INSTANT&&(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||old.torso!=torso)||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            int edges=window.count(t),pct=percent(k,edges);boolean technician=k.side!=null&&window.opposite(k.side,t)&&ledger.ready(owner,ScytherCutCooldownLedger.Lane.TECHNICIAN,now);
            var pre=new ArrayList<Prepared>();float base=amount(a.milliB,pct),boosted=technician?amount(a.milliB,pct+16):base;
            for(var c:target){
                var src=rogue.method_48923().method_48802(rogue);
                if(src.method_5526()!=rogue||src.method_5529()!=rogue||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)
                    ||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,base,boosted,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.base!=base||p.boosted!=boosted||p.tick!=t||!p.exclusive
                    ||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);pre.add(new Prepared(p,c));}
            ops.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!authority.geometryAndSequenceAccepted(s,a,t)||!target.equals(survey(s,a,t,torso))){revoke();return no(State.UNKNOWN);}
            int hits=0;var eye=v(rogue.method_33571());boolean spentTech=false;
            for(var i:pre){var c=i.target;var e=c.e;
                if(!scope(s,t)||!authority.geometryAndSequenceAccepted(s,a,t)||!eye.equals(v(rogue.method_33571()))||torso!=rogue.field_6283||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())
                    ||authority.classify(s,e,t)!=c.kind||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                if(!c.at.equals(NativeBeldumPolarity.nearest(eye,body(e)))||!ray(s,eye,c.at)){revoke();return no(State.UNKNOWN);}
                int bonus=technician&&!spentTech?16:0;float amount=bonus==16?boosted:base;ScytherCutCooldownLedger.Reservation tech=null;
                if(bonus==16){tech=ledger.reserve(owner,s.root,ScytherCutCooldownLedger.Lane.TECHNICIAN,now);if(tech==null||!ledger.retains(tech,now)){revoke();return no(State.UNKNOWN);}}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                var r=authority.settled(s,i.p,pct,bonus,amount,did,field,t);
                if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.p!=i.p||r.source!=i.p.source||r.target!=e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.bonusBug!=bonus||r.accepted!=did
                    ||r.field!=field||r.element!=k.element||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(tech!=null){if(miss){if(!ledger.releaseMiss(tech,now)){revoke();return no(State.UNKNOWN);}}else{if(!ledger.retains(tech,now)){revoke();return no(State.UNKNOWN);}spentTech=true;}}
                if(!miss)hits++;}
            if(k==Skill.CARVE){if(window.consume(t)!=edges){revoke();return no(State.UNKNOWN);}}else if(hits>0&&window.gain(k.side,t)<0){revoke();return no(State.UNKNOWN);}
            return new Result(hits>0?State.HIT:State.CONSUMED,hits,pct);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&rogue==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;clearWindow();}}
}
