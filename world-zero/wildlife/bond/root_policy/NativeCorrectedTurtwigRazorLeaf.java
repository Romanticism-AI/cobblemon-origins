package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF selected Guardian F061 actual finite Razor Leaf field attack. No Guardian selection or mitigation authority. */
final class NativeCorrectedTurtwigRazorLeaf{
    static final int CAST=4,CD=100;
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{HOSTILE,EXCLUDED,UNKNOWN}
    record Result(State state,int total){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Object affinity,boolean grass){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity!=null&&grass;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity;}}
    record Action(UUID id,Object cue,Object classifier,int milliB,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&classifier!=null&&classifier==a.classifier&&milliB==a.milliB&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity e,SolosisPressureBook.Key key,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,PokemonEntity e,class_1282 source,float amount,int tick,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean grass,boolean noOtherProc){}
    record Pending(Object cue,Scope scope,Action action,Object connection,int due){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 guardian;private final PrivateNativeCombatInputGate gate;private final Authority authority;private final CorrectedTurtwigRazorCooldownLedger ledger;
    private final IdentityHashMap<Object,Boolean> cues=new IdentityHashMap<>(),ops=new IdentityHashMap<>();private final Set<UUID> casts=new HashSet<>(),permits=new HashSet<>();private Pending pending;private boolean busy,retired;private Object connection;
    private NativeCorrectedTurtwigRazorLeaf(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedTurtwigRazorCooldownLedger l){server=s;world=w;guardian=p;gate=g;authority=a;ledger=l;}
    static NativeCorrectedTurtwigRazorLeaf candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,Authority a,CorrectedTurtwigRazorCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeCorrectedTurtwigRazorLeaf(null,null,null,null,null,null);
        if(s==null||w==null||p==null||gate==null||a==null||l==null||!l.boundWorld(worldId)||!gate.boundTo(s,w,p)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F061 native base custody");
        RootBondPolicy.readExact(roots);
        return new NativeCorrectedTurtwigRazorLeaf(s,w,p,gate,a,l);}
    private boolean live(int t){return !retired&&server!=null&&gate!=null&&gate.boundTo(server,world,guardian)&&server.method_18854()&&server.method_3780()==t&&guardian.method_37908()==world&&guardian.method_5805()&&!guardian.method_31481()
        &&guardian.field_13987!=null&&guardian.field_13987.method_32311()==guardian&&guardian.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(guardian.method_5667())==guardian;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||guardian.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,guardian,t))&&owned(s,t);}
    private boolean owned(Scope s,int t){var selected=gate.selectedBond(t);
        return selected!=null&&selected.role()==Role.GUARDIAN&&"F061".equals(selected.family())&&
            selected.matches(new PrivateCombatInputScheduler.Scope(server,world,guardian,guardian.field_13987,s.session,s.life,s.profile,s.room.generation(),s.bond,guardian.method_5667(),s.root,"F061",Role.GUARDIAN,s.affinity),t);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static V contact(V eye,V forward,Body b){if(eye==null||forward==null||!eye.valid()||!forward.valid()||Math.abs(forward.distance2(new V(0,0,0))-1)>1e-6||b==null)return null;var end=new V(eye.x()+6*forward.x(),eye.y()+6*forward.y(),eye.z()+6*forward.z());return DreepyLaneContact.turtwigRazorLeafContact(new DreepyDriftline.Lane(eye,end,.7),b.min(),b.max());}
    static int nominal(int b){return b>0&&b<=1_000_000?(int)((long)b*88/100):0;}
    private static class_238 box(V a,V b,double r){return new class_238(Math.min(a.x(),b.x())-r,Math.min(a.y(),b.y())-r,Math.min(a.z(),b.z())-r,Math.max(a.x(),b.x())+r,Math.max(a.y(),b.y())+r,Math.max(a.z(),b.z())+r);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,guardian)).method_17783()==class_239.class_240.field_1333;}
    private List<Contact> survey(Scope s,int t,V eye,V forward){var end=new V(eye.x()+6*forward.x(),eye.y()+6*forward.y(),eye.z()+6*forward.z());var bounds=box(eye,end,.7);if(!loaded(s,bounds))return null;
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
        for(var any:world.method_8333(guardian,bounds,e->e instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var q=contact(eye,forward,body(e));if(q==null||!ray(s,eye,q))continue;
            var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;var key=new SolosisPressureBook.Key(e.method_5667(),e.getPokemon().getUuid(),e);if(!ids.add(key.entity())||!mons.add(key.pokemon())||list.size()>=128)return null;list.add(new Contact(e,key,q));}
        list.sort(Comparator.comparing(c->c.key.entity()));return scope(s,t)?List.copyOf(list):null;}
    private static Result no(State s){return new Result(s,0);}
    Result cast(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||!gate.dispatchWitness(cue,Skill.CORRECTED_TURTWIG_RAZOR_LEAF,step==Step.AIM?Phase.START:Phase.FINISH,t)||t>Integer.MAX_VALUE-CD)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t))return no(State.REFUSED);
        busy=true;connection=guardian.field_13987;try{var s=authority.current(server,world,guardian,t);if(!scope(s,t))return no(State.REFUSED);
            var a=authority.action(s,cue,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.classifier==null||a.classifier==cue||a.milliB<=0||a.milliB>1_000_000||!a.exclusive||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var owner=guardian.method_5667();long now=world.method_8510();var eye=v(guardian.method_33571());var forward=v(guardian.method_5828(1));
            if(!ledger.ready(owner,CorrectedTurtwigRazorCooldownLedger.Lane.RAZOR,now))return no(State.REFUSED);
            if(step==Step.AIM){if(cues.containsKey(cue)||casts.contains(a.id)||survey(s,t,eye,forward)==null)return no(State.REFUSED);pending=new Pending(cue,s,a,connection,t+CAST);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||cues.size()>=65536||casts.size()>=65536||cues.containsKey(cue)||casts.contains(a.id))return no(State.REFUSED);
            var targets=survey(s,t,eye,forward);if(targets==null||!targets.equals(survey(s,t,eye,forward)))return no(State.REFUSED);
            double exact=nominal(a.milliB)/1000d;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);if(amount<=0)return no(State.REFUSED);
            var work=new ArrayList<Permit>();for(var c:targets){var src=guardian.method_48923().method_48802(guardian);
                if(src.method_5526()!=guardian||src.method_5529()!=guardian||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,amount,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||ops.put(p.operation,Boolean.TRUE)!=null||!authority.stillReserved(p,t))return no(State.REFUSED);work.add(p);}
            cues.put(cue,Boolean.TRUE);casts.add(a.id);var cd=ledger.reserve(owner,s.root,CorrectedTurtwigRazorCooldownLedger.Lane.RAZOR,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!authority.accepted(s,a,cue,step,t)||!a.same(authority.action(s,cue,step,t))||!targets.equals(survey(s,t,eye,forward))){revoke();return no(State.UNKNOWN);}
            int total=0;for(var p:work){var c=p.contact;var e=c.e;
                if(!scope(s,t)||!eye.equals(v(guardian.method_33571()))||!forward.equals(v(guardian.method_5828(1)))||!wild(e)||!c.key.pokemon().equals(e.getPokemon().getUuid())||authority.classify(s,e,t)!=Kind.HOSTILE||!authority.stillReserved(p,t)||!c.at.equals(contact(eye,forward,body(e)))||!ray(s,eye,c.at)){revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}boolean accepted=e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}boolean miss=!accepted&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(accepted,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                var r=authority.settled(s,p,accepted,field,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.classifier||r.permit!=p||r.e!=e||r.source!=p.source||r.amount!=amount||r.tick!=t||r.accepted!=accepted||r.field!=field||!r.grass||!r.noOtherProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss)total++;}
            return new Result(total>0?State.HIT:State.CONSUMED,total);
        }catch(IOException|RuntimeException|LinkageError e){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&guardian==p&&gate.boundTo(s,w,p);}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
