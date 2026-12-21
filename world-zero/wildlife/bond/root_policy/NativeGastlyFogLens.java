package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF base F043 virtual Lens, actual direct Night Shade and bounded Fogfold native field writer. */
final class NativeGastlyFogLens{
    enum Skill{LENS(8,160,GastlyFogCooldownLedger.Lane.LENS),SHADE(6,180,GastlyFogCooldownLedger.Lane.SHADE),FOLD(11,300,GastlyFogCooldownLedger.Lane.FOLD);
        final int cast,cd;final GastlyFogCooldownLedger.Lane lane;Skill(int cast,int cd,GastlyFogCooldownLedger.Lane l){this.cast=cast;this.cd=cd;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,ARMED,HIT,MISS,CONSUMED,UNKNOWN}
    enum Affinity{GHOST,POISON}
    enum Classification{HOSTILE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,int charges){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Affinity affinity,Object relicRevision,boolean knownBase){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity!=null&&relicRevision!=null&&knownBase;}
        boolean rootSame(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity;}
        boolean same(Scope s){return rootSame(s)&&relicRevision==s.relicRevision;}}
    record Action(UUID id,Object cue,Skill skill,V point,PokemonEntity direct,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(point,a.point)&&direct==a.direct
            &&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Contact(PokemonEntity entity,UUID id,UUID pokemon,V point){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean ghost,boolean noProc){}
    record Lens(UUID id,Scope scope,Object connection,V center,int placed,int until,int charges){}
    record Plan(V center,Lens lens,boolean crosses,int pct,List<Contact> targets){}
    record Pending(Object cue,Scope scope,Action action,Lens lens,int due,Object connection){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Classification classify(Scope s,PokemonEntity e,int t);
        boolean reserveLens(Scope s,Action a,V center,int tick,int until);
        boolean lensSettled(Scope s,Action a,V center,int tick,int until);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit permit,int t);
        Receipt settled(Scope s,Permit permit,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;private final NativeRootBondEligibility eligibility;private final Authority authority;private final GastlyFogCooldownLedger ledger;
    private Lens lens;private Pending pending;private Object connection;private boolean busy,retired;private int lastCue=-1;
    private final IdentityHashMap<Object,Boolean> operations=new IdentityHashMap<>(),used=new IdentityHashMap<>();private final HashSet<UUID> permitIds=new HashSet<>();
    private NativeGastlyFogLens(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,GastlyFogCooldownLedger l){server=s;world=w;mage=p;eligibility=e;authority=a;ledger=l;}
    static NativeGastlyFogLens candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,GastlyFogCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeGastlyFogLens(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing independent F043 native custody");
        return new NativeGastlyFogLens(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&mage.method_37908()==world&&mage.method_5805()&&!mage.method_31481()
        &&mage.field_13987!=null&&mage.field_13987.method_32311()==mage&&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||mage.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,mage,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,mage,t,s.root);return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F043".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()
            &&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(class_238 b,Scope s){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(box(a,b,0),s)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
        class_3959.class_3960.field_17558,class_3959.class_242.field_1348,mage)).method_17783()==class_239.class_240.field_1333;}
    static boolean crosses(V a,V b,V c){if(a==null||b==null||c==null||!a.valid()||!b.valid()||!c.valid())return false;
        double x=b.x()-a.x(),y=b.y()-a.y(),z=b.z()-a.z(),n=x*x+y*y+z*z;if(n<=1e-12||!Double.isFinite(n))return false;
        double t=Math.max(0,Math.min(1,((c.x()-a.x())*x+(c.y()-a.y())*y+(c.z()-a.z())*z)/n));return new V(a.x()+t*x,a.y()+t*y,a.z()+t*z).distance2(c)<=6.25;}
    static int percent(Skill k,boolean present,boolean crosses,int charges){if(k==Skill.SHADE)return present&&crosses?150:125;if(k==Skill.FOLD&&charges>=0&&charges<=2)return present?115+20*charges:85;return 0;}
    private Contact direct(Scope s,PokemonEntity e,int t){if(!wild(e)||authority.classify(s,e,t)!=Classification.HOSTILE)return null;
        var a=v(mage.method_33571());var d=v(mage.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(a,d,b.min(),b.max(),14);
        if(p==null||a.distance2(p)<=1e-12||!ray(s,a,p))return null;double n=Math.sqrt(a.distance2(p));
        for(var other:world.method_8333(mage,box(a,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(a,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),p);}
    private Plan plan(Scope s,Action a,int t){
        var eye=v(mage.method_33571());
        if(a.skill==Skill.LENS)return a.point!=null&&a.point.valid()&&eye.distance2(a.point)<=144&&eye.distance2(a.point)>1e-12&&loaded(box(a.point,a.point,2.5),s)&&ray(s,eye,a.point)?
            new Plan(a.point,lens,false,0,List.of()):null;
        if(a.skill==Skill.SHADE){var c=direct(s,a.direct,t);if(c==null)return null;boolean touch=lens!=null&&crosses(eye,c.point,lens.center);
            return new Plan(c.point,lens,touch,percent(a.skill,lens!=null,touch,0),List.of(c));}
        var center=lens==null?v(mage.method_19538()):lens.center;double radius=lens==null?2:3;
        if(!loaded(box(center,center,radius),s)||lens!=null&&!ray(s,eye,center))return null;
        var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var pokemon=new HashSet<UUID>();
        for(var any:world.method_8333(mage,box(center,center,radius),x->x instanceof PokemonEntity)){
            var e=(PokemonEntity)any;if(!wild(e))continue;var p=NativeBeldumPolarity.nearest(center,body(e));if(p==null||center.distance2(p)>radius*radius||!ray(s,lens==null?eye:center,p))continue;
            var k=authority.classify(s,e,t);if(k==null||k==Classification.UNKNOWN)return null;if(k!=Classification.HOSTILE)continue;
            if(!ids.add(e.method_5667())||!pokemon.add(e.getPokemon().getUuid())||list.size()>=128)return null;list.add(new Contact(e,e.method_5667(),e.getPokemon().getUuid(),p));}
        list.sort(Comparator.comparing(Contact::id));return scope(s,t)?new Plan(center,lens,false,percent(a.skill,lens!=null,false,lens==null?0:lens.charges),List.copyOf(list)):null;
    }
    private static Result no(State s){return new Result(s,0,0);}
    record Prepared(Permit p,Contact target){}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-300)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(lens!=null&&(t>=lens.until||lens.connection!=mage.field_13987))lens=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=mage.field_13987;
        try{
            var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);if(lens!=null&&!lens.scope.same(s))lens=null;
            var a=authority.action(s,cue,k,step,t);
            if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.skill!=k||a.classifier==null||a.classifier==cue||a.classifier==a.direct||!a.exclusive
                ||a.milliB<=0||a.milliB>1_000_000||(k==Skill.LENS?a.point==null||a.direct!=null:k==Skill.SHADE?a.direct==null||a.point!=null:a.point!=null||a.direct!=null)
                ||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var plan=plan(s,a,t);if(plan==null||!plan.equals(plan(s,a,t)))return no(State.REFUSED);
            long now=world.method_8510();var owner=mage.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,lens,t+k.cast,connection);return no(State.WINDUP);}
            var old=pending;pending=null;
            if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||k!=Skill.LENS&&old.lens!=lens||operations.size()>=65536||operations.containsKey(cue))return no(State.REFUSED);
            if(k==Skill.LENS&&!authority.reserveLens(s,a,plan.center,t,t+140))return no(State.REFUSED);
            var prepared=new ArrayList<Prepared>();double exact=(double)a.milliB*plan.pct/100000;float damage=(float)exact;if(damage>exact)damage=Math.nextDown(damage);
            for(var c:plan.targets){
                var src=mage.method_48923().method_48802(mage);
                if(src.method_5526()!=mage||src.method_5529()!=mage||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                    ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)
                    ||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var p=authority.reserve(s,a,c,src,damage,t);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c
                    ||p.source!=src||p.amount!=damage||p.tick!=t||!p.exclusive||permitIds.size()>=65536||permitIds.contains(p.id)||used.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
                permitIds.add(p.id);used.put(p.operation,Boolean.TRUE);prepared.add(new Prepared(p,c));}
            operations.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!plan.equals(plan(s,a,t))){revoke();return no(State.UNKNOWN);}
            if(k==Skill.LENS){
                if(!authority.lensSettled(s,a,plan.center,t,t+140)||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                lens=new Lens(a.id,s,connection,plan.center,t,t+140,0);return new Result(State.ARMED,0,0);}
            int hits=0;var eye=v(mage.method_33571());var feet=v(mage.method_19538());float yaw=mage.method_36454();var look=v(mage.method_5828(1));
            for(var i:prepared){
                var c=i.target;var e=c.entity;if(!scope(s,t)||!eye.equals(v(mage.method_33571()))||!feet.equals(v(mage.method_19538()))||yaw!=mage.method_36454()||!look.equals(v(mage.method_5828(1)))
                    ||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||authority.classify(s,e,t)!=Classification.HOSTILE||!authority.stillReserved(i.p,t)){revoke();return no(State.UNKNOWN);}
                if(k==Skill.SHADE&&!c.equals(direct(s,e,t))||k==Skill.FOLD&&(!c.point.equals(NativeBeldumPolarity.nearest(plan.center,body(e)))||!ray(s,plan.lens==null?eye:plan.center,c.point))){revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=e.method_5643(i.p.source,damage);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),damage)){revoke();return no(State.UNKNOWN);}
                var r=authority.settled(s,i.p,did,field,t);
                if(r==null||r.observer==null||r.observer==i.p.operation||r.observer==a.classifier||r.permit!=i.p||r.source!=i.p.source||r.target!=e||r.tick!=t||r.amount!=damage||r.accepted!=did
                    ||r.field!=field||!r.ghost||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                if(!miss)hits++;}
            if(k==Skill.FOLD){lens=null;return new Result(hits>0?State.HIT:State.CONSUMED,hits,0);}
            if(hits>0&&plan.crosses&&lens!=null&&lens==plan.lens&&lens.charges<2&&t>lens.placed)lens=new Lens(lens.id,lens.scope,lens.connection,lens.center,lens.placed,lens.until,lens.charges+1);
            return new Result(hits>0?State.HIT:State.MISS,hits,lens==null?0:lens.charges);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    void cueLens(int t){if(!live(t)||busy||lens==null)return;var l=lens;if(t>=l.until||mage.field_13987!=l.connection){lens=null;return;}
        try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!owned(s,t)||!l.scope.same(s)){lens=null;return;}
            if(t%10==0&&lastCue!=t&&ray(s,v(mage.method_33571()),l.center)){lastCue=t;world.method_14166(mage,class_2398.field_11207,false,l.center.x(),l.center.y(),l.center.z(),1+l.charges,0,0,0,0);}}
        catch(RuntimeException|LinkageError ex){lens=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&mage==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;lens=null;}}
}
