package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.model.actor.BattleActor;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.interpreter.instructions.*;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import java.time.Instant;
import java.util.*;

/** Closed separate 2+2 PvW proposals for eight canonical pair sites. No registry writes, callback installation,
 * battle creation or conversion into a single-opponent proof. */
final class GuardianMultiEvidence {
    static String supportProfile(String site) {
        if(site==null)return null;
        return switch(site){case "whiteout" -> "iceglass";case "thunderhead" -> "fulgar";
            case "ashencrown","blackglass","cinderline" -> "cinderline";
            case "moraine","iceglass" -> "moraine";
            case "fulgar" -> "reedglass";default -> null;};
    }
    record Seat(class_3222 player, Object session) {}
    record Specimen(PokemonEntity entity,Pokemon pokemon) {}
    record Reservation(String site,String run,Instant expires,class_3218 world,
                       Seat first,Seat second,Specimen guardian,Specimen support) {}
    interface Authority {
        /** Independently checks original ordered seats, channels, world and reservation;
         * no authority is supplied by this class. */
        boolean current(Reservation r);
    }
    record Review(String site,String run,UUID battle,UUID first,UUID second,UUID guardian,
                  UUID support,int guardianFaint,int supportFaint) {}
    static boolean exactMembers(List<?> actual,Object first,Object second) {
        return first!=null&&second!=null&&first!=second&&actual!=null&&actual.size()==2
            &&((actual.get(0)==first&&actual.get(1)==second)||(actual.get(0)==second&&actual.get(1)==first));
    }
    static final class Contributions {
        private final Object first,second,guardian,support;
        private final Set<Object> seen=Collections.newSetFromMap(new IdentityHashMap<>());
        private boolean a,b;
        Contributions(Object first,Object second,Object guardian,Object support){
            this.first=first;this.second=second;this.guardian=guardian;this.support=support;
        }
        boolean hit(Object action,Object attacker,Object target,int before,int after){
            if(action==null||first==second||guardian==support||after<0||before<=after
                ||(target!=guardian&&target!=support)||(attacker!=first&&attacker!=second)
                ||seen.size()>=2048||!seen.add(action))return false;
            if(attacker==first)a=true;else b=true;return true;
        }
        boolean complete(){return a&&b;}
    }
    private final Authority host;
    private Reservation reserve;
    private PokemonBattle battle;
    private PlayerBattleActor first,second;
    private PokemonBattleActor guardian,support;
    private BattlePokemon guardianMon,supportMon;
    private Contributions contributions;
    private DamageInstruction pending;
    private BattlePokemon target;
    private BattleActor attacker;
    private int before,turn;
    private Integer guardianFaint,supportFaint;
    private boolean retired;
    GuardianMultiEvidence(Authority host){this.host=Objects.requireNonNull(host);}
    private boolean current(){
        return reserve!=null&&reserve.expires().isAfter(Instant.now())&&reserve.world().method_8503().method_18854()
            &&reserve.world().method_8503().method_3860()&&reserve.world().method_8503().method_3828()
            &&reserve.world().method_8503().method_30002()==reserve.world()
            &&class_1937.field_25179.equals(reserve.world().method_27983())
            &&host.current(reserve)&&reserve.first().player().method_37908()==reserve.world()
            &&reserve.second().player().method_37908()==reserve.world()
            &&reserve.world().method_8503().method_3760().method_14602(reserve.first().player().method_5667())==reserve.first().player()
            &&reserve.world().method_8503().method_3760().method_14602(reserve.second().player().method_5667())==reserve.second().player();
    }
    private static boolean wild(Specimen s,class_3218 world,String profile) {
        var e=s.entity();var p=s.pokemon();
        return e!=null&&p!=null&&e.method_37908()==world&&world.method_14190(e.method_5667())==e
            &&e.method_5805()&&e.getPokemon()==p&&e.isUncatchable()&&!e.isBattleClone()
            &&p.getOwnerUUID()==null&&!p.isBattleClone()&&p.getOriginalTrainer()==null
            &&p.getStoreCoordinates().get()==null&&"NONE".equals(p.getOriginalTrainerType().name())
            &&GuardianLoadoutObservation.inspect(profile,p)==GuardianLoadoutObservation.Result.MATCH;
    }
    private static boolean exactFormat(PokemonBattle b){
        var f=b.getFormat();var type=f.getBattleType();
        return f.equals(BattleFormat.Companion.getGEN_9_MULTI())&&type.getActorsPerSide()==2
            &&type.getSlotsPerActor()==1&&b.isPvW();
    }
    private static boolean unowned(Pokemon p){
        return p.getOwnerUUID()==null&&!p.isBattleClone()&&p.getOriginalTrainer()==null
            &&p.getStoreCoordinates().get()==null&&"NONE".equals(p.getOriginalTrainerType().name());
    }
    private boolean sides(){
        return exactMembers(Arrays.asList(battle.getSide1().getActors()),first,second)
            &&exactMembers(Arrays.asList(battle.getSide2().getActors()),guardian,support)
            &&first.getEntity()==reserve.first().player()&&second.getEntity()==reserve.second().player()
            &&guardian.getPokemon()==guardianMon&&support.getPokemon()==supportMon
            &&guardianMon.getOriginalPokemon()==reserve.guardian().pokemon()
            &&supportMon.getOriginalPokemon()==reserve.support().pokemon()
            &&unowned(guardianMon.getOriginalPokemon())&&unowned(supportMon.getOriginalPokemon());
    }
    boolean bind(BattleStartedEvent.Post event,Reservation r){
        if(retired||reserve!=null||event==null||r==null)return false;
        try{
            String profile=supportProfile(r.site());
            if(profile==null||r.run()==null||!r.run().matches("[a-f0-9]{32}")||r.expires()==null
                ||r.world()==null||r.first()==null||r.second()==null||r.first().session()==null||r.second().session()==null
                ||r.first().session()==r.second().session()||r.first().player()==r.second().player()
                ||r.first().player().method_5667().equals(r.second().player().method_5667())
                ||r.guardian()==null||r.support()==null||r.guardian().entity()==r.support().entity()
                ||r.guardian().pokemon()==r.support().pokemon()
                ||r.guardian().entity().method_5667().equals(r.support().entity().method_5667())
                ||r.guardian().pokemon().getUuid().equals(r.support().pokemon().getUuid()))return false;
            var b=event.getBattle();
            if(b==null||b.getEnded()||BattleRegistry.getBattle(b.getBattleId())!=b||!exactFormat(b)
                ||!wild(r.guardian(),r.world(),r.site())||!wild(r.support(),r.world(),profile))return false;
            var p=b.getSide1().getActors();var w=b.getSide2().getActors();
            if(p.length!=2||w.length!=2||p[0].getClass()!=PlayerBattleActor.class||p[1].getClass()!=PlayerBattleActor.class
                ||w[0].getClass()!=PokemonBattleActor.class||w[1].getClass()!=PokemonBattleActor.class)return false;
            var p0=(PlayerBattleActor)p[0]; var p1=(PlayerBattleActor)p[1];
            var w0=(PokemonBattleActor)w[0];var w1=(PokemonBattleActor)w[1];
            first=p0.getEntity()==r.first().player()?p0:p1;second=first==p0?p1:p0;
            guardian=w0.getEntity()==r.guardian().entity()?w0:w1;support=guardian==w0?w1:w0;
            if(guardian.getEntity()!=r.guardian().entity()||support.getEntity()!=r.support().entity())return false;
            reserve=r;battle=b;guardianMon=guardian.getPokemon();supportMon=support.getPokemon();
            if(!current()||!sides()){retired=true;return false;}
            contributions=new Contributions(first,second,guardianMon,supportMon);return true;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    private boolean active(){return !retired&&battle!=null&&guardianFaint==null&&current()&&sides()
        &&BattleRegistry.getBattle(battle.getBattleId())==battle&&!battle.getEnded();}
    /** Future native host must pair the exact scheduled HP-write closure to this
     * exact instruction; no generic event subscription/host is installed here. */
    boolean beforeHpWrite(DamageInstruction damage){
        if(pending!=null){retired=true;return false;}
        try{
            if(!active()||damage==null||damage.getActor().getBattle()!=battle
                ||damage.getPrivateMessage().hasOptionalArgument("from")
                ||damage.getPublicMessage().hasOptionalArgument("from"))return false;
            var set=damage.getInstructionSet();var cause=set.getMostRecentCauser(damage);
            if(!(cause instanceof MoveInstruction move)||move.getInstructionSet()!=set
                ||move.getMove()==null||move.getUserPokemon()==null||move.getTargetPokemon()==null
                ||!set.getInstructions().contains(damage)||!set.getInstructions().contains(move))return false;
            var source=move.getUserPokemon();var victim=damage.getExpectedTarget();var actor=source.getActor();
            if((actor!=first&&actor!=second)||actor.getPokemonList().stream().noneMatch(mon->mon==source)
                ||victim!=move.getTargetPokemon()||(victim!=guardianMon&&victim!=supportMon)
                ||damage.getPublicMessage().battlePokemon(0,battle)!=victim
                ||victim.getHealth()<=0)return false;
            pending=damage;target=victim;attacker=actor;before=victim.getHealth();turn=battle.getTurn();return true;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    boolean afterHpWrite(DamageInstruction damage){
        if(pending==null)return false;
        try{
            if(!active()||pending!=damage||battle.getTurn()!=turn){retired=true;return false;}
            return contributions.hit(damage,attacker,target,before,target.getHealth());
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
        finally{pending=null;target=null;attacker=null;}
    }
    private boolean exactOutcome(List<?> winners,List<?> losers){
        return exactMembers(winners,first,second)&&exactMembers(losers,guardian,support);
    }
    private static Integer faint(BattlePokemon mon){return mon.getHealth()==0&&mon.getFaintedAt()!=null
        &&mon.getFaintedAt()>=0?mon.getFaintedAt():null;}
    boolean ended(BattleEndedEvent event){
        if(retired||battle==null||guardianFaint!=null||event==null||event.getBattle()!=battle)return false;
        try{
            if(BattleRegistry.getBattle(battle.getBattleId())!=battle)return false;
            if(pending!=null||!current()||!sides()||!battle.getEnded()||!event.isPvW()
                ||!event.getWasVictory()||event.getWasCapture()||event.getWasForfeit()||event.getWasFled()
                ||event.getWasStopped()||event.getForfeitedBy()!=null||!contributions.complete()
                ||!exactOutcome(battle.getWinners(),battle.getLosers())){retired=true;return false;}
            guardianFaint=faint(guardianMon);supportFaint=faint(supportMon);
            if(guardianFaint==null||supportFaint==null){retired=true;return false;}return true;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    Optional<Review> victory(BattleVictoryEvent event){
        if(retired||guardianFaint==null||event==null||event.getBattle()!=battle)return Optional.empty();
        try{
            if(BattleRegistry.getBattle(battle.getBattleId())!=null)return Optional.empty();
            retired=true;
            if(!current()||!sides()||!battle.getEnded()||event.getWasWildCapture()
                ||!exactOutcome(event.getWinners(),event.getLosers())||!exactOutcome(battle.getWinners(),battle.getLosers())
                ||!guardianFaint.equals(faint(guardianMon))||!supportFaint.equals(faint(supportMon)))return Optional.empty();
            return Optional.of(new Review(reserve.site(),reserve.run(),battle.getBattleId(),first.getUuid(),second.getUuid(),
                reserve.guardian().pokemon().getUuid(),reserve.support().pokemon().getUuid(),guardianFaint,supportFaint));
        }catch(RuntimeException|LinkageError denied){retired=true;return Optional.empty();}
    }
}
