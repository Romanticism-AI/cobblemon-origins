package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** F073 OFF private last-visible history. No hidden-coordinate read on OCCLUDED/INVALID branch. */
final class NativeGrowlitheKeenNose {
    enum Sight{VISIBLE,OCCLUDED,INVALID}
    enum State{OFF,REFUSED,ARMED,VISIBLE,LAST_BEARING,NONE}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean exactFire){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&exactFire;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}}
    record Seen(UUID entity,UUID specimen,PokemonEntity original,Sight sight,V visiblePoint,Object evaluator,int tick){
        boolean same(Seen s){return s!=null&&entity!=null&&entity.equals(s.entity)&&specimen!=null&&specimen.equals(s.specimen)&&original==s.original&&sight==s.sight&&Objects.equals(visiblePoint,s.visiblePoint)&&evaluator!=null&&evaluator==s.evaluator&&tick==s.tick;}}
    record Result(State state,V lastVisible,int until){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        /** Complete admitted direct-hit stream; no concealed or despawned target can be classified OCCLUDED. */
        boolean complete(Scope s,int t);
        boolean accepted(Scope s,NativePackCueObservation.Receipt exact,int t);
        /** Never supplies a position for OCCLUDED/INVALID, does not query concealed entity coordinates. */
        Seen sight(Scope scope,UUID entity,UUID pokemon,int t);
    }
    private record Track(UUID entity,UUID specimen,PokemonEntity original,V last,int expires){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 owner;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;
    private Track track;private Scope bound;private Object connection;private int last=-1,lastPacket=-1;private boolean busy,retired;
    private final Set<Object> events=Collections.newSetFromMap(new IdentityHashMap<>()),actions=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<NativeWildDamageEvidence.FieldKey> fields=new HashSet<>();
    private NativeGrowlitheKeenNose(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l){server=s;world=w;owner=p;eligibility=e;authority=a;ledger=l;}
    static NativeGrowlitheKeenNose candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeGrowlitheKeenNose(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F073 native sight");
        return new NativeGrowlitheKeenNose(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&owner.method_37908()==world&&owner.method_5805()&&!owner.method_31481()&&owner.field_13987!=null&&owner.field_13987.method_32311()==owner&&owner.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(owner.method_5667())==owner;}
    private boolean exact(Scope s,int t){return live(t)&&s!=null&&s.valid()&&s.same(authority.current(server,world,owner,t))&&authority.complete(s,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,owner,t,s.root);return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F073".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private Scope scope(int t){
        var s=authority.current(server,world,owner,t);if(!exact(s,t)||!owned(s,t)){track=null;bound=null;return null;}
        if(bound==null||!bound.same(s)||connection!=owner.field_13987||last>=0&&(t<last||t>last+1))track=null;
        bound=s;connection=owner.field_13987;last=t;if(track!=null&&track.expires>0&&t>=track.expires)track=null;return s;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean loaded(Scope s,V a,V b){
        if(a==null||b==null||!s.room.contains(a)||!s.room.contains(b))return false;
        var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return false;
        for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,a,b)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,owner)).method_17783()==class_239.class_240.field_1333;}
    private boolean sameOriginal(Seen x,PokemonEntity e){
        if(x==null||e==null||x.original!=e||x.entity==null||!x.entity.equals(e.method_5667())||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(x.entity)!=e||e.isBattling()||e.getBattleId()!=null||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&x.specimen!=null&&x.specimen.equals(p.getUuid())&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private boolean visible(Scope s,Seen x,int t){
        if(x==null||x.sight!=Sight.VISIBLE||x.tick!=t||x.visiblePoint==null||!x.visiblePoint.valid()||!sameOriginal(x,x.original))return false;
        // Position/body is accessed exclusively under independently classified VISIBLE.
        var b=x.original.method_5829();var body=new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));
        var eye=v(owner.method_33571());return body.includes(x.visiblePoint)&&eye.distance2(x.visiblePoint)<=196&&ray(s,eye,x.visiblePoint);}
    private static Result no(State s){return new Result(s,null,0);}
    Result hit(NativePackCueObservation.Receipt hit,int t){
        if(!live(t)||busy||hit==null||t>Integer.MAX_VALUE-140)return no(State.OFF);
        busy=true;
        try{var s=scope(t);if(s==null||hit.actor()!=owner||hit.session()!=s.session||hit.tick()!=t||!hit.current(server,world,t)||!authority.accepted(s,hit,t)||hit.field()==null||!hit.field().confirmedTarget(world,hit.target(),t))return no(State.REFUSED);
            if(events.size()>=65536||actions.size()>=65536||fields.size()>=65536){retired=true;track=null;return no(State.OFF);}
            if(events.contains(hit.event())||actions.contains(hit.action())||fields.contains(hit.field().fieldKey()))return no(State.REFUSED);
            events.add(hit.event());actions.add(hit.action());fields.add(hit.field().fieldKey());
            long now=world.method_8510();var account=owner.method_5667();if(!ledger.ready(account,SouthernDirectCooldownLedger.Lane.KEEN_NOSE,now))return no(State.REFUSED);
            var e=hit.target();var pokemon=e.getPokemon();if(pokemon==null||pokemon.getUuid()==null)return no(State.REFUSED);
            var x=authority.sight(s,e.method_5667(),pokemon.getUuid(),t);
            if(!visible(s,x,t)||x.original!=e||!x.same(authority.sight(s,x.entity,x.specimen,t)))return no(State.REFUSED);
            var cd=ledger.reserve(account,s.root,SouthernDirectCooldownLedger.Lane.KEEN_NOSE,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!exact(s,t)||!authority.accepted(s,hit,t)||!x.same(authority.sight(s,x.entity,x.specimen,t))){retired=true;track=null;return no(State.REFUSED);}
            track=new Track(x.entity,x.specimen,e,x.visiblePoint,0);return no(State.ARMED);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;track=null;return no(State.REFUSED);}finally{busy=false;}}
    static V bearing(V eye,V last){if(eye==null||last==null||!eye.valid()||!last.valid())return null;double distance=Math.sqrt(eye.distance2(last));if(!Double.isFinite(distance)||distance<1e-6)return null;double scale=Math.min(.8,distance)/distance;return new V(eye.x()+(last.x()-eye.x())*scale,eye.y()+(last.y()-eye.y())*scale,eye.z()+(last.z()-eye.z())*scale);}
    Result observe(int t){
        if(!live(t)||busy||t>Integer.MAX_VALUE-140){track=null;return no(State.OFF);}busy=true;
        try{var s=scope(t);if(s==null)return no(State.REFUSED);var k=track;if(k==null)return no(State.NONE);
            var x=authority.sight(s,k.entity,k.specimen,t);if(x==null||x.sight==null||x.tick!=t||!k.entity.equals(x.entity)||!k.specimen.equals(x.specimen)||x.original!=k.original||!x.same(authority.sight(s,k.entity,k.specimen,t))||x.sight==Sight.INVALID){track=null;return no(State.REFUSED);}
            if(x.sight==Sight.VISIBLE){if(!visible(s,x,t)){track=null;return no(State.REFUSED);}track=k.expires>0?null:new Track(k.entity,k.specimen,k.original,x.visiblePoint,0);return no(State.VISIBLE);}
            // No call to target body/position or world lookup on this branch: exact retained last point only.
            if(x.visiblePoint!=null){track=null;return no(State.REFUSED);}
            if(k.expires==0)track=new Track(k.entity,k.specimen,k.original,k.last,t+50);
            if(t%10==0&&t!=lastPacket){lastPacket=t;var eye=v(owner.method_33571());var b=bearing(eye,k.last);if(b!=null&&ray(s,eye,b))world.method_14166(owner,class_2398.field_11205,false,b.x(),b.y(),b.z(),2,0,0,0,0);}
            return new Result(State.LAST_BEARING,k.last,track.expires);
        }catch(RuntimeException|LinkageError ex){track=null;retired=true;return no(State.REFUSED);}finally{busy=false;}}
}
