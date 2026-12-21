package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F044 breakable, virtual no-force thread and exact actual Volt Tap. */
final class NativeJoltikClingThread{
    enum Skill{THREAD(4,180,JoltikThreadCooldownLedger.Lane.THREAD),VOLT(6,260,JoltikThreadCooldownLedger.Lane.VOLT);
        final int cast,cd;final JoltikThreadCooldownLedger.Lane lane;Skill(int cast,int cd,JoltikThreadCooldownLedger.Lane l){this.cast=cast;this.cd=cd;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,ANCHORED,HIT,MISS,UNKNOWN}
    enum Affinity{BUG,ELECTRIC}
    record Result(State state,boolean attached,int nominal){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Affinity affinity){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity!=null;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity;}}
    record Action(UUID id,Object cue,Skill skill,PokemonEntity target,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&target==a.target&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Anchor(UUID id,Scope scope,Object connection,PokemonEntity body,UUID entity,UUID pokemon,int until,int last){}
    record Pending(Object cue,Scope scope,Action action,UUID anchor,int due,Object connection){}
    record Receipt(Object observer,Action action,class_1282 source,PokemonEntity target,int tick,float amount,boolean attached,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,boolean exactElectric,boolean noProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int tick);
        Action action(Scope s,Object cue,Skill k,Step step,int tick);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        boolean hostile(Scope s,PokemonEntity e,int t);
        boolean reserveThread(Scope s,Action a,int tick,int until);
        boolean threadSettled(Scope s,Action a,Anchor anchor,int tick);
        boolean reserveVolt(Scope s,Action a,class_1282 source,float amount,boolean attached,int t);
        Receipt settledVolt(Scope s,Action a,class_1282 source,float amount,boolean attached,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 rogue;private final NativeRootBondEligibility eligibility;private final Authority authority;private final JoltikThreadCooldownLedger ledger;
    private Anchor anchor;private Pending pending;private Object connection;private boolean busy,retired;private int lastCue=-1;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>();
    private NativeJoltikClingThread(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,JoltikThreadCooldownLedger l){server=s;world=w;rogue=p;eligibility=e;authority=a;ledger=l;}
    static NativeJoltikClingThread candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,JoltikThreadCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeJoltikClingThread(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F044 native custody");
        return new NativeJoltikClingThread(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&rogue.method_37908()==world&&rogue.method_5805()&&!rogue.method_31481()
        &&rogue.field_13987!=null&&rogue.field_13987.method_32311()==rogue&&rogue.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(rogue.method_5667())==rogue;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||rogue.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,rogue,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,rogue,t,s.root);return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F044".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean target(Scope s,PokemonEntity e,int t){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0&&authority.hostile(s,e,t);}
    static double range(Skill k,boolean attached){return k==Skill.THREAD?8:attached?5:2.7;}
    static int pct(Skill k,boolean attached){return k==Skill.VOLT?attached?155:115:0;}
    private V contact(Scope s,PokemonEntity e,int t,double range,boolean front){
        if(!target(s,e,t))return null;var eye=v(rogue.method_33571());var b=body(e);var d=v(rogue.method_5828(1));
        var p=front?NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range):NativeBeldumPolarity.nearest(eye,b);
        if(p==null||eye.distance2(p)<=1e-12||eye.distance2(p)>range*range||!s.room.contains(eye)||!s.room.contains(p))return null;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(p.x(),p.z()))return null;
        for(int x=(int)Math.floor(Math.min(eye.x(),p.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),p.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(eye.z(),p.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),p.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return null;
        if(front){var box=new class_238(Math.min(eye.x(),p.x())-.001,Math.min(eye.y(),p.y())-.001,Math.min(eye.z(),p.z())-.001,Math.max(eye.x(),p.x())+.001,Math.max(eye.y(),p.y())+.001,Math.max(eye.z(),p.z())+.001);
            double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(rogue,box,x->x instanceof class_1309&&x!=e&&x.method_5805())){
                var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}}
        return world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(p.x(),p.y(),p.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,rogue))
            .method_17783()==class_239.class_240.field_1333?p:null;}
    private boolean currentAnchor(Scope s,int t){
        var a=anchor;if(a==null)return false;
        if(t>=a.until||t<a.last||t>a.last+1||a.connection!=rogue.field_13987||!a.scope.same(s)||!a.entity.equals(a.body.method_5667())
            ||!target(s,a.body,t)||!a.pokemon.equals(a.body.getPokemon().getUuid())||contact(s,a.body,t,9,false)==null){anchor=null;return false;}
        if(t>a.last)anchor=new Anchor(a.id,a.scope,a.connection,a.body,a.entity,a.pokemon,a.until,t);return true;}
    /** Same current native host must invoke every tick; missing tick retires anchor, no catch-up/no immobilization. */
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;
        if(!live(t)){anchor=null;pending=null;return false;}
        if(anchor==null)return false;
        busy=true;connection=rogue.field_13987;try{var s=authority.current(server,world,rogue,t);if(!scope(s,t)||!owned(s,t)){anchor=null;return false;}
            if(!currentAnchor(s,t))return false;
            if(t%5==0&&lastCue!=t){var p=contact(s,anchor.body,t,9,false);var e=v(rogue.method_33571());if(p!=null){lastCue=t;
                for(int i=1;i<=4;i++){double q=i/4d;world.method_14166(rogue,class_2398.field_11207,false,e.x()+(p.x()-e.x())*q,e.y()+(p.y()-e.y())*q,e.z()+(p.z()-e.z())*q,1,0,0,0,0);}}}
            return true;
        }catch(RuntimeException|LinkageError ex){anchor=null;return false;}finally{busy=false;connection=null;}}
    private static Result no(State s){return new Result(s,false,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-260)return no(State.OFF);
        advance(t);if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=rogue.field_13987;
        try{var s=authority.current(server,world,rogue,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);
            boolean attached=k==Skill.VOLT&&currentAnchor(s,t);UUID aid=attached?anchor.id:null;
            var a=authority.action(s,cue,k,step,t);
            if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.skill!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue||a.classifier==a.target
                ||!a.exclusive||attached&&a.target!=anchor.body||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var p=contact(s,a.target,t,range(k,attached),!attached);if(p==null||!p.equals(contact(s,a.target,t,range(k,attached),!attached)))return no(State.REFUSED);
            long now=world.method_8510();var owner=rogue.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,aid,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||!java.util.Objects.equals(aid,old.anchor)||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            class_1282 src=null;float amount=0;
            if(k==Skill.THREAD){if(!authority.reserveThread(s,a,t,t+100))return no(State.REFUSED);}
            else{src=rogue.method_48923().method_48802(rogue);double exact=(double)a.milliB*pct(k,attached)/100000;amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                if(src.method_5526()!=rogue||src.method_5529()!=rogue||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                    ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)
                    ||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116)||!authority.reserveVolt(s,a,src,amount,attached,t))return no(State.REFUSED);}
            ops.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!p.equals(contact(s,a.target,t,range(k,attached),!attached))
                ||attached&&!currentAnchor(s,t)){revoke();return no(State.UNKNOWN);}
            if(k==Skill.THREAD){var newAnchor=new Anchor(a.id,s,connection,a.target,a.target.method_5667(),a.target.getPokemon().getUuid(),t+100,t);
                if(!authority.threadSettled(s,a,newAnchor,t)||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                anchor=newAnchor;return new Result(State.ANCHORED,true,0);}
            var before=NativeWildDamageEvidence.observe(world,a.target,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
            boolean did=a.target.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,a.target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            if(field==null){revoke();return no(State.UNKNOWN);}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
            if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
            var r=authority.settledVolt(s,a,src,amount,attached,did,field,t);
            if(r==null||r.observer==null||r.observer==cue||r.observer==a.classifier||r.action!=a||r.source!=src||r.target!=a.target||r.tick!=t||r.amount!=amount||r.attached!=attached
                ||r.accepted!=did||r.field!=field||!r.exactElectric||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            currentAnchor(s,t);
            return new Result(miss?State.MISS:State.HIT,anchor!=null,pct(k,attached));
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&rogue==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;anchor=null;}}
}
