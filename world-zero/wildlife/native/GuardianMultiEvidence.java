package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.model.actor.BattleActor;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.interpreter.instructions.*;
import com.cobblemon.mod.common.battles.dispatch.InstructionSet;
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
    static String supportProfile(String site,GuardianMultiArena.Scope scope){
        if(GuardianMultiArena.STAGE33_REEDGLASS_PAIR.equals(scope))return "reedglass".equals(site)?"reedglass":null;
        return supportProfile(site);
    }
    static boolean reedglassPair(GuardianMultiArena.Scope scope){return GuardianMultiArena.STAGE33_REEDGLASS_PAIR.equals(scope);}
    record Seat(class_3222 player, Object session) {}
    record Specimen(PokemonEntity entity,Pokemon pokemon) {}
    record Reservation(String site,String run,Instant expires,class_3218 world,
                       Seat first,Seat second,Specimen guardian,Specimen support) {}
    interface Authority {
        /** Independently checks original ordered seats, channels, world and reservation;
         * no authority is supplied by this class. */
        boolean current(Reservation r);
    }
    interface SelectedProfile {
        boolean exactOriginal(Reservation reservation,GuardianMultiRoster.Prepared roster);
        boolean matches(Specimen specimen,boolean support);
    }
    record Review(String site,String run,UUID battle,UUID first,UUID second,UUID guardianEntity,UUID guardian,
                  UUID supportEntity,UUID support,int guardianFaint,int supportFaint,Instant observed,
                  String firstMode,String secondMode,GuardianMultiArena.Scope scope) {}
    static boolean exactMembers(List<?> actual,Object first,Object second) {
        return first!=null&&second!=null&&first!=second&&actual!=null&&actual.size()==2
            &&((actual.get(0)==first&&actual.get(1)==second)||(actual.get(0)==second&&actual.get(1)==first));
    }
    record DirectChange(String kind,String actor,String target,String move,int turn,int before,int after) {}
    static final class Contributions {
        private final Object first,second,guardian,support;
        private final Set<Object> seen=Collections.newSetFromMap(new IdentityHashMap<>());
        private boolean a,b,attack,aDamage,bDamage,aHeal,bHeal;
        private final Map<Object,Wound> wounds=new IdentityHashMap<>();
        private final List<DirectChange> changes=new ArrayList<>();
        record Wound(Object owner,Object set,int hp,int wounded,int turn) {}
        Contributions(Object first,Object second,Object guardian,Object support){
            this.first=first;this.second=second;this.guardian=guardian;this.support=support;
        }
        boolean hit(Object action,Object attacker,Object target,int before,int after){return hit(action,attacker,target,before,after,0,"fixture");}
        boolean hit(Object action,Object attacker,Object target,int before,int after,int turn,String move){
            if(action==null||first==second||guardian==support||after<0||before<=after
                ||(target!=guardian&&target!=support)||(attacker!=first&&attacker!=second)
                ||seen.size()>=2048||!seen.add(action))return false;
            if(attacker==first){a=true;aDamage=true;}else{b=true;bDamage=true;}attack=true;
            changes.add(new DirectChange("attack",attacker==first?"first":"second",target==guardian?"guardian":"support",move,turn,before,after));return true;
        }
        boolean complete(){return a&&b&&attack;}
        String firstMode(){return mode(aDamage,aHeal);}
        String secondMode(){return mode(bDamage,bHeal);}
        private static String mode(boolean damage,boolean heal){return damage?(heal?"both":"attack"):(heal?"heal":"none");}
        void invalidate(Object target){wounds.remove(target);}
        boolean wound(Object target,Object owner,Object set,int before,int after,int turn){
            invalidate(target);
            if(target==null||set==null||(owner!=first&&owner!=second)||after<=0||before<=after
                ||wounds.size()>=12)return false;
            wounds.put(target,new Wound(owner,set,after,before-after,turn));return true;
        }
        boolean heal(Object action,Object healer,Object target,Object set,int before,int after,int turn,int maximum){return heal(action,healer,target,set,before,after,turn,maximum,"fixture");}
        boolean heal(Object action,Object healer,Object target,Object set,int before,int after,int turn,int maximum,String move){
            var wound=wounds.remove(target);
            if(action==null||wound==null||wound.owner()==healer||(healer!=first&&healer!=second)
                ||wound.set()!=set||wound.turn()!=turn||wound.hp()!=before||before<=0||after<=before||after>maximum
                ||seen.size()>=2048||!seen.add(action))return false;
            if(healer==first){a=true;aHeal=true;}else{b=true;bHeal=true;}
            changes.add(new DirectChange("heal",healer==first?"first":"second",wound.owner()==first?"first":"second",move,turn,before,after));return true;
        }
    }
    private final Authority host;
    private final GuardianMultiArena.Scope scope;
    private Reservation reserve;
    private GuardianMultiRoster.Prepared prepared;
    private PokemonBattle battle;
    private PlayerBattleActor first,second;
    private PokemonBattleActor guardian,support;
    private BattlePokemon guardianMon,supportMon;
    private Contributions contributions;
    private DamageInstruction pending;
    private HealInstruction pendingHeal;
    private InstructionSet pendingHealSet;
    private BattlePokemon target;
    private BattleActor attacker;
    private int before,turn;
    private boolean incoming;
    private Integer guardianFaint,supportFaint;
    private Instant endedAt;
    private boolean retired;
    private final SelectedProfile selectedProfile;
    GuardianMultiEvidence(Authority host,GuardianMultiArena.Scope scope){this(host,scope,null);}
    GuardianMultiEvidence(Authority host,GuardianMultiArena.Scope scope,SelectedProfile selected){this.host=Objects.requireNonNull(host);this.scope=Objects.requireNonNull(scope);selectedProfile=selected;}
    private boolean current(){
        if(!(host instanceof GuardianMultiRoster.Authority authority)||prepared==null||
            !currentLead(prepared.first(),reserve==null?null:reserve.first())||!currentLead(prepared.second(),reserve==null?null:reserve.second()))return false;
        return reserve!=null&&reserve.expires().isAfter(Instant.now())&&reserve.world().method_8503().method_18854()
            &&reserve.world().method_8503().method_3860()&&reserve.world().method_8503().method_3828()
            &&reserve.world().method_8503().method_30002()==reserve.world()
            &&class_1937.field_25179.equals(reserve.world().method_27983())
            &&(selectedProfile==null||selectedProfile.exactOriginal(reserve,prepared))&&host.current(reserve)&&authority.approvedLeadWithinCurrent(reserve,prepared.first())&&authority.approvedLeadWithinCurrent(reserve,prepared.second())
            &&reserve.first().player().method_37908()==reserve.world()
            &&reserve.second().player().method_37908()==reserve.world()
            &&reserve.world().method_8503().method_3760().method_14602(reserve.first().player().method_5667())==reserve.first().player()
            &&reserve.world().method_8503().method_3760().method_14602(reserve.second().player().method_5667())==reserve.second().player();
    }
    private static boolean currentLead(GuardianMultiRoster.Lead lead,Seat seat){
        if(lead==null||seat==null||lead.seat()!=seat||lead.mon()==null||lead.store()==null||seat.player()==null)return false;
        var mon=lead.mon();var p=seat.player();
        if(!GuardianMultiRoster.alphaLeadLevel(mon.getLevel())||mon.isBattleClone()||mon.getSpecies()==null||
            mon.getForm()!=mon.getSpecies().getStandardForm()||!p.method_5667().equals(mon.getOwnerUUID())||
            !lead.store().getPlayerUUID().equals(p.method_5667())||com.cobblemon.mod.common.Cobblemon.INSTANCE.getStorage().getParty(p)!=lead.store())return false;
        int count=0;
        for(var owned:lead.store())if(owned!=null&&owned.getUuid().equals(mon.getUuid())){if(owned!=mon)return false;count++;}
        return count==1;
    }
    static boolean wild(Specimen s,class_3218 world,String profile) {return wild(s,world,profile,GuardianMultiArena.ROOM_ONLY);}
    static boolean wild(Specimen s,class_3218 world,String profile,GuardianMultiArena.Scope scope) {
        var e=s.entity();var p=s.pokemon();
        return e!=null&&p!=null&&e.method_37908()==world&&world.method_14190(e.method_5667())==e
            &&e.method_5805()&&e.getPokemon()==p&&e.isUncatchable()&&!e.isBattleClone()
            &&p.getOwnerUUID()==null&&!p.isBattleClone()&&p.getOriginalTrainer()==null
            &&p.getStoreCoordinates().get()==null&&"NONE".equals(p.getOriginalTrainerType().name())
            &&GuardianLoadoutObservation.inspect(profile,p)==GuardianLoadoutObservation.Result.MATCH
            &&(!reedglassPair(scope)||("reedglass".equals(profile)&&"waterabsorb".equals(p.getAbility().getName())));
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
            &&battle.getSide1()==prepared.humans()&&battle.getSide2()==prepared.wilds()
            &&battle.getFormat()==prepared.format()
            &&first.getEntity()==reserve.first().player()&&second.getEntity()==reserve.second().player()
            &&first.getPokemonList().size()==1&&second.getPokemonList().size()==1
            &&first.getPokemonList().getFirst().getOriginalPokemon()==prepared.first().mon()
            &&second.getPokemonList().getFirst().getOriginalPokemon()==prepared.second().mon()
            &&guardian.getPokemon()==guardianMon&&support.getPokemon()==supportMon
            &&guardianMon.getOriginalPokemon()==reserve.guardian().pokemon()
            &&supportMon.getOriginalPokemon()==reserve.support().pokemon()
            &&unowned(guardianMon.getOriginalPokemon())&&unowned(supportMon.getOriginalPokemon());
    }
    boolean bind(BattleStartedEvent.Post event,GuardianMultiRoster.Prepared roster){
        if(retired||reserve!=null||event==null||roster==null||!(host instanceof GuardianMultiRoster.Authority authority))return false;
        var r=roster.reservation();
        if(r==null)return false;
        try{
            String profile=supportProfile(r.site(),scope);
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
                ||b.getFormat()!=roster.format()||b.getSide1()!=roster.humans()||b.getSide2()!=roster.wilds()
                ||!authority.approvedLead(r,roster.first())||!authority.approvedLead(r,roster.second())
                ||!(selectedProfile==null?wild(r.guardian(),r.world(),r.site(),scope)&&wild(r.support(),r.world(),profile,scope):selectedProfile.exactOriginal(r,roster)&&selectedProfile.matches(r.guardian(),false)&&selectedProfile.matches(r.support(),true)))return false;
            var p=b.getSide1().getActors();var w=b.getSide2().getActors();
            if(p.length!=2||w.length!=2||p[0].getClass()!=PlayerBattleActor.class||p[1].getClass()!=PlayerBattleActor.class
                ||w[0].getClass()!=PokemonBattleActor.class||w[1].getClass()!=PokemonBattleActor.class)return false;
            var p0=(PlayerBattleActor)p[0]; var p1=(PlayerBattleActor)p[1];
            var w0=(PokemonBattleActor)w[0];var w1=(PokemonBattleActor)w[1];
            first=p0.getEntity()==r.first().player()?p0:p1;second=first==p0?p1:p0;
            guardian=w0.getEntity()==r.guardian().entity()?w0:w1;support=guardian==w0?w1:w0;
            if(guardian.getEntity()!=r.guardian().entity()||support.getEntity()!=r.support().entity())return false;
            reserve=r;prepared=roster;battle=b;guardianMon=guardian.getPokemon();supportMon=support.getPokemon();
            if(!current()||!sides()){retired=true;return false;}
            contributions=new Contributions(first,second,guardianMon,supportMon);return true;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    private boolean active(){return !retired&&battle!=null&&guardianFaint==null&&current()&&sides()
        &&BattleRegistry.getBattle(battle.getBattleId())==battle&&!battle.getEnded();}
    static boolean spreadMatches(List<String> reported,String victim,Set<String> exactSlots,boolean allRequired){
        return reported!=null&&victim!=null&&exactSlots!=null&&!reported.isEmpty()
            &&reported.size()<=exactSlots.size()&&new HashSet<>(reported).size()==reported.size()
            &&exactSlots.containsAll(reported)&&reported.contains(victim)
            &&(!allRequired||reported.size()==exactSlots.size());
    }
    private boolean targets(MoveInstruction move,BattlePokemon victim,boolean allyHeal){
        if(move==null||victim==null||move.getMove()==null)return false;
        if(!allyHeal&&move.getSpreadTargets().isEmpty())return move.getTargetPokemon()==victim;
        var kind=move.getMove().getTarget();
        if(kind==null)return false;
        // Life Dew's primary target is its user; the native [spread] field
        // explicitly names both allied active slots. Only the other human's
        // actually healed Pokémon is eligible. Direct hits such as Powder
        // Snow may similarly report an actual non-primary opponent.
        if(allyHeal){
            if(!"lifedew".equals(move.getMove().getName())||kind!=MoveTarget.allies
                ||move.getTargetPokemon()!=move.getUserPokemon())return false;
        }else if(!Set.of(MoveTarget.allAdjacentFoes,MoveTarget.allAdjacent,MoveTarget.all,MoveTarget.foeSide).contains(kind))return false;
        Set<String> slots=new HashSet<>();String exact=null;
        for(var a:battle.getActivePokemon()){
            if(a.getPNX()==null)continue;
            if(allyHeal&&a.getActor()!=first&&a.getActor()!=second)continue;
            if(!slots.add(a.getPNX()))return false;
            if(a.getBattlePokemon()==victim){if(exact!=null)return false;exact=a.getPNX();}
        }
        return (!allyHeal||slots.size()==2)&&spreadMatches(move.getSpreadTargets(),exact,slots,allyHeal);
    }
    static boolean spreadAllyHeal(String move){return "lifedew".equals(move);}
    private boolean healTargets(MoveInstruction move,BattlePokemon victim){
        if(move==null||move.getMove()==null||victim==null)return false;
        if(spreadAllyHeal(move.getMove().getName()))return targets(move,victim,true);
        return move.getSpreadTargets().isEmpty()&&move.getTargetPokemon()==victim;
    }
    /** Future native host must pair the exact scheduled HP-write closure to this
     * exact instruction; no generic event subscription/host is installed here. */
    boolean beforeHpWrite(DamageInstruction damage){
        if(pending!=null||pendingHeal!=null){retired=true;return false;}
        try{
            if(!active()||damage==null||damage.getActor().getBattle()!=battle
                ||damage.getPrivateMessage().hasOptionalArgument("from")
                ||damage.getPublicMessage().hasOptionalArgument("from"))return false;
            var set=damage.getInstructionSet();var cause=set.getMostRecentCauser(damage);
            if(!(cause instanceof MoveInstruction move)||move.getInstructionSet()!=set
                ||move.getMove()==null||move.getUserPokemon()==null||move.getTargetPokemon()==null
                ||!set.getInstructions().contains(damage)||!set.getInstructions().contains(move))return false;
            var source=move.getUserPokemon();var victim=damage.getExpectedTarget();var actor=source.getActor();
            if(victim==null||!targets(move,victim,false)
                ||actor.getPokemonList().stream().noneMatch(mon->mon==source)
                ||damage.getPublicMessage().battlePokemon(0,battle)!=victim||victim.getHealth()<=0)return false;
            var owner=victim.getActor();
            boolean outgoing=(actor==first||actor==second)&&(victim==guardianMon||victim==supportMon);
            incoming=(source==guardianMon||source==supportMon)&&(owner==first||owner==second);
            if(!outgoing&&!incoming)return false;
            pending=damage;target=victim;attacker=actor;before=victim.getHealth();turn=battle.getTurn();return true;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    boolean afterHpWrite(DamageInstruction damage){
        if(pending==null)return false;
        try{
            if(!active()||pending!=damage||battle.getTurn()!=turn){retired=true;return false;}
            if(incoming)return contributions.wound(target,target.getActor(),damage.getInstructionSet(),before,target.getHealth(),turn);
            var cause=damage.getInstructionSet().getMostRecentCauser(damage);
            String move=cause instanceof MoveInstruction m?m.getMove().getName():"";
            return contributions.hit(damage,attacker,target,before,target.getHealth(),turn,move);
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
        finally{pending=null;target=null;attacker=null;incoming=false;}
    }
    /** Every other native HP mutation on an enrolled Pokémon must be
     * observed by the same future hook and invalidate its pending wound. */
    void otherHpWrite(BattlePokemon victim){
        if(contributions!=null&&victim!=null)contributions.invalidate(victim);
    }
    /** Direct single-target ally heal, paired to exact scheduled native closure.
     * HealInstruction has no InstructionSet field: host must retain it from interpreter dispatch. */
    boolean beforeHealWrite(InstructionSet set,HealInstruction heal){
        if(pending!=null||pendingHeal!=null){retired=true;return false;}
        try{
            if(!active()||set==null||heal==null||heal.getActor().getBattle()!=battle
                ||set.getInstructions().stream().noneMatch(x->x==heal))return false;
            var cause=set.getMostRecentCauser(heal);
            if(!(cause instanceof MoveInstruction move)||move.getInstructionSet()!=set||move.getMove()==null
                ||!Set.of("healpulse","floralhealing","lifedew").contains(move.getMove().getName())
                ||move.getUserPokemon()==null||move.getTargetPokemon()==null
                ||heal.getPrivateMessage().hasOptionalArgument("from")||heal.getPublicMessage().hasOptionalArgument("from"))return false;
            var source=move.getUserPokemon();var actor=source.getActor();var victim=heal.getPrivateMessage().battlePokemon(0,battle);
            if(victim==null||!healTargets(move,victim)||heal.getPublicMessage().battlePokemon(0,battle)!=victim
                ||(actor!=first&&actor!=second)||victim.getActor()!=(actor==first?second:first)
                ||actor.getPokemonList().stream().noneMatch(x->x==source)
                ||victim.getHealth()<=0||victim.getHealth()>=victim.getMaxHealth())return false;
            pendingHeal=heal;pendingHealSet=set;target=victim;attacker=actor;before=victim.getHealth();turn=battle.getTurn();return true;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    boolean afterHealWrite(InstructionSet set,HealInstruction heal){
        if(pendingHeal==null)return false;
        try{
            if(!active()||pendingHeal!=heal||pendingHealSet!=set||battle.getTurn()!=turn){retired=true;return false;}
            var cause=set.getMostRecentCauser(heal);String move=cause instanceof MoveInstruction m?m.getMove().getName():"";
            return contributions.heal(heal,attacker,target,set,before,target.getHealth(),turn,target.getMaxHealth(),move);
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
        finally{pendingHeal=null;pendingHealSet=null;target=null;attacker=null;}
    }
    static boolean terminalFresh(Instant end,Instant now){return end!=null&&now!=null&&!now.isBefore(end)
        &&java.time.Duration.between(end,now).compareTo(java.time.Duration.ofSeconds(2))<0;}
    boolean unexpired(){return reserve!=null&&reserve.expires().isAfter(Instant.now())
        &&(endedAt==null||terminalFresh(endedAt,Instant.now()))&&!retired;}
    boolean activeForChoice(PokemonBattle expected,PokemonBattleActor actor,boolean helper){
        try{return expected==battle&&actor==(helper?support:guardian)&&active();}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean attachedTo(PokemonBattle expected){return battle!=null&&battle==expected&&!retired&&current();}
    void retire(){retired=true;}
    void otherHpWrite(Pokemon observed){
        if(contributions==null||observed==null||first==null||second==null)return;
        for(var actor:List.of(first,second))for(var mon:actor.getPokemonList())
            if(mon.getEffectedPokemon()==observed)otherHpWrite(mon);
    }
    List<DirectChange> terminalChanges(){
        try{return retired&&battle!=null&&battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==null&&guardianFaint!=null&&supportFaint!=null&&contributions!=null&&contributions.complete()
            ?List.copyOf(contributions.changes):List.of();}
        catch(RuntimeException|LinkageError denied){return List.of();}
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
            if(pending!=null||pendingHeal!=null||!current()||!sides()||!battle.getEnded()||!event.isPvW()
                ||!event.getWasVictory()||event.getWasCapture()||event.getWasForfeit()||event.getWasFled()
                ||event.getWasStopped()||event.getForfeitedBy()!=null||!contributions.complete()
                ||!exactOutcome(battle.getWinners(),battle.getLosers())){retired=true;return false;}
            guardianFaint=faint(guardianMon);supportFaint=faint(supportMon);
            if(guardianFaint==null||supportFaint==null){retired=true;return false;}endedAt=Instant.now();return true;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    Optional<Review> victory(BattleVictoryEvent event){
        if(retired||guardianFaint==null||event==null||event.getBattle()!=battle)return Optional.empty();
        try{
            if(BattleRegistry.getBattle(battle.getBattleId())!=null)return Optional.empty();
            retired=true;
            if(!terminalFresh(endedAt,Instant.now())||!current()||!sides()||!battle.getEnded()||event.getWasWildCapture()
                ||!exactOutcome(event.getWinners(),event.getLosers())||!exactOutcome(battle.getWinners(),battle.getLosers())
                ||!guardianFaint.equals(faint(guardianMon))||!supportFaint.equals(faint(supportMon)))return Optional.empty();
            return Optional.of(new Review(reserve.site(),reserve.run(),battle.getBattleId(),first.getUuid(),second.getUuid(),
                reserve.guardian().entity().method_5667(),reserve.guardian().pokemon().getUuid(),
                reserve.support().entity().method_5667(),reserve.support().pokemon().getUuid(),guardianFaint,supportFaint,
                Instant.now(),contributions.firstMode(),contributions.secondMode(),scope));
        }catch(RuntimeException|LinkageError denied){retired=true;return Optional.empty();}
    }
}
