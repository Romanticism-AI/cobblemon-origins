package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.stats.Stats;
import com.cobblemon.mod.common.api.moves.Moves;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.*;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import java.util.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** Actual optional native selected guardian specimen factory/insertion.
 * Independent signed corrected deployment, original seats, one-attempt durable
 * ledger and exact native ENTITY_LOAD correlation are prerequisites. Default OFF. */
final class GuardianSelectedSpawnHost implements AutoCloseable {
    interface Host{
        default boolean exactCurrent(GuardianSelectedNativeScope.Permit p,class_3218 w,long now){return false;}
        default boolean originalSeats(GuardianSelectedNativeScope.Permit p,List<class_3222> actors,long now){return false;}
        default boolean durablePrepared(Prepared p,long now){return false;}
        default boolean beginInsertion(Prepared p,long now){return false;}
        default boolean durableBound(Bound b,long now){return false;}
        default void prepared(Prepared p){}
        default void bound(Bound b){}
        default void uncertain(Prepared p){}
    }
    record Identity(UUID entity,UUID pokemon){}
    static final class Prepared{
        private final GuardianSelectedNativeScope.Permit permit;private final GuardianSelectedNativeScope.Selected selected;private final List<PokemonEntity> entities;private final List<class_3222> actors;private final List<Stage33ReturnPathWitness.Session> sessions;private final List<Identity> ids;private final long tick;
        private Prepared(GuardianSelectedNativeScope.Permit p,GuardianSelectedNativeScope.Selected s,List<PokemonEntity> e,List<class_3222> a,List<Stage33ReturnPathWitness.Session> original,long t){permit=p;selected=s;entities=List.copyOf(e);actors=List.copyOf(a);sessions=List.copyOf(original);ids=e.stream().map(x->new Identity(x.method_5667(),x.getPokemon().getUuid())).toList();tick=t;}
        GuardianSelectedNativeScope.Permit permit(){return permit;}GuardianSelectedNativeScope.Selected selected(){return selected;}long tick(){return tick;}
        List<Identity> identities(){return ids;}
    }
    static final class Bound{
        private final Prepared prepared;private final long tick;private final Set<UUID> groundAttempts=new HashSet<>(),groundWitnesses=new HashSet<>();
        private Bound(Prepared p,long t){prepared=p;tick=t;}
        Prepared prepared(){return prepared;}long tick(){return tick;}
        List<PokemonEntity> entities(){return prepared.entities;}
        List<class_3222> actors(){return prepared.actors;}
        List<Stage33ReturnPathWitness.Session> sessions(){return prepared.sessions;}
    }
    record Wire(byte[] raw,String mac){Wire{raw=raw.clone();}@Override public byte[] raw(){return raw.clone();}}
    private static Wire wire(Prepared p,String phase,long observed,byte[] signingKey){
        if(p==null||observed<p.tick||signingKey==null||signingKey.length!=32||Arrays.equals(signingKey,new byte[32]))return null;
        var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(p.permit.scope()));v.put("run",p.permit.run());v.put("site",p.permit.site());v.put("mode",p.permit.mode().name());v.put("nonce",Stage33SoloGuardianEventExporter.hex(p.permit.nonce()));v.put("permitSha",p.permit.permitSha());v.put("selection",p.selected.selectionManifest());v.put("geometry",p.selected.geometryManifest());v.put("specimens",p.identities().stream().map(x->List.of(Stage33SoloGuardianEventExporter.hex(x.entity()),Stage33SoloGuardianEventExporter.hex(x.pokemon()))).toList());v.put("prepared",p.tick);v.put("observed",observed);
        var raw=Stage33PairGuardianEventExporter.canonical(List.of("ORIGINS-STAGE33-SELECTED-GUARDIAN-"+phase+"-V1",v));return new Wire(raw,GuardianMultiReviewReceipt.mac(signingKey,raw));
    }
    static Wire preparedWire(Prepared p,byte[] key){return p==null?null:wire(p,"PREPARED",p.tick(),key);}
    static Wire boundWire(Bound b,byte[] key){return b==null?null:wire(b.prepared(),"BOUND",b.tick(),key);}
    private static final Map<MinecraftServer,GuardianSelectedSpawnHost> ACTIVE=new IdentityHashMap<>();
    private static boolean registered,registrationPoisoned;
    private final class_3218 world;private final Host host;private final byte[] key;
    private final Map<String,Prepared> pending=new HashMap<>();private final Map<String,Bound> bounds=new HashMap<>();private final Set<String> attempted=new HashSet<>();
    private PokemonEntity loading;private boolean sawLoad,duplicate,closed;
    private GuardianSelectedSpawnHost(class_3218 w,Host h,byte[] k){world=w;host=h;key=k.clone();}
    static synchronized GuardianSelectedSpawnHost candidate(boolean explicit,class_3218 w,Host h,byte[] key,String independentPin){
        if(!explicit||w==null||h==null||key==null||key.length!=32||Arrays.equals(key,new byte[32])||!Stage33SoloGuardianEventExporter.sha(key).equals(independentPin)||!Stage33ReturnEventExporter.context(w)||!GuardianSelectedNativeGuard.transformed()||ACTIVE.containsKey(w.method_8503())||registrationPoisoned)return null;
        try{
            if(!registered){registrationPoisoned=true;ServerEntityEvents.ENTITY_LOAD.register((e,actual)->{var x=ACTIVE.get(actual.method_8503());if(x!=null)x.loaded(e,actual);});registered=true;registrationPoisoned=false;}
            var x=new GuardianSelectedSpawnHost(w,h,key);ACTIVE.put(w.method_8503(),x);return x;
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    private void loaded(class_1297 e,class_3218 w){if(e==loading&&w==world&&w.method_8503().method_18854()){if(sawLoad)duplicate=true;else sawLoad=true;}}
    private static GuardianSelectedSpecimenFactory.Target target(GuardianSelectedNativeScope.Profile spec){return new GuardianSelectedSpecimenFactory.Target(spec.species(),spec.level(),spec.ability(),spec.moves(),spec.alpha(),spec.seat().x(),spec.seat().y(),spec.seat().z());}
    static PokemonEntity build(class_3218 world,GuardianSelectedNativeScope.Profile spec){try{var entity=GuardianSelectedSpecimenFactory.build(world,target(spec));return specimen(world,spec,entity,false)?entity:null;}catch(RuntimeException|LinkageError denied){return null;}}
    static boolean shape(GuardianSelectedNativeScope.Profile spec,Pokemon p){return GuardianSelectedSpecimenFactory.shape(target(spec),p);}
    static boolean specimen(class_3218 w,GuardianSelectedNativeScope.Profile spec,PokemonEntity e,boolean inserted){
        if(e==null||e.method_37908()!=w||!e.method_5805()||e.method_31481()||e.isBattleClone()||e.isBattling()||e.getBattleId()!=null||!e.isUncatchable()||!GuardianSelectedNativeGuard.marked(e)||!e.method_5987())return false;
        var p=e.getPokemon();if(p==null||!GuardianSelectedNativeScope.stockAssociation(p.getEntity()==e,p.getEntity()==null,false,false,0,0)||p.getOwnerUUID()!=null||p.isBattleClone()||p.getOriginalTrainer()!=null||p.getOriginalTrainerType()!=OriginalTrainerType.NONE||p.getStoreCoordinates().get()!=null||!p.isUncatchable()||!shape(spec,p))return false;
        if(!FiftyRegionalAdmission.real(e.method_5667())||!FiftyRegionalAdmission.real(p.getUuid())||e.method_5667().equals(p.getUuid())||(inserted?w.method_14190(e.method_5667())!=e:w.method_14190(e.method_5667())!=null))return false;
        var c=spec.seat();var b=e.method_5829();
        return Math.abs(e.method_23317()-c.x()-.5)<=.125&&Math.abs(e.method_23318()-c.y())<=.125&&Math.abs(e.method_23321()-c.z()-.5)<=.125&&GuardianSelectedNativeScope.bodyEnvelope(spec,b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324,false)&&w.method_8587(e,b)
            &&w.method_8333(e,b,x->x instanceof class_1309&&x.method_5805()).isEmpty();
    }
    private boolean raw(GuardianSelectedNativeScope.Selected s){
        for(var e:s.witnesses().entrySet()){var c=e.getKey();var chunk=world.method_14178().method_21730(c.x()>>4,c.z()>>4);if(chunk==null)return false;var state=chunk.method_8320(new class_2338(c.x(),c.y(),c.z()));if(!state.method_26227().method_15769()||!e.getValue().equals(class_7923.field_41175.method_10221(state.method_26204()).toString()))return false;}return true;
    }
    private boolean exactActors(GuardianSelectedNativeScope.Permit p,List<class_3222> actors,long now){
        if(actors==null||actors.size()!=p.seats().size()||now<p.issued()||now>=p.expires()||!host.exactCurrent(p,world,now)||!host.originalSeats(p,actors,now))return false;
        try{var field=class_8609.class.getDeclaredField("field_45013");if(!field.trySetAccessible())return false;
            for(int i=0;i<actors.size();i++){var a=actors.get(i);var seat=p.seats().get(i);if(a==null||!seat.actor().equals(a.method_5667())||a.method_45163()==null||!seat.session().equals(a.method_45163().comp_1085())||a.field_13987==null||!FiftyRegionalAdmission.actor(world.method_8503(),world,a,a.method_45163(),(class_2535)field.get(a.field_13987)))return false;}
            return world.method_8510()==now;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
    }
    Prepared prepare(Map<String,String> scope,byte[] rawPermit,String tag,byte[] pairSelection,byte[] soloSelection,byte[] lowerProfile,byte[] geometry,List<class_3222> actors){
        if(closed||!world.method_8503().method_18854())return null;
        try{
            long now=world.method_8510();var p=GuardianSelectedNativeScope.verify(scope,rawPermit,tag,key,now);
            if(p==null||pending.containsKey(p.run())||bounds.containsKey(p.run())||attempted.contains(p.run())||pending.size()>=9||!exactActors(p,actors,now))return null;
            var s=GuardianSelectedNativeScope.select(p,pairSelection,soloSelection,lowerProfile,geometry);if(s==null||!raw(s))return null;
            var entities=new ArrayList<PokemonEntity>();for(var spec:s.profiles()){var e=build(world,spec);if(e==null)return null;entities.add(e);}
            var original=new ArrayList<Stage33ReturnPathWitness.Session>();
            try{var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return null;for(var a:actors){var session=Stage33ReturnEventExporter.session(world,a,f);if(session==null)return null;original.add(session);}}catch(ReflectiveOperationException denied){return null;}
            var prepared=new Prepared(p,s,entities,actors,original,now);
            if(!aliases(prepared,false)||!exactActors(p,actors,now)||!raw(s))return null;
            pending.put(p.run(),prepared);try{host.prepared(prepared);}catch(RuntimeException|LinkageError uncertain){pending.remove(p.run());attempted.add(p.run());host.uncertain(prepared);return null;}
            return prepared;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private boolean aliases(Prepared p,boolean inserted){
        var all=new HashSet<UUID>();for(var s:p.permit.seats()){all.add(s.actor());all.add(s.session());all.add(s.lead());}
        for(int n=0;n<p.entities.size();n++){var e=p.entities.get(n);var i=p.identities().get(n);if(!i.entity().equals(e.method_5667())||!i.pokemon().equals(e.getPokemon().getUuid())||!all.add(i.entity())||!all.add(i.pokemon()))return false;}
        int count=0;var seen=Collections.newSetFromMap(new IdentityHashMap<PokemonEntity,Boolean>());
        for(var d:world.method_8503().method_3738())for(var e:d.method_27909()){
            if(++count>8192)return false;if(e instanceof PokemonEntity m&&p.entities.contains(m)){if(!inserted||!seen.add(m))return false;continue;}
            if(p.identities().stream().anyMatch(x->x.entity().equals(e.method_5667())||x.pokemon().equals(e.method_5667())))return false;
            if(e instanceof PokemonEntity m&&m.getPokemon()!=null&&p.identities().stream().anyMatch(x->x.entity().equals(m.getPokemon().getUuid())||x.pokemon().equals(m.getPokemon().getUuid())))return false;
        }
        return seen.size()==(inserted?p.entities.size():0);
    }
    private boolean sameSessions(Prepared p){
        try{var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return false;for(int i=0;i<p.actors.size();i++)if(!p.sessions.get(i).same(Stage33ReturnEventExporter.session(world,p.actors.get(i),f)))return false;return true;}
        catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
    }
    Bound insert(Prepared p){
        if(closed||p==null||!world.method_8503().method_18854()||pending.get(p.permit.run())!=p)return null;
        long now=world.method_8510();
        if(!sameSessions(p)||!exactActors(p.permit,p.actors,now)||!raw(p.selected)||!aliases(p,false)||!host.durablePrepared(p,now)||!host.beginInsertion(p,now))return null;
        pending.remove(p.permit.run());attempted.add(p.permit.run());
        try{
            for(int i=0;i<p.entities.size();i++){
                var e=p.entities.get(i);var s=p.selected.profiles().get(i);
                if(!sameSessions(p)||!specimen(world,s,e,false)||!exactActors(p.permit,p.actors,now))throw new IllegalStateException();
                loading=e;sawLoad=false;duplicate=false;boolean added=world.method_18768(e);loading=null;
                if(!added||!sawLoad||duplicate||!specimen(world,s,e,true)||world.method_8510()!=now)throw new IllegalStateException();
            }
            if(!sameSessions(p)||!aliases(p,true)||!raw(p.selected)||!exactActors(p.permit,p.actors,now))throw new IllegalStateException();
            var bound=new Bound(p,now);bounds.put(p.permit.run(),bound);host.bound(bound);return bound;
        }catch(RuntimeException|LinkageError uncertain){
            loading=null;bounds.remove(p.permit.run());
            for(var e:p.entities)try{if(world.method_14190(e.method_5667())==e&&!e.isBattling())e.method_31472();}catch(RuntimeException|LinkageError ignored){}
            host.uncertain(p);return null;
        }
    }
    void abandon(Prepared p){
        if(p!=null&&world.method_8503().method_18854()&&pending.remove(p.permit.run(),p)){attempted.add(p.permit.run());host.uncertain(p);}
    }
    boolean structurallyReady(Bound b){return ready(b,false);}
    boolean ready(Bound b){return ready(b,true);}
    private boolean ready(Bound b,boolean requireGround){try{
        if(closed||b==null||bounds.get(b.prepared.permit.run())!=b||!host.durableBound(b,world.method_8510())||!exactActors(b.prepared.permit,b.prepared.actors,world.method_8510())||!sameSessions(b.prepared)||!raw(b.prepared.selected)||!aliases(b.prepared,true))return false;
        long now=world.method_8510();
        for(int i=0;i<b.entities().size();i++){
            var e=b.entities().get(i);if(!specimen(world,b.prepared.selected.profiles().get(i),e,true))return false;
            var bBox=e.method_5829();if(!GuardianSelectedNativeScope.bodyEnvelope(b.prepared.selected.profiles().get(i),bBox.field_1323,bBox.field_1322,bBox.field_1321,bBox.field_1320,bBox.field_1325,bBox.field_1324,true))return false;
            var association=e.getPokemon().getEntity();
            if(!GuardianSelectedNativeScope.stockAssociation(association==e,association==null,true,!requireGround||e.method_24828()||b.groundWitnesses.contains(e.method_5667())&&GuardianSelectedSpecimenFactory.hoverSupported(world,target(b.prepared.selected.profiles().get(i)),e),b.tick(),now))return false;
        }
        return true;
    }catch(RuntimeException|LinkageError denied){return false;}}
    /** Called only after independent signed future battle due is current.
     * One actual ground-collision witness per original; never pre-ground on
     * an earlier tick or retry a failed native contact. */
    boolean groundedForDispatch(Bound b){if(!structurallyReady(b))return false;
        for(int i=0;i<b.entities().size();i++){var e=b.entities().get(i);if(!e.method_24828()){
            if(!b.groundAttempts.add(e.method_5667())||!GuardianSelectedSpecimenFactory.confirmGroundContact(world,target(b.prepared.selected.profiles().get(i)),e))return false;b.groundWitnesses.add(e.method_5667());
        }}
        return ready(b);
    }
    /** Active battle may contain an already fainted opponent; room authority
     * is still the retained exact bound and original player seats, not a
     * claim that every original specimen is physically loaded after faint. */
    boolean roomGeometryCurrent(Bound b,long now){try{return !closed&&b!=null&&world.method_8503().method_18854()&&world.method_8510()==now&&bounds.get(b.prepared.permit.run())==b&&b.entities().stream().allMatch(GuardianSelectedNativeGuard::marked)&&exactActors(b.prepared.permit,b.prepared.actors,now)&&sameSessions(b.prepared)&&raw(b.prepared.selected);}catch(RuntimeException|LinkageError denied){return false;}}
    @Override public void close(){if(!world.method_8503().method_18854())throw new IllegalStateException("native thread");closed=true;ACTIVE.remove(world.method_8503());for(var p:pending.values())host.uncertain(p);pending.clear();}

 boolean attached(){return !closed&&world.method_8503().method_18854()&&ACTIVE.get(world.method_8503())==this;}
 void forgetCompleted(Bound b){if(b!=null&&world.method_8503().method_18854())bounds.remove(b.prepared().permit().run(),b);}
}
