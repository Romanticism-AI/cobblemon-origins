package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.DreepyDriftline.Lane;
import static origins.partybond.root.DreepyDriftline.Affinity;

/** OFF native base F040 Driftline/Return Lane, exact observed hit mask; no Canted Rest, no spawned projectile. */
final class NativeDreepyDriftline{
    enum Element{DRAGON,GHOST}
    enum Technique{DRIFTLINE(7,160,120,Element.DRAGON),RETURN_LANE(7,220,105,Element.GHOST);
        final int cast,cd,pct;final Element element;Technique(int cast,int cd,int pct,Element e){this.cast=cast;this.cd=cd;this.pct=pct;this.element=e;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,MARKED,RETURNED,FALLBACK,UNKNOWN}
    enum Classification{HOSTILE,EXCLUDED,UNKNOWN}
    record Result(State state,int hits,boolean guide){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID dreepy,NativeLitwickWicklight.Room room,
                 Affinity affinity,int slot,class_1799 hand,boolean knownBase){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&dreepy!=null&&!dreepy.equals(new UUID(0,0))&&room!=null
            &&room.generation()!=null&&room.collider()!=null&&(affinity==Affinity.DRAGON||affinity==Affinity.GHOST)&&slot>=0&&slot<=8&&hand!=null&&knownBase;}
        boolean root(Scope x){return x!=null&&valid()&&x.valid()&&session==x.session&&life==x.life&&profile==x.profile&&bond==x.bond&&dreepy.equals(x.dreepy)
            &&room.equals(x.room)&&room.generation()==x.room.generation()&&room.collider()==x.room.collider()&&affinity==x.affinity;}
        boolean same(Scope x){return root(x)&&slot==x.slot&&hand==x.hand;}}
    record Action(UUID id,Object cue,Technique technique,int milliB,Object classifier,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&technique==a.technique&&milliB==a.milliB&&classifier!=null&&classifier==a.classifier&&exclusive&&a.exclusive;}}
    record Cooldown(Object ledger,Object cue,UUID owner,Technique technique,int tick,int until){
        boolean valid(Action a,UUID who,int t){return ledger!=null&&ledger!=cue&&cue==a.cue&&owner!=null&&owner.equals(who)&&technique==a.technique&&tick==t&&until==t+a.technique.cd;}}
    record Contact(PokemonEntity target,UUID id,V point){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,Element element,boolean noProc){}
    record Guide(UUID id,V end,Set<UUID> hitIds,Set<UUID> pokeIds,int until,Scope scope,Object connection){}
    record Plan(Lane lane,Guide guide,boolean fallback,List<Contact> contacts){}
    record Pending(Object cue,Scope scope,Action action,Plan plan,int due,Object connection){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int tick);
        Action action(Scope s,Object cue,Technique k,Step step,int tick);
        boolean accepted(Scope s,Action a,Object cue,Step step,int tick);
        Classification classify(Scope scope,PokemonEntity target,int tick);
        boolean ready(Scope scope,Technique technique,int tick);
        Cooldown reserveCooldown(Scope scope,Action a,int tick,int until);
        boolean retained(Cooldown c,int tick);
        Permit reserve(Scope scope,Action a,Contact target,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope scope,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,int tick);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),used=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>();
    private Pending pending;private Guide guide;private Object connection;private boolean busy,retired;private int lastGuideCue=-1;
    private NativeDreepyDriftline(MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility e,Authority a){server=s;world=w;hunter=h;eligibility=e;authority=a;}
    static NativeDreepyDriftline candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility.PrivateAdmission admission,Authority a,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeDreepyDriftline(null,null,null,null,null);
        if(s==null||w==null||h==null||admission==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||h.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing native F040 exact admitted scope");
        return new NativeDreepyDriftline(s,w,h,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),a);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world&&hunter.method_5805()&&!hunter.method_31481()
        &&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||hunter.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,hunter,t))
        &&hunter.method_31548().field_7545==s.slot&&hunter.method_6047()==s.hand;}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,hunter,t,s.dreepy);return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE
        &&"F040".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private static Body bodyNative(class_1309 e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e
        ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()
        &&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double width){return new class_238(Math.min(a.x(),b.x())-width,Math.min(a.y(),b.y())-width,Math.min(a.z(),b.z())-width,
        Math.max(a.x(),b.x())+width,Math.max(a.y(),b.y())+width,Math.max(a.z(),b.z())+width);}
    private boolean loaded(class_238 b,Scope s){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(V a,V b,Scope s){return loaded(box(a,b,0),s)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
        class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter)).method_17783()==class_239.class_240.field_1333;}
    static int nominalMilli(int b,Technique k,boolean fallback){return b<=0||b>1_000_000||k==null||fallback&&k!=Technique.RETURN_LANE?0:(int)((long)b*(fallback?95:k.pct)/100);}
    private static float amount(int b,Technique k,boolean fallback){double x=nominalMilli(b,k,fallback)/1000d;float f=(float)x;return f>x?Math.nextDown(f):f;}
    private Plan inspect(Scope s,Technique k,int t){
        var eye=v(hunter.method_33571());var look=v(hunter.method_5828(1));double yaw=Math.toRadians(hunter.method_36454());
        Guide g=k==Technique.RETURN_LANE?guide:null;boolean fallback=k==Technique.RETURN_LANE&&g==null;
        Lane lane=k==Technique.DRIFTLINE?new Lane(eye,new V(eye.x()-12*Math.sin(yaw),eye.y(),eye.z()+12*Math.cos(yaw)),.5):
            fallback?new Lane(eye,new V(eye.x()+look.x()*8,eye.y()+look.y()*8,eye.z()+look.z()*8),0):new Lane(g.end,eye,.625);
        if(lane.from().distance2(lane.to())<=1e-12||lane.from().distance2(lane.to())>128*128||!loaded(box(lane.from(),lane.to(),Math.max(.001,lane.halfWidth())),s))return null;
        var list=new ArrayList<Contact>();var seen=new HashSet<UUID>();var pokemon=new HashSet<UUID>();
        if(fallback){
            // First actual living collider, not first eligible entity behind an excluded or allied body.
            class_1309 first=null;V contact=null;double best=Double.POSITIVE_INFINITY;
            for(var e:world.method_8333(hunter,box(lane.from(),lane.to(),.001),x->x instanceof class_1309&&x.method_5805())){
                var living=(class_1309)e;var b=bodyNative(living);var p=NativeVanilliteIceBeam.contact(eye,look,b.min(),b.max(),8);
                if(p==null)continue;double d=eye.distance2(p);if(Math.abs(d-best)<1e-12)return null;if(d<best){best=d;first=living;contact=p;}}
            if(first==null||!(first instanceof PokemonEntity e)||!wild(e)||authority.classify(s,e,t)!=Classification.HOSTILE||!ray(eye,contact,s))return null;
            lane=new Lane(eye,contact,0);list.add(new Contact(e,e.method_5667(),contact));
        }else{
            if(!ray(lane.from(),lane.to(),s))return null;
            for(var any:world.method_8333(hunter,box(lane.from(),lane.to(),lane.halfWidth()),x->x instanceof PokemonEntity)){
                var e=(PokemonEntity)any;if(!wild(e))continue;var b=body(e);var p=DreepyLaneContact.contact(lane,b.min(),b.max());
                if(p==null||!ray(lane.from(),p,s)||!ray(p,lane.to(),s))continue;
                var kind=authority.classify(s,e,t);if(kind==null||kind==Classification.UNKNOWN)return null;if(kind!=Classification.HOSTILE)continue;
                UUID pid=e.getPokemon().getUuid();if(pid==null||!seen.add(e.method_5667())||!pokemon.add(pid)||list.size()>=128)return null;
                if(g!=null&&(g.hitIds.contains(e.method_5667())||g.pokeIds.contains(pid)))continue;
                list.add(new Contact(e,e.method_5667(),p));
            }
            list.sort(Comparator.comparing(Contact::id));
        }
        return scope(s,t)?new Plan(lane,g,fallback,List.copyOf(list)):null;
    }
    private record Prepared(Permit permit,PokemonEntity target,UUID pokemon){}
    private static Result no(State s){return new Result(s,0,false);}
    Result cast(Object cue,int t,Step step,Technique k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-220)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(guide!=null&&(t>=guide.until||guide.connection!=hunter.field_13987))guide=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.technique!=k))return no(State.REFUSED);
        busy=true;connection=hunter.field_13987;
        try{
            var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);
            if(guide!=null&&!guide.scope.root(s))guide=null;
            var a=authority.action(s,cue,k,step,t);
            if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.technique!=k||a.milliB<=0||a.milliB>1_000_000||a.classifier==null||a.classifier==cue
                ||!a.exclusive||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var p=inspect(s,k,t);if(p==null||!p.equals(inspect(s,k,t)))return no(State.REFUSED);
            if(step==Step.AIM){
                if(!authority.ready(s,k,t))return no(State.REFUSED);
                pending=new Pending(cue,s,a,p,t+7,connection);return no(State.WINDUP);
            }
            var old=pending;pending=null;
            if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||old.plan.guide!=p.guide||old.plan.fallback!=p.fallback
                ||k==Technique.DRIFTLINE&&!old.plan.lane.equals(p.lane)||p.fallback&&old.plan.contacts.getFirst().target!=p.contacts.getFirst().target
                ||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            var pre=new ArrayList<Prepared>();float dmg=amount(a.milliB,k,p.fallback);
            for(var c:p.contacts){
                var src=hunter.method_48923().method_48802(hunter);
                if(src.method_5526()!=hunter||src.method_5529()!=hunter||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                    ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)
                    ||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
                var permit=authority.reserve(s,a,c,src,dmg,t);
                if(permit==null||permit.id==null||permit.id.equals(new UUID(0,0))||permit.operation==null||permit.operation==cue||permit.action!=a||permit.contact!=c
                    ||permit.source!=src||permit.amount!=dmg||permit.tick!=t||!permit.exclusive||permits.size()>=65536||permits.contains(permit.id)
                    ||used.containsKey(permit.operation)||!authority.stillReserved(permit,t))return no(State.REFUSED);
                permits.add(permit.id);used.put(permit.operation,Boolean.TRUE);pre.add(new Prepared(permit,c.target,c.target.getPokemon().getUuid()));
            }
            ops.put(cue,Boolean.TRUE);var cd=authority.reserveCooldown(s,a,t,t+k.cd);
            if(cd==null||!cd.valid(a,hunter.method_5667(),t)||!authority.retained(cd,t)||!p.equals(inspect(s,k,t))){revoke();return no(State.UNKNOWN);}
            var hit=new HashSet<UUID>();var hitPokemon=new HashSet<UUID>();var eye=v(hunter.method_33571());var look=v(hunter.method_5828(1));float yaw=hunter.method_36454();
            for(var i:pre){
                var c=i.permit.contact;var target=i.target;if(!scope(s,t)||!eye.equals(v(hunter.method_33571()))||yaw!=hunter.method_36454()||!look.equals(v(hunter.method_5828(1)))||!wild(target)||!i.pokemon.equals(target.getPokemon().getUuid())
                    ||authority.classify(s,target,t)!=Classification.HOSTILE||!authority.stillReserved(i.permit,t)){revoke();return no(State.UNKNOWN);}
                var b=body(target);var point=p.fallback?NativeVanilliteIceBeam.contact(eye,look,b.min(),b.max(),8):DreepyLaneContact.contact(p.lane,b.min(),b.max());
                if(point==null||!point.equals(c.point)||!ray(p.lane.from(),c.point,s)||!p.fallback&&!ray(c.point,p.lane.to(),s)){revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,target,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
                boolean did=target.method_5643(i.permit.source,dmg);
                var after=NativeWildDamageEvidence.observe(world,target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),dmg)){revoke();return no(State.UNKNOWN);}
                var receipt=authority.settled(s,i.permit,did,field,t);
                if(receipt==null||receipt.observer==null||receipt.observer==i.permit.operation||receipt.observer==a.classifier||receipt.permit!=i.permit||receipt.source!=i.permit.source
                    ||receipt.target!=target||receipt.tick!=t||receipt.amount!=dmg||receipt.accepted!=did||receipt.field!=field||receipt.element!=k.element||!receipt.noProc
                    ||!scope(s,t)||!authority.retained(cd,t)){revoke();return no(State.UNKNOWN);}
                if(!miss){hit.add(c.id);hitPokemon.add(i.pokemon);}
            }
            if(k==Technique.DRIFTLINE){
                guide=new Guide(a.id,p.lane.to(),Set.copyOf(hit),Set.copyOf(hitPokemon),t+60,s,connection);return new Result(State.MARKED,hit.size(),true);
            }
            guide=null;return new Result(p.fallback?State.FALLBACK:State.RETURNED,hit.size(),false);
        }catch(RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}
        finally{busy=false;connection=null;}
    }
    /** Optional owner-only non-interactive guide cue; no visibility through opaque blocks. */
    void cueGuide(int t){
        if(!live(t)||busy||guide==null)return;var g=guide;
        if(t>=g.until||hunter.field_13987!=g.connection){guide=null;return;}
        try{
            var s=authority.current(server,world,hunter,t);
            if(!scope(s,t)||!s.root(g.scope)||!owned(s,t)){guide=null;return;}
            if(t%5==0&&lastGuideCue!=t&&ray(v(hunter.method_33571()),g.end,s)){lastGuideCue=t;world.method_14166(hunter,class_2398.field_11207,false,g.end.x(),g.end.y(),g.end.z(),1,0,0,0,0);}
        }catch(RuntimeException|LinkageError invalid){guide=null;}
    }
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 h){return !retired&&server!=null&&server==s&&world==w&&hunter==h;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;guide=null;}}
}
