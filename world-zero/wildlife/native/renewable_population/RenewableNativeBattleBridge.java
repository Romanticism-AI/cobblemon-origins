package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.BattleEndedEvent;
import com.cobblemon.mod.common.api.events.battles.BattleStartedEvent;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleTypes;
import com.cobblemon.mod.common.battles.actor.PlayerBattleActor;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.*;
import java.util.function.Consumer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Explicit native receipt producer for independent renewable generations.
 * No JOIN auto-arm, no spawn, capture, arbitrary callback, reward or ledger writer.
 * All native objects stay on server thread; only immutable opaque tokens leave it.
 */
public final class RenewableNativeBattleBridge implements AutoCloseable {
    private static final IdentityHashMap<MinecraftServer,RenewableNativeBattleBridge> ACTIVE=new IdentityHashMap<>();
    private enum Hooks{NEW,INSTALLED,POISONED}private static Hooks hooks=Hooks.NEW;
    private static final String JAR_SHA="77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
    public record Scope(UUID deployment,UUID world,String archive,String policy){
        boolean exact(){return real(deployment)&&real(world)&&!deployment.equals(world)&&RenewableCohort.ARCHIVE.equals(archive)&&RenewableCohort.POLICY.equals(policy);}
        Map<String,Object> fields(){return Map.of("deployment",RenewableBattleReceiptSeal.hex(deployment),"world",RenewableBattleReceiptSeal.hex(world),"archive",archive,"policy",policy);}
    }
    /** Actual current independently admitted renewable B and first native actor reservation.
     * Caller cannot select arbitrary slot metadata; matching exact cohort source is required. */
    public record Seat(Scope scope,String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,
            String issuedRealm,int issuedLevel,Object independentOptIn,Pokemon exactOriginal,class_7822 exactSession){
        boolean same(Seat x){return x!=null&&scope.equals(x.scope)&&slot.equals(x.slot)&&generation==x.generation&&entity.equals(x.entity)
            &&pokemon.equals(x.pokemon)&&actor.equals(x.actor)&&session.equals(x.session)&&issuedRealm.equals(x.issuedRealm)
            &&issuedLevel==x.issuedLevel&&independentOptIn==x.independentOptIn&&exactOriginal==x.exactOriginal&&exactSession==x.exactSession;}
    }
    public interface Host {
        /** Independent exact renewable namespace and no mounted historical/pilot alias authority. */
        default Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
        /** Must read already durable B, exact actor/session first-engagement reservation and source geometry. */
        default Seat currentReservation(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,PokemonBattle nativeBattle,long savedTick){return null;}
        /** Independently verify actual durable accepted battle receipt in renewable ledger, not simply a seen token. */
        default boolean durableAcceptedBattle(MinecraftServer s,class_3218 w,Started exact,long savedTick){return false;}
        /** Must hand opaque immutable evidence to dedicated proof worker in saved tick order; no native mutation. */
        default void observedStart(Started exact){}
        default void observedTerminal(Terminal exact){}
        default void observedSurvived(Survived exact){}
    }
    private record NativeRoster(PlayerBattleActor player,PokemonBattleActor wild,BattlePokemon wildMember,Pokemon original, class_3222 actor,PokemonEntity entity){}
    public static final class Started {
        private final Seat seat;private final RenewableCohort.Slot slot;private final UUID battleId;private final long tick;
        private byte[] sealed;
        private Started(Seat seat,RenewableCohort.Slot slot,UUID battleId,long tick){this.seat=seat;this.slot=slot;this.battleId=battleId;this.tick=tick;}
        public UUID battle(){return battleId;}
        public String slot(){return seat.slot();}
        public long generation(){return seat.generation();}
        public long tick(){return tick;}
        Map<String,Object> scopeFields(){return seat.scope().fields();}
        Map<String,Object> fields(){return nativeFields(seat,slot,battleId,tick,false);}
        public Map<String,Object> receiptFields(){return fields();}
        public Map<String,Object> receiptScope(){return scopeFields();}
        synchronized byte[] remember(byte[] v){if(sealed==null)sealed=v.clone();else if(!MessageDigest.isEqual(sealed,v))throw new IllegalStateException("native start key/bytes changed");return sealed.clone();}
    }
    public static final class Terminal {
        private final Started start;private final long tick;
        private byte[] sealed;
        private Terminal(Started start,long tick){this.start=start;this.tick=tick;}
        public UUID battle(){return start.battle();}
        public long generation(){return start.generation();}
        public long tick(){return tick;}
        Map<String,Object> scopeFields(){return start.scopeFields();}
        Map<String,Object> fields(){return nativeFields(start.seat,start.slot,start.battleId,tick,true);}
        public Map<String,Object> receiptFields(){return fields();}
        public Map<String,Object> receiptScope(){return scopeFields();}
        synchronized byte[] remember(byte[] v){if(sealed==null)sealed=v.clone();else if(!MessageDigest.isEqual(sealed,v))throw new IllegalStateException("native terminal key/bytes changed");return sealed.clone();}
    }
    public static final class Survived {
        private final Started start;private final long endTick,tick;private final String reason;
        private byte[] sealed;
        private Survived(Started start,long endTick,long tick,String reason){this.start=start;this.endTick=endTick;this.tick=tick;this.reason=reason;}
        public long tick(){return tick;}
        public long endTick(){return endTick;}
        public UUID battle(){return start.battle();}
        Map<String,Object> scopeFields(){return start.scopeFields();}
        Map<String,Object> fields(){
            var f=new HashMap<>(nativeFields(start.seat,start.slot,start.battleId,tick,false));f.put("event_tick",endTick);f.put("reason",reason);return Map.copyOf(f);
        }
        public Map<String,Object> receiptFields(){return fields();}
        public Map<String,Object> receiptScope(){return scopeFields();}
        synchronized byte[] remember(byte[] v){if(sealed==null)sealed=v.clone();else if(!MessageDigest.isEqual(sealed,v))throw new IllegalStateException("native survival key/bytes changed");return sealed.clone();}
    }
    private record PendingSurvival(Live live,long endTick,String reason){}
    private record PendingTerminal(Live live,Terminal exact){}
    private record Live(Started token,NativeRoster original,PokemonBattle battle,class_3244 handler,class_2535 transport){}
    private static Map<String,Object> nativeFields(Seat s,RenewableCohort.Slot slot,UUID battle,long tick,boolean terminal){
        Map<String,Object> m=new HashMap<>();
        m.put("slot",s.slot());m.put("generation",s.generation());m.put("entity",RenewableBattleReceiptSeal.hex(s.entity()));
        m.put("pokemon",RenewableBattleReceiptSeal.hex(s.pokemon()));m.put("now",tick);
        m.put("family",slot.family());m.put("species",slot.species());m.put("realm",slot.realm());m.put("level",slot.level());m.put("region",slot.region());m.put("witness",slot.witness());
        m.put("actor",RenewableBattleReceiptSeal.hex(s.actor()));m.put("session",RenewableBattleReceiptSeal.hex(s.session()));
        m.put("battle",RenewableBattleReceiptSeal.hex(battle));m.put("event_tick",tick);
        if(terminal)m.put("reason","NATIVE_PVW_DEFEAT");
        return Map.copyOf(m);
    }

    private final MinecraftServer server;private final class_3218 world;private final Host host;private final Scope scope;private final Field transportField;
    private final NativeBattleEndIngress terminalIngress=new NativeBattleEndIngress(PokemonBattle.class,ObservableSubscription.class,SimpleObservable.class);
    private final IdentityHashMap<PokemonBattle,Live> live=new IdentityHashMap<>();
    private final IdentityHashMap<PokemonBattle,PendingSurvival> survivors=new IdentityHashMap<>();
    private final IdentityHashMap<PokemonBattle,PendingTerminal> terminals=new IdentityHashMap<>();
    private ObservableSubscription<BattleStartedEvent.Post> starts;
    private ObservableSubscription<BattleEndedEvent> ends;
    private boolean closed,reading;
    private RenewableNativeBattleBridge(MinecraftServer server,class_3218 world,Host host,Scope scope,Field field){
        this.server=server;this.world=world;this.host=host;this.scope=scope;transportField=field;
    }
    public static synchronized RenewableNativeBattleBridge openPrivate(boolean requested,MinecraftServer s,class_3218 w,Host host)throws Exception{
        if(!requested||s==null||w==null||host==null||!runtime(s,w)||!versions()||ACTIVE.containsKey(s)||hooks==Hooks.POISONED)throw new IllegalStateException("private reviewed native renewable bridge required");
        var scope=host.independentlyReviewedScope(s,w);
        if(scope==null||!scope.exact()||!scope.equals(host.independentlyReviewedScope(s,w)))throw new IllegalStateException("exact independent renewable namespace required");
        var src=Path.of(CobblemonEvents.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
        if(!Files.isRegularFile(src))throw new IllegalStateException("released native Cobblemon jar required");
        var digest=MessageDigest.getInstance("SHA-256");
        try(var in=Files.newInputStream(src)){byte[] buf=new byte[65536];for(int n;(n=in.read(buf))!=-1;)digest.update(buf,0,n);}
        if(!JAR_SHA.equals(HexFormat.of().formatHex(digest.digest())))throw new IllegalStateException("wrong native Cobblemon pin");
        for(var cls:new Class<?>[]{BattleRegistry.class,PokemonBattle.class,BattleStartedEvent.Post.class,BattleEndedEvent.class,PlayerBattleActor.class,PokemonBattleActor.class,ObservableSubscription.class,SimpleObservable.class})
            if(!src.equals(Path.of(cls.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath()))throw new IllegalStateException("native provenance mismatch");
        var field=class_8609.class.getDeclaredField("field_45013");
        if(field.getType()!=class_2535.class||!field.trySetAccessible())throw new IllegalStateException("exact native transport unavailable");
        var x=new RenewableNativeBattleBridge(s,w,host,scope,field);
        x.starts=CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)x::started);
        try{x.ends=CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)x::terminal);}
        catch(RuntimeException|LinkageError denied){CobblemonEvents.BATTLE_STARTED_POST.unsubscribe(x.starts);throw denied;}
        // Teardown never claims a terminal or regenerates anything.
        try{
            if(hooks==Hooks.NEW){
                hooks=Hooks.POISONED;
                ServerLifecycleEvents.SERVER_STOPPING.register(actual->{var bridge=active(actual);if(bridge!=null&&actual.method_18854())bridge.close();});
                // Disconnect is not a surviving battle end. Keep opaque native start
                // until genuine terminal or absent registered object, never release here.
                ServerTickEvents.END_WORLD_TICK.register(actual->{var bridge=active(actual.method_8503());if(bridge!=null&&bridge.world==actual&&bridge.server.method_18854())bridge.observeSurvivors();});
                hooks=Hooks.INSTALLED;
            }
            ACTIVE.put(s,x);return x;
        }catch(RuntimeException|LinkageError denied){x.close();throw denied;}
    }
    private static synchronized RenewableNativeBattleBridge active(MinecraftServer s){return ACTIVE.get(s);}
    private static synchronized void forget(MinecraftServer s,RenewableNativeBattleBridge x){if(ACTIVE.get(s)==x)ACTIVE.remove(s);}
    @Override public void close(){
        if(!server.method_18854())throw new IllegalStateException("close on native server thread");
        if(closed)return;closed=true;forget(server,this);live.clear();survivors.clear();terminals.clear();
        if(starts!=null)CobblemonEvents.BATTLE_STARTED_POST.unsubscribe(starts);
        if(ends!=null)CobblemonEvents.BATTLE_ENDED.unsubscribe(ends);
    }
    private boolean liveScope(){return !closed&&active(server)==this&&runtime(server,world)&&scope.equals(host.independentlyReviewedScope(server,world));}
    private static boolean sameOriginal(NativeRoster a,NativeRoster b){
        return a!=null&&b!=null&&a.player()==b.player()&&a.wild()==b.wild()&&a.wildMember()==b.wildMember()
            &&a.original()==b.original()&&a.actor()==b.actor()&&a.entity()==b.entity();
    }
    private static NativeRoster roster(PokemonBattle battle){
        if(battle==null||battle.getClass()!=PokemonBattle.class||!real(battle.getBattleId())||!battle.isPvW()
            ||battle.getFormat()==null||battle.getFormat().getBattleType()!=BattleTypes.INSTANCE.getSINGLES()
            ||BattleRegistry.getBattle(battle.getBattleId())!=battle)return null;
        PlayerBattleActor player=null;PokemonBattleActor wild=null;
        for(var actor:battle.getActors()){
            if(actor!=null&&actor.getClass()==PlayerBattleActor.class&&player==null)player=(PlayerBattleActor)actor;
            else if(actor!=null&&actor.getClass()==PokemonBattleActor.class&&wild==null)wild=(PokemonBattleActor)actor;
            else return null;
        }
        if(player==null||wild==null||wild.getPokemonList().size()!=1||player.getPokemonList().isEmpty())return null;
        var member=wild.getPokemon();var actor=player.getEntity();var entity=wild.getEntity();
        if(actor==null||entity==null||member==null||wild.getPokemonList().getFirst()!=member||member.getActor()!=wild||!actor.method_5667().equals(player.getUuid()))return null;
        var original=member.getOriginalPokemon();
        if(original==null||member.getUuid()==null||!member.getUuid().equals(original.getUuid())||entity.getPokemon()!=original)return null;
        return new NativeRoster(player,wild,member,original,actor,entity);
    }
    private boolean nativeOriginal(NativeRoster r,RenewableCohort.Slot h){
        var p=r.original();var entity=r.entity();
        return entity.method_37908()==world&&!entity.isBattleClone()&&!p.isBattleClone()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.getStoreCoordinates()!=null&&p.getStoreCoordinates().get()==null
            &&p.getSpecies()!=null&&p.getSpecies().getResourceIdentifier()!=null&&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&p.getForm()==p.getSpecies().getStandardForm()&&h.species().equals(p.getSpecies().getResourceIdentifier().toString())&&p.getLevel()==h.level();
    }
    private boolean exactSeat(Seat seat,NativeRoster r,RenewableCohort.Slot h,class_3244 handler,class_2535 channel)throws ReflectiveOperationException{
        var actor=r.actor();
        return seat!=null&&scope.equals(seat.scope())&&h!=null&&seat.generation()>0&&seat.independentOptIn()!=null
            &&real(seat.entity())&&real(seat.pokemon())&&real(seat.actor())&&real(seat.session())
            &&seat.entity().equals(r.entity().method_5667())&&seat.pokemon().equals(r.original().getUuid())&&seat.exactOriginal()==r.original()
            &&seat.actor().equals(actor.method_5667())&&seat.exactSession()!=null&&seat.session().equals(seat.exactSession().comp_1085())
            &&h.realm().equals(seat.issuedRealm())&&seat.issuedLevel()>=h.level()&&seat.issuedLevel()<=10
            &&transportField.get(handler)==channel&&authenticated(server,world,actor,handler,channel,seat.exactSession())&&nativeOriginal(r,h);
    }
    private boolean free(Seat s){
        if(live.size()+survivors.size()+terminals.size()>=RenewableCohort.SLOTS.size())return false;
        var occupied=new ArrayList<Live>(live.values());for(var pending:survivors.values())occupied.add(pending.live());for(var pending:terminals.values())occupied.add(pending.live());
        for(var x:occupied){
            var t=x.token().seat;
            if(t.slot().equals(s.slot())||t.actor().equals(s.actor())||t.session().equals(s.session())||t.entity().equals(s.entity())
                ||t.entity().equals(s.pokemon())||t.pokemon().equals(s.entity())||t.pokemon().equals(s.pokemon()))return false;
        }
        return true;
    }
    private void started(BattleStartedEvent.Post event){
        if(closed||reading||!server.method_18854()||event==null||!RenewableBattleStartIngress.nativeStack())return;
        reading=true;
        try{
            if(!liveScope())return;
            var battle=event.getBattle();var r=roster(battle);if(r==null||battle.getEnded()||live.containsKey(battle)
                ||BattleRegistry.getBattleByParticipatingPlayer(r.actor())!=battle||!battle.getBattleId().equals(r.entity().getBattleId())
                ||!r.entity().method_5805()||r.entity().method_31481()||r.original().getCurrentHealth()<1)return;
            var lead=r.player().getPokemonList().getFirst().getOriginalPokemon();
            if(lead==null||lead.isBattleClone()||!r.actor().method_5667().equals(lead.getOwnerUUID())||PlayerExtensionsKt.party(r.actor()).get(lead.getUuid())!=lead)return;
            long tick=world.method_8510();if(tick<0)return;
            var seat=host.currentReservation(server,world,r.actor(),r.entity(),battle,tick);
            var h=seat==null?null:RenewableCohort.exact(seat.slot());if(seat==null||h==null||!free(seat))return;
            var handler=r.actor().field_13987;if(handler==null)return;
            var channel=(class_2535)transportField.get(handler);
            if(!exactSeat(seat,r,h,handler,channel)||!seat.same(host.currentReservation(server,world,r.actor(),r.entity(),battle,tick))
                ||!liveScope()||world.method_8510()!=tick||!sameOriginal(r,roster(battle))||!exactSeat(seat,r,h,handler,channel))return;
            var token=new Started(seat,h,battle.getBattleId(),tick);
            live.put(battle,new Live(token,r,battle,handler,channel));
            try{host.observedStart(token);}catch(RuntimeException|LinkageError unavailable){live.remove(battle);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){/* no callback evidence */}
        finally{reading=false;}
    }
    private void terminal(BattleEndedEvent event){
        if(closed||reading||!server.method_18854()||event==null||!terminalIngress.nativeStack())return;
        reading=true;
        try{
            var battle=event.getBattle();var x=live.remove(battle); // one terminal branch only, no retry or elapsed replacement
            if(x==null||x.battle()!=battle||!liveScope()||!event.isPvW()||event.getWasCapture()
                ||!NativeBattleEndIngress.exactResult(event.getResult(),battle.getEndResult())||!battle.getEnded())return;
            var r=roster(battle);if(!sameOriginal(x.original(),r)||r==null)return;
            String survivor=survivalKind(event.getWasVictory(),event.getWasForfeit(),event.getWasFled(),event.getWasStopped(),
                WildDropEndObserver.sameTerminalActors(battle.getWinners(),battle.getLosers(),r.wild(),r.player()),r.wildMember().getHealth()>0);
            if(survivor!=null){
                long seen=world.method_8510();
                if(seen>=x.token().tick()&&nativeOriginal(r,x.token().slot)
                    &&liveScope()&&world.method_8510()==seen&&sameOriginal(r,roster(battle)))
                    survivors.put(battle,new PendingSurvival(x,seen,survivor));
                return;
            }
            if(!event.getWasVictory()||event.getWasForfeit()||event.getWasFled()||event.getWasStopped()
                ||r.wildMember().getHealth()!=0||r.wildMember().getFaintedAt()==null
                ||!WildDropEndObserver.sameTerminalActors(battle.getWinners(),battle.getLosers(),r.player(),r.wild()))return;
            boolean faced=r.player().getPokemonList().stream().anyMatch(mon->mon.getFacedOpponents().stream().anyMatch(opponent->opponent==r.wildMember()));
            var token=x.token();long tick=world.method_8510();
            if(!faced||tick<token.tick()||!exactSeat(token.seat,r,token.slot,x.handler(),x.transport())
                ||!liveScope()||world.method_8510()!=tick
                ||!sameOriginal(r,roster(battle))||!exactSeat(token.seat,r,token.slot,x.handler(),x.transport())
                ||!NativeBattleEndIngress.exactResult(event.getResult(),battle.getEndResult())||!battle.getEnded()
                ||r.wildMember().getHealth()!=0||r.wildMember().getFaintedAt()==null
                ||!WildDropEndObserver.sameTerminalActors(battle.getWinners(),battle.getLosers(),r.player(),r.wild()))return;
            // Keep the only genuine typed native terminal observation even if
            // the worker has not yet durably accepted its matching start.
            // Later ack may unlock publication, never fabricate an event.
            var pending=new PendingTerminal(x,new Terminal(token,tick));
            terminals.put(battle,pending);
            publishTerminal(battle,pending,tick);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){/* no receipt, never respawn */}
        finally{reading=false;}
    }
    static String survivalKind(boolean victory,boolean forfeit,boolean fled,boolean stopped,boolean wildWins,boolean healthy){
        if(!healthy)return null;
        int kinds=(victory?1:0)+(forfeit?1:0)+(fled?1:0)+(stopped?1:0);
        if(kinds!=1)return null;
        if(victory)return wildWins?"NATIVE_BATTLE_ENDED_SURVIVED":null;
        return "NATIVE_BATTLE_ABORT_SURVIVED";
    }
    static boolean timelySurvival(long end,long now){return end>=0&&now>end&&now-end<=40;}
    private boolean survivedNative(Live x){
        var r=x.original();var e=r.entity();var p=r.original();
        return nativeOriginal(r,x.token().slot)&&world.method_14190(e.method_5667())==e&&!e.method_31481()&&e.method_5805()
            &&p.getCurrentHealth()>0&&!e.isBattling()&&e.getBattleId()==null&&BattleRegistry.getBattle(x.token().battle())==null;
    }
    static boolean timelyTerminal(long end,long now){return end>=0&&now>=end&&now-end<=1200;}
    private void publishTerminal(PokemonBattle battle,PendingTerminal pending,long now){
        if(!timelyTerminal(pending.exact().tick(),now)){terminals.remove(battle);return;}
        if(!host.durableAcceptedBattle(server,world,pending.live().token(),now)||!liveScope()||world.method_8510()!=now)return;
        // The original immutable event has exact native identity. Never ask
        // current registry/player state to reconstruct a vanished terminal.
        // If the transport fails after writing, an exact same-token repeat is
        // safe only in its independently reviewed immutable receipt spool.
        host.observedTerminal(pending.exact());
        terminals.remove(battle);
    }
    private void observeSurvivors(){
        if(closed||reading||!server.method_18854())return;
        reading=true;
        try{
            if(!liveScope())return;
            long now=world.method_8510();
            // A missing registry object without genuine terminal event never grants release.
            live.entrySet().removeIf(e->BattleRegistry.getBattle(e.getKey().getBattleId())!=e.getKey());
            for(var entry:new ArrayList<>(terminals.entrySet())){
                try{publishTerminal(entry.getKey(),entry.getValue(),now);}
                catch(RuntimeException|LinkageError unavailable){/* retry only the same actual observation, bounded */}
            }
            var entries=new ArrayList<>(survivors.entrySet());
            for(var e:entries){
                var pending=e.getValue();
                if(now<=pending.endTick())continue;
                if(!timelySurvival(pending.endTick(),now)){survivors.remove(e.getKey());continue;}
                var x=pending.live();
                if(!survivedNative(x))continue; // may still settle naturally; never teleport
                if(!host.durableAcceptedBattle(server,world,x.token(),now)||!liveScope()||world.method_8510()!=now||!survivedNative(x))continue;
                survivors.remove(e.getKey());host.observedSurvived(new Survived(x.token(),pending.endTick(),now,pending.reason()));
            }
        }catch(RuntimeException|LinkageError unavailable){/* no receipt; native encounter remains held */}
        finally{reading=false;}
    }
    private static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static boolean runtime(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var p=d.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819&&!p.field_16806
            &&!p.field_44985&&"127.0.0.1".equals(p.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(p.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean authenticated(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,class_7822 signed){
        if(h==null||c==null||signed==null||signed.method_51466()||!real(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=w||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||!c.method_10758()||!c.method_10771()||c.method_10756())return false;
        var profile=a.method_7334();var mgr=s.method_3760();var peer=c.method_10755();
        return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a
            &&mgr.method_14587(profile)&&!mgr.method_14569(profile)&&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    private static boolean versions(){return release("minecraft","1.21.1")&&release("fabricloader","0.20.1")&&release("fabric-api","0.116.19+1.21.1")&&release("cobblemon","1.8.4+1.21.1");}
    private static boolean release(String id,String v){return FabricLoader.getInstance().getModContainer(id).map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);}
}
