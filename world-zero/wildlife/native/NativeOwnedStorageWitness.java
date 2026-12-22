package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.PrioritizedList;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.api.storage.PokemonStoreManager;
import com.cobblemon.mod.common.api.storage.factory.FileBackedPokemonStoreFactory;
import com.cobblemon.mod.common.api.storage.party.PlayerPartyStore;
import com.cobblemon.mod.common.api.storage.party.PartyPosition;
import com.cobblemon.mod.common.api.storage.pc.PCStore;
import com.cobblemon.mod.common.api.storage.pc.PCBox;
import com.cobblemon.mod.common.api.storage.pc.PCPosition;
import com.cobblemon.mod.common.api.storage.BottomlessStore;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.class_3222;
import net.minecraft.class_3176;
import net.minecraft.class_1937;
import net.minecraft.class_1934;
import net.minecraft.class_2535;
import net.minecraft.class_8609;

/** Read-only pinned Cobblemon native cache/physical slot bridge. No getParty/getPC
 * lazy constructors, storage writes, save, load, capture mutation or authority. */
public final class NativeOwnedStorageWitness {
    private NativeOwnedStorageWitness(){}
    record Stores(Object factory,Object partyCache,Object pcCache,PlayerPartyStore party,PCStore pc){
        boolean same(Stores x){return x!=null&&factory==x.factory&&partyCache==x.partyCache&&pcCache==x.pcCache&&party==x.party&&pc==x.pc;}
    }
    record Occupied(Pokemon pokemon,Object store,Object position,NativeCaptureInspection.Location location){}
    record Match(Pokemon pokemon,Object store,Object position,NativeCaptureInspection.Location location){
        boolean same(Match x){return x!=null&&pokemon==x.pokemon&&store==x.store&&position.equals(x.position)&&location==x.location;}
    }
    static final int PARTY_SLOTS=6,PC_BOX_SLOTS=30,MAX_PC_BOXES=333,MAX_BACKUP=10_000;
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static Object field(Class<?> owner,String name,Object obj)throws ReflectiveOperationException{
        Field f=owner.getDeclaredField(name);
        if(!f.trySetAccessible())throw new IllegalAccessException("native storage ABI inaccessible");
        return f.get(obj);
    }
    /** Only the ordinary single exact released file-backed factory is admitted.
     * Another provider could shadow the native manager's selection; never guess. */
    static Stores cached(PokemonStoreManager manager,UUID account)throws ReflectiveOperationException{
        if(manager==null||manager.getClass()!=PokemonStoreManager.class)return null;
        Object f=field(PokemonStoreManager.class,"factories",manager);
        if(f==null||f.getClass()!=PrioritizedList.class)return null;
        var it=((PrioritizedList<?>)f).iterator();
        if(!it.hasNext())return null;
        Object factory=it.next();
        if(it.hasNext()||factory==null||factory.getClass()!=FileBackedPokemonStoreFactory.class)return null;
        Object cache=field(FileBackedPokemonStoreFactory.class,"storeCaches",factory);
        if(!(cache instanceof Map<?,?> stores))return null;
        var partyCache=stores.get(PlayerPartyStore.class);var pcCache=stores.get(PCStore.class);
        // The released nested StoreCache is protected; use exact class/field
        // identity rather than widening the native release or invoking a loader.
        Class<?> cacheType=Class.forName(FileBackedPokemonStoreFactory.class.getName()+"$StoreCache",false,
            FileBackedPokemonStoreFactory.class.getClassLoader());
        if(partyCache==null||pcCache==null||partyCache.getClass()!=cacheType||pcCache.getClass()!=cacheType
            ||field(cacheType,"this$0",partyCache)!=factory||field(cacheType,"this$0",pcCache)!=factory)return null;
        Object partyMap=field(cacheType,"cacheMap",partyCache),pcMap=field(cacheType,"cacheMap",pcCache);
        if(!(partyMap instanceof Map<?,?> party)||!(pcMap instanceof Map<?,?> pc))return null;
        // isCached() itself only checks UUID key presence; retrieve exact objects instead.
        Object p=party.get(account), c=pc.get(account);
        if(p==null||c==null||p.getClass()!=PlayerPartyStore.class||c.getClass()!=PCStore.class)return null;
        var pp=(PlayerPartyStore)p;var cp=(PCStore)c;
        return account.equals(pp.getPlayerUUID())&&account.equals(pp.getUuid())&&account.equals(cp.getUuid())
            ?new Stores(factory,partyCache,pcCache,pp,cp):null;
    }
    /** Physical slot rows and the backup list must agree twice. A backup copy is
     * a conflict, not an ordinary PC capture. No index or owner string suffices. */
    private static Match sample(Stores stored,UUID account,UUID specimen,String species,Pokemon callback,boolean flagged){
        var party=stored.party();var pc=stored.pc();
        if(party.toGappyList().size()!=PARTY_SLOTS)return null;
        var boxes=pc.getBoxes();
        if(boxes==null||boxes.isEmpty()||boxes.size()>MAX_PC_BOXES)return null;
        var backup=pc.getBackupStore();
        if(backup==null||backup.getClass()!=BottomlessStore.class||backup.getPokemon().size()>MAX_BACKUP)return null;
        if(!backupClear(backup.getPokemon(),Pokemon::getUuid,specimen))return null;
        var observed=new ArrayList<Occupied>();
        for(int i=0;i<PARTY_SLOTS;i++){
            var mon=party.get(i);if(mon!=null)observed.add(new Occupied(mon,party,new PartyPosition(i),NativeCaptureInspection.Location.PARTY));
        }
        for(int b=0;b<boxes.size();b++){
            PCBox box=boxes.get(b);
            if(box==null||box.getClass()!=PCBox.class||box.getPc()!=pc||box.getBoxNumber()!=b)return null;
            for(int i=0;i<PC_BOX_SLOTS;i++){
                var mon=box.get(i);
                if(mon!=null)observed.add(new Occupied(mon,pc,new PCPosition(b,i),NativeCaptureInspection.Location.PC));
            }
        }
        var found=unique(observed,row->row.pokemon().getUuid(),specimen,row->validMember(row,account,species,callback,flagged));
        return found==null?null:new Match(found.pokemon(),found.store(),found.position(),found.location());
    }
    static <T> T unique(Iterable<T> rows,Function<T,UUID> identity,UUID specimen,Predicate<T> valid){
        T found=null;
        for(T row:rows){
            if(row==null)return null;
            UUID uuid=identity.apply(row);
            if(!id(uuid))return null;
            if(!specimen.equals(uuid))continue;
            if(found!=null||!valid.test(row))return null;
            found=row;
        }
        return found;
    }
    static <T> boolean backupClear(Iterable<T> rows,Function<T,UUID> identity,UUID specimen){
        for(T row:rows){if(row==null)return false;UUID uuid=identity.apply(row);if(!id(uuid)||specimen.equals(uuid))return false;}
        return true;
    }
    private static boolean validMember(Occupied row,UUID account,String species,Pokemon callback,boolean flagged){
        Pokemon p=row.pokemon();
        if(p.getClass()!=Pokemon.class||callback!=null&&p!=callback||p.isUncatchable()!=flagged
            ||p.isBattleClone()||!account.equals(p.getOwnerUUID())||p.getSpecies()==null
            ||p.getForm()!=p.getSpecies().getStandardForm()
            ||p.getSpecies().getResourceIdentifier()==null
            ||PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())!=p.getSpecies()
            ||!species.equals(p.getSpecies().getResourceIdentifier().toString()))return false;
        var coord=p.getStoreCoordinates();
        if(coord==null||coord.get()==null)return false;
        var c=coord.get();
        return coordinateSame(row.store(),row.position(),c.getStore(),c.getPosition())&&c.get()==p;
    }
    static boolean coordinateSame(Object selectedStore,Object selectedPosition,Object actualStore,Object actualPosition){
        return selectedStore!=null&&selectedStore==actualStore&&selectedPosition!=null&&actualPosition!=null
            &&selectedPosition.getClass()==actualPosition.getClass()&&selectedPosition.equals(actualPosition);
    }
    private static boolean secureNativePlayer(class_3222 a,UUID account)throws ReflectiveOperationException{
        var world=a.method_37908();var server=world.method_8503();
        if(!(server instanceof class_3176 d)||!server.method_18854()||!server.method_3860()||!server.method_3828()
            ||server.method_3724()||!server.method_43500()||server.method_30002()!=world
            ||!world.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        if(!cfg.field_16813||!cfg.field_39018||!cfg.field_16805||cfg.field_16818||cfg.field_16819||cfg.field_16806
            ||cfg.field_44985||!"127.0.0.1".equals(cfg.field_16829)||!"127.0.0.1".equals(server.method_3819())
            ||!"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)||!server.method_3760().method_14614())return false;
        var handler=a.field_13987;var signed=a.method_45163();var profile=a.method_7334();
        if(handler==null||handler.method_32311()!=a||signed==null||signed.method_51466()||!id(signed.comp_1085())
            ||profile==null||!account.equals(profile.getId())||!account.equals(a.method_5667())
            ||server.method_3760().method_14602(account)!=a||!server.method_3760().method_14587(profile)
            ||server.method_3760().method_14569(profile)||!a.method_5805()||a.method_31481()
            ||a.field_13974.method_14257()!=class_1934.field_9216)return false;
        Object c=field(class_8609.class,"field_45013",handler);
        return c instanceof class_2535 connection&&connection.method_10755() instanceof InetSocketAddress peer
            &&peer.getAddress()!=null&&peer.getAddress().isLoopbackAddress()&&connection.method_10758()
            &&connection.method_10771()&&!connection.method_10756();
    }
    /** Opaque native object/reference witness, never serialized across a restart. */
    public static final class Snapshot {
        private final Stores stores;
        private final Match member;
        private Snapshot(Stores stores,Match member){this.stores=stores;this.member=member;}
        public NativeCaptureInspection.Location location(){return member.location();}
        private boolean same(Snapshot other){return other!=null&&stores.same(other.stores)&&member.same(other.member);}
    }
    static Pokemon exactPokemon(Snapshot s){return s==null?null:s.member.pokemon();}
    static boolean exactCaptured(Snapshot s,UUID trainer,int level,String ball){
        if(s==null||trainer==null||level<1||level>10||!"cobblemon:poke_ball".equals(ball))return false;
        var p=s.member.pokemon();
        return trainer.equals(p.getOwnerUUID())&&p.getOriginalTrainerType()==com.cobblemon.mod.common.pokemon.OriginalTrainerType.PLAYER
            &&trainer.toString().equals(p.getOriginalTrainer())&&p.getLevel()==level&&p.getCaughtBall()!=null&&p.getCaughtBall().getName()!=null&&ball.equals(p.getCaughtBall().getName().toString());
    }
    public static boolean sameOwned(Object a,Object b){
        return a instanceof Snapshot first&&b instanceof Snapshot second&&first.same(second);
    }
    /** Public reflection entrypoint for the existing dependency-light observer. Only
     * actual currently online native objects from the pinned ordinary cache work. */
    public static Optional<Snapshot> inspectOwned(Object manager,Object player,Object originalCallback,
            UUID account,UUID specimen,String species){
        return inspect(manager,player,originalCallback,account,specimen,species,false);
    }
    /** Package-only read of the exact just-captured flagged original. Ordinary
     * public inspection still rejects Uncatchable. Provides no mutation or
     * entitlement and requires an exact callback object rather than UUID alone. */
    static Optional<Snapshot> inspectFlaggedCapture(PokemonStoreManager manager,class_3222 actor,Pokemon original,
            UUID account,UUID specimen,String species){
        return original==null?Optional.empty():inspect(manager,actor,original,account,specimen,species,true);
    }
    private static Optional<Snapshot> inspect(Object manager,Object player,Object originalCallback,
            UUID account,UUID specimen,String species,boolean flagged){
        if(!(manager instanceof PokemonStoreManager nativeManager)||!(player instanceof class_3222 a)
            ||a.getClass()!=class_3222.class||!id(account)||!id(specimen)||account.equals(specimen)
            ||species==null||!species.matches("cobblemon:[a-z][a-z0-9_]{0,63}")
            ||originalCallback!=null&&originalCallback.getClass()!=Pokemon.class)return Optional.empty();
        try{
            if(nativeManager!=Cobblemon.INSTANCE.getStorage()||!secureNativePlayer(a,account))return Optional.empty();
            var world=a.method_37908();var server=world.method_8503();
            if(!server.method_18854()||!server.method_3828()||server.method_3724()
                ||server.method_3760().method_14602(account)!=a)return Optional.empty();
            int tick=server.method_3780();
            Pokemon callback=(Pokemon)originalCallback;
            var first=cached(nativeManager,account);
            if(first==null)return Optional.empty();
            var member=sample(first,account,specimen,species,callback,flagged);
            var second=cached(nativeManager,account);
            if(member==null||!first.same(second)||!member.same(sample(second,account,specimen,species,callback,flagged))
                ||!second.same(cached(nativeManager,account))||server.method_3780()!=tick||a.method_37908()!=world
                ||server.method_3760().method_14602(account)!=a||nativeManager!=Cobblemon.INSTANCE.getStorage()||!secureNativePlayer(a,account))return Optional.empty();
            return Optional.of(new Snapshot(first,member));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return Optional.empty();}
    }
}
