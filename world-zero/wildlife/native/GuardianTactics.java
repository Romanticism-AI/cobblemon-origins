package origins.nativeproof;

import java.util.*;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;

/**
 * Closed deterministic proposal for the nine native Guardian candidates.
 * Produces a readable cue only with a legal proposed move response; never
 * submits it, assigns an AI, changes stats, or registers a callback.
 */
final class GuardianTactics {
    record Profile(String signature,String basic,String opening,int openingTurn,int rhythm,String cue) {}
    static Profile profile(String site){
        return switch(site){
            case "moraine" -> new Profile("powdersnow","tackle",null,0,3,"Moraine · White Fan");
            case "iceglass" -> new Profile("powdersnow","astonish","leer",2,3,"Iceglass · Frost Echo");
            case "whiteout" -> new Profile("scratch","scratch","leer",1,1,"Whiteout · Raking Flurry");
            case "reedglass" -> new Profile("watergun","watergun",null,0,1,"Reedglass · Sluice Jet");
            case "fulgar" -> new Profile("thundershock","tackle",null,0,2,"Fulgar · Live Conductor");
            case "thunderhead" -> new Profile("thundershock","tackle","leer",1,2,"Thunderhead · Storm Pulse");
            case "cinderline" -> new Profile("ember","tackle","growl",2,2,"Cinderline · Kiln Spark");
            case "blackglass" -> new Profile("smackdown","tackle","tailwhip",1,2,"Blackglass · Falling Stone");
            case "ashencrown" -> new Profile("ember","tackle","growl",2,2,"Ashen Crown · Cinder Surge");
            default -> null;
        };
    }
    record Pick(String move,String phase,String cue,int targetOffset) {}
    static List<Pick> choices(String dungeon,int turn,int health,int maximum,Set<String> legal){
        var p=profile(dungeon);var baseline=GuardianLoadoutSpec.target(dungeon);
        if(p==null||baseline==null||turn<1||health<=0||maximum<health||legal==null||legal.isEmpty())
            return List.of();
        boolean pressured=100L*health<=35L*maximum;
        // Only the existing approved-for-review move envelope is usable.
        var allowed=new LinkedHashSet<String>();
        for(var move:baseline.moves())allowed.add(move.id());
        var order=new LinkedHashSet<String>();
        if(!pressured&&p.opening!=null&&turn==p.openingTurn)order.add(p.opening);
        if(turn%(pressured?2:p.rhythm)==0){order.add(p.signature);order.add(p.basic);}
        else {order.add(p.basic);order.add(p.signature);}
        // Utility is intentionally never used again as a fallback. No
        // sleep, stat-spam, gimmicks or fabricated additional abilities.
        var result=new ArrayList<Pick>();
        for(var move:order){
            if(!allowed.contains(move)||!legal.contains(move))continue;
            String reason=move.equals(p.opening)?"Opening":pressured?"Pressured":"Steady";
            String cue=move.equals(p.signature)?p.cue:move.equals(p.opening)?"Guard posture": "Measured strike";
            result.add(new Pick(move,reason,cue,turn-1));
        }
        return List.copyOf(result);
    }
    record Proposal(int turn,Pick pick,String targetPnx,MoveActionResponse response) {}
    private final GuardianProposalStartGate gate;
    private final GuardianProposalStartGate.Reservation reserve;
    private final PokemonBattle exactBattle;
    GuardianTactics(GuardianProposalStartGate gate,GuardianProposalStartGate.Reservation reserve,PokemonBattle exactBattle){
        this.gate=Objects.requireNonNull(gate);this.reserve=Objects.requireNonNull(reserve);
        this.exactBattle=Objects.requireNonNull(exactBattle);
    }
    Optional<Proposal> propose(ActiveBattlePokemon active,ShowdownMoveset moves){
        return proposeAtTurn(active,moves,exactBattle.getTurn());
    }
    // Native TurnInstruction publishes its new turn only after the actor
    // choice callback. The exact callback stack gate supplies next turn;
    // the standalone preview remains in the current published turn.
    Optional<Proposal> proposeAtTurn(ActiveBattlePokemon active,ShowdownMoveset moves,int requestedTurn){
        if(active==null||moves==null||!gate.onServerThread()||requestedTurn<1)return Optional.empty();
        try{
            var b=reserve.binding();
            if(!gate.active(b.guardian(),b.pokemon()).filter(b::equals).isPresent()
                ||active.getBattle()!=exactBattle||BattleRegistry.getBattle(exactBattle.getBattleId())!=exactBattle
                ||!exactBattle.isPvW()||exactBattle.getEnded()||!active.isAlive()
                ||!(active.getActor() instanceof PokemonBattleActor wild)
                ||wild.getEntity()!=reserve.entity()||wild.getPokemon()!=active.getBattlePokemon()
                ||active.getBattlePokemon().getOriginalPokemon()!=reserve.pokemon()
                ||moves.hasActiveGimmick())return Optional.empty();
            int published=exactBattle.getTurn();
            if(requestedTurn!=published&&(published==Integer.MAX_VALUE||requestedTurn!=published+1))return Optional.empty();
            int turn=requestedTurn;
            var mon=active.getBattlePokemon();
            var available=new HashMap<String,InBattleMove>();
            var seen=new HashSet<String>();
            for(var move:moves.getMoves()){
                if(move.getId()==null||!seen.add(move.getId()))return Optional.empty();
                if(move.canBeUsed()&&!move.getDisabled()&&move.getPp()>0)available.put(move.getId(),move);
            }
            for(var pick:choices(reserve.dungeon(),turn,mon.getHealth(),mon.getMaxHealth(),available.keySet())){
                var move=available.get(pick.move());
                var target=move.getTarget();
                if(target==null)continue;
                String pnx=null;
                if(Set.of(MoveTarget.normal,MoveTarget.any,MoveTarget.adjacentFoe).contains(target)){
                    var nativeTargets=move.getTargets(active);
                    if(nativeTargets==null)continue;
                    var foes=nativeTargets.stream().filter(t->t instanceof ActiveBattlePokemon a&&a.isAlive()
                            && !active.isAllied(t)&&t.hasPokemon()&&t.getPNX()!=null)
                        .map(Targetable::getPNX).distinct().sorted().toList();
                    if(foes.isEmpty())continue;
                    pnx=foes.get(Math.floorMod(pick.targetOffset(),foes.size()));
                }else if(!Set.of(MoveTarget.allAdjacent,MoveTarget.allAdjacentFoes,MoveTarget.all,MoveTarget.foeSide)
                            .contains(target))continue;
                var response=new MoveActionResponse(pick.move(),pnx,null);
                // Ask the pinned native rule engine to refuse malformed
                // or disabled responses before returning any advertised cue.
                if(response.isValid(active,moves,false))
                    return Optional.of(new Proposal(turn,pick,pnx,response));
            }
        }catch(RuntimeException|LinkageError rejected){return Optional.empty();}
        return Optional.empty();
    }
}
