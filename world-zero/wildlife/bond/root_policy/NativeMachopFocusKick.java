package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F046 Focus Energy, native classified Low Kick and no-ordinary-guard Guardbreaker. */
final class NativeMachopFocusKick{
    enum Skill{FOCUS(5,160,0,MachopCombatCooldownLedger.Lane.FOCUS),KICK(5,140,2.8,MachopCombatCooldownLedger.Lane.LOW_KICK),BREAKER(7,280,3,MachopCombatCooldownLedger.Lane.GUARD_BREAK);
        final int cast,cd;final double range;final MachopCombatCooldownLedger.Lane lane;Skill(int c,int d,double r,MachopCombatCooldownLedger.Lane l){cast=c;cd=d;range=r;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,FOCUSED,HIT,MISS,CLOSED_POLICY,UNKNOWN}
    enum Weight{NORMAL,ELITE,HEAVY,BOSS}
    enum GuardKind{ORDINARY,SCRIPTED,NONE}
    record Result(State state,int nominal,boolean focused){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean fighting){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&fighting;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)
            &&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}}
    record Action(UUID id,Object cue,Skill skill,PokemonEntity target,int milliB,Object elementClassifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&target==a.target&&milliB==a.milliB&&elementClassifier!=null&&elementClassifier==a.elementClassifier&&exclusive&&a.exclusive;}}
    record Classification(Object independentAuthority,PokemonEntity target,UUID id,UUID pokemon,int tick,Weight weight,GuardKind guard,UUID guardId,Object guardInstance,int guardExpiry,boolean hostile,boolean exactTag){
        boolean valid(PokemonEntity e,int t){return independentAuthority!=null&&target==e&&id!=null&&id.equals(e.method_5667())&&pokemon!=null&&pokemon.equals(e.getPokemon().getUuid())&&tick==t
            &&weight!=null&&guard!=null&&hostile&&exactTag&&(guard==GuardKind.NONE?guardId==null&&guardInstance==null&&guardExpiry==0:guardId!=null&&!guardId.equals(new UUID(0,0))&&guardInstance!=null&&guardExpiry>t);}}
    record Focus(UUID id,Scope scope,Object connection,int until){}
    private record Pending(Object cue,Scope scope,Action action,Focus focus,int due,Object connection){}
    record Receipt(Object observer,Action action,class_1282 source,PokemonEntity target,Classification exactClass,int tick,float amount,int pct,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,boolean fighting,boolean noOtherProc,boolean ordinaryGuardNotAltered){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Classification classify(Scope s,PokemonEntity e,int t);
        boolean reserveFocus(Scope s,Action a,int t,int until);
        boolean focusSettled(Scope s,Action a,int t,int until);
        /** Independent all-owner direct Fighting ingress observed no qualifying intervening hit. */
        boolean focusAvailable(Scope s,Focus focus,int t);
        boolean reserve(Scope s,Action a,Classification c,class_1282 src,int pct,float amount,int t);
        Receipt settled(Scope s,Action a,Classification c,class_1282 src,int pct,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 warrior;private final NativeRootBondEligibility eligibility;private final Authority authority;private final MachopCombatCooldownLedger ledger;
    private Focus focus;private Pending pending;private Object connection;private boolean busy,retired;private final IdentityHashMap<Object,Boolean> used=new IdentityHashMap<>();
    private NativeMachopFocusKick(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,MachopCombatCooldownLedger l){server=s;world=w;warrior=p;eligibility=e;authority=a;ledger=l;}
    static NativeMachopFocusKick candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,MachopCombatCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeMachopFocusKick(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing independent F046 native custody");
        return new NativeMachopFocusKick(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&warrior.method_37908()==world&&warrior.method_5805()&&!warrior.method_31481()
        &&warrior.field_13987!=null&&warrior.field_13987.method_32311()==warrior&&warrior.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(warrior.method_5667())==warrior;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||warrior.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,warrior,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,warrior,t,s.root);return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F046".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private V contact(Scope s,PokemonEntity e,double range){
        if(!wild(e))return null;var eye=v(warrior.method_33571());var d=v(warrior.method_5828(1));var b=e.method_5829();
        var p=NativeVanilliteIceBeam.contact(eye,d,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),range);
        if(p==null||eye.distance2(p)<=1e-12||!s.room.contains(eye)||!s.room.contains(p))return null;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(p.x(),p.z()))return null;
        for(int x=(int)Math.floor(Math.min(eye.x(),p.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),p.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(eye.z(),p.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),p.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return null;
        var box=new class_238(Math.min(eye.x(),p.x())-.001,Math.min(eye.y(),p.y())-.001,Math.min(eye.z(),p.z())-.001,Math.max(eye.x(),p.x())+.001,Math.max(eye.y(),p.y())+.001,Math.max(eye.z(),p.z())+.001);
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(warrior,box,x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(p.x(),p.y(),p.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,warrior))
            .method_17783()==class_239.class_240.field_1333?p:null;}
    static int percent(Skill k,Weight weight,GuardKind guard,boolean focus){if(k==null||k==Skill.FOCUS||weight==null||guard==null)return 0;
        int base=k==Skill.BREAKER?165:weight==Weight.BOSS?125:weight==Weight.HEAVY||weight==Weight.ELITE?140:110;return base+(focus?(guard==GuardKind.ORDINARY?25:12):0);}
    static boolean closedOrdinary(Skill k,Weight weight,GuardKind guard){return k==Skill.BREAKER&&guard==GuardKind.ORDINARY&&weight!=Weight.BOSS;}
    private static Result no(State s){return new Result(s,0,false);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-280)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(focus!=null&&(t>=focus.until||focus.connection!=warrior.field_13987))focus=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=warrior.field_13987;
        try{
            var s=authority.current(server,world,warrior,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);if(focus!=null&&(!focus.scope.same(s)||!authority.focusAvailable(s,focus,t)))focus=null;
            var a=authority.action(s,cue,k,step,t);
            if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.skill!=k||a.milliB<=0||a.milliB>1_000_000||a.elementClassifier==null||a.elementClassifier==cue||a.elementClassifier==a.target
                ||!a.exclusive||(k==Skill.FOCUS?a.target!=null:a.target==null)||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            V p=null;Classification classification=null;
            if(k!=Skill.FOCUS){p=contact(s,a.target,k.range);if(p==null||!p.equals(contact(s,a.target,k.range)))return no(State.REFUSED);
                classification=authority.classify(s,a.target,t);if(classification==null||!classification.valid(a.target,t)||classification.independentAuthority==a.elementClassifier||!classification.equals(authority.classify(s,a.target,t)))return no(State.REFUSED);}
            long now=world.method_8510();var owner=warrior.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,focus,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||k!=Skill.FOCUS&&old.focus!=focus&&focus!=null||used.size()>=65536||used.containsKey(cue))return no(State.REFUSED);
            if(classification!=null&&closedOrdinary(k,classification.weight,classification.guard))return new Result(State.CLOSED_POLICY,0,focus!=null);
            class_1282 src=null;int pct=0;float amount=0;
            if(k==Skill.FOCUS){if(!authority.reserveFocus(s,a,t,t+100))return no(State.REFUSED);}
            else{
                pct=percent(k,classification.weight,classification.guard,focus!=null);double exact=(double)a.milliB*pct/100000;amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
                src=warrior.method_48923().method_48802(warrior);
                if(src.method_5526()!=warrior||src.method_5529()!=warrior||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)
                    ||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)
                    ||src.method_48789(class_8103.field_43116)||!authority.reserve(s,a,classification,src,pct,amount,t))return no(State.REFUSED);}
            used.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||world.method_8510()!=now||!ledger.retains(cd,now)||!scope(s,t)){revoke();return no(State.UNKNOWN);}
            if(k==Skill.FOCUS){if(!authority.focusSettled(s,a,t,t+100)||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                focus=new Focus(a.id,s,connection,t+100);return new Result(State.FOCUSED,0,true);}
            if(!p.equals(contact(s,a.target,k.range))||!classification.equals(authority.classify(s,a.target,t))||focus!=null&&!authority.focusAvailable(s,focus,t)){revoke();return no(State.UNKNOWN);}
            var before=NativeWildDamageEvidence.observe(world,a.target,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
            boolean did=a.target.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,a.target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            if(field==null){revoke();return no(State.UNKNOWN);}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
            if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
            var r=authority.settled(s,a,classification,src,pct,amount,did,field,t);
            if(r==null||r.observer==null||r.observer==cue||r.observer==a.elementClassifier||r.observer==classification.independentAuthority||r.action!=a||r.source!=src||r.target!=a.target
                ||r.exactClass!=classification||r.tick!=t||r.amount!=amount||r.pct!=pct||r.accepted!=did||r.field!=field||!r.fighting||!r.noOtherProc||!r.ordinaryGuardNotAltered||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            if(!miss)focus=null;
            return new Result(miss?State.MISS:State.HIT,pct,focus!=null);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&warrior==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;focus=null;}}
}
