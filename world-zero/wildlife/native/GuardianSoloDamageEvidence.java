package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.interpreter.instructions.*;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import kotlin.jvm.functions.Function0;
import java.util.*;

/** Dormant solo-only direct HP evidence using the same already reviewed
 * DamageInstruction and central setter mixin boundaries as paired combat. */
final class GuardianSoloDamageEvidence {
    private static final Map<PokemonBattle,GuardianSoloDamageEvidence> ACTIVE=new IdentityHashMap<>();
    private final PokemonBattle battle;
    private final BattleSide humans,wilds;
    private final BattlePokemon lead,target;
    private final Set<Object> accepted=Collections.newSetFromMap(new IdentityHashMap<>());
    record Hit(int turn,String move,int before,int after) {}
    record Contribution(UUID battle,UUID player,UUID originalLead,UUID guardianPokemon,int total,List<Hit> hits) {}
    private final List<Hit> hits=new ArrayList<>();
    private int total,receipts;private Contribution endedContribution;
    private boolean retired;
    private GuardianSoloDamageEvidence(PokemonBattle b,BattleSide h,BattleSide w,BattlePokemon p,BattlePokemon t){battle=b;humans=h;wilds=w;lead=p;target=t;}
    static synchronized GuardianSoloDamageEvidence attach(PokemonBattle b,BattleSide h,BattleSide w){
        try{
            ACTIVE.entrySet().removeIf(e->e.getValue().retired||e.getKey().getEnded());
            if(b==null||h==null||w==null||ACTIVE.size()>=128||ACTIVE.containsKey(b)||BattleRegistry.getBattle(b.getBattleId())!=b||
                h.getActors().length!=1||w.getActors().length!=1||!(h.getActors()[0] instanceof PlayerBattleActor p)||
                !(w.getActors()[0] instanceof PokemonBattleActor q)||p.getPokemonList().size()!=1)return null;
            var review=new GuardianSoloDamageEvidence(b,h,w,p.getPokemonList().getFirst(),q.getPokemon());
            if(!review.sides()||b.getEnded())return null;
            ACTIVE.put(b,review);return review;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static synchronized GuardianSoloDamageEvidence find(PokemonBattle b){return ACTIVE.get(b);}
    private static synchronized void remove(PokemonBattle b,GuardianSoloDamageEvidence exact){ACTIVE.remove(b,exact);}
    void close(){retired=true;remove(battle,this);}
    private boolean sides(){
        return battle.getSide1()==humans&&battle.getSide2()==wilds&&
            humans.getActors().length==1&&wilds.getActors().length==1&&humans.getActors()[0]==lead.getActor()&&wilds.getActors()[0]==target.getActor()&&
            lead.getActor().getPokemonList().size()==1&&lead.getActor().getPokemonList().getFirst()==lead&&target.getActor() instanceof PokemonBattleActor p&&p.getPokemon()==target;
    }
    private boolean active(){return !retired&&find(battle)==this&&sides()&&BattleRegistry.getBattle(battle.getBattleId())==battle&&!battle.getEnded();}
    static int reduction(int before,int after,int max,boolean exactlyOne,boolean sameTurn,boolean fresh){
        return exactlyOne&&sameTurn&&fresh&&max>0&&before>0&&before<=max&&after>=0&&after<before?before-after:0;
    }
    private boolean targets(MoveInstruction move){
        if(move.getSpreadTargets().isEmpty())return move.getTargetPokemon()==target;
        if(!Set.of(MoveTarget.allAdjacentFoes,MoveTarget.allAdjacent,MoveTarget.all,MoveTarget.foeSide).contains(move.getMove().getTarget()))return false;
        Set<String> slots=new HashSet<>();String exact=null;
        for(var a:battle.getActivePokemon()){
            if(a.getPNX()==null)continue;
            if(!slots.add(a.getPNX()))return false;
            if(a.getBattlePokemon()==target){if(exact!=null)return false;exact=a.getPNX();}
        }
        return GuardianMultiEvidence.spreadMatches(move.getSpreadTargets(),exact,slots,false);
    }
    private boolean direct(DamageInstruction damage,BattlePokemon victim){
        try{
            if(!active()||damage==null||victim!=target||accepted.contains(damage)||damage.getExpectedTarget()!=target||damage.getActor().getBattle()!=battle||
                damage.getPrivateMessage().hasOptionalArgument("from")||damage.getPublicMessage().hasOptionalArgument("from"))return false;
            var set=damage.getInstructionSet();
            return set!=null&&set.getMostRecentCauser(damage) instanceof MoveInstruction m&&m.getInstructionSet()==set&&
                set.getInstructions().contains(damage)&&set.getInstructions().contains(m)&&m.getMove()!=null&&m.getUserPokemon()==lead&&
                m.getTargetPokemon()!=null&&targets(m)&&damage.getPublicMessage().battlePokemon(0,battle)==target&&target.getHealth()>0;
        }catch(RuntimeException|LinkageError denied){retired=true;return false;}
    }
    <T> Function0<T> wrap(DamageInstruction damage,BattlePokemon victim,Function0<T> stock){
        return ()->{
            GuardianMultiHpBoundary.WriteFence fence=null;int before=0,turn=0,max=0;String move=null;boolean claimed=false,finished=false;
            try{
                if(direct(damage,victim)){
                    before=target.getHealth();turn=battle.getTurn();max=target.getMaxHealth();
                    if(damage.getInstructionSet().getMostRecentCauser(damage) instanceof MoveInstruction actual)move=actual.getMove().getName();
                    if(move!=null&&hits.size()<1024){fence=GuardianMultiHpBoundary.soloBegin(target.getEffectedPokemon());claimed=fence!=null;}
                }
            }catch(RuntimeException|LinkageError denied){retired=true;}
            try{T result=stock.invoke();finished=true;return result;}
            finally{
                if(claimed){
                    GuardianMultiHpBoundary.soloEnd(fence);
                    try{
                        int amount=reduction(before,target.getHealth(),max,finished&&fence.exactlyOne(),battle.getTurn()==turn&&sides(),accepted.add(damage));
                        if(amount>0){total=Math.addExact(total,amount);receipts=Math.addExact(receipts,1);hits.add(new Hit(turn,move,before,target.getHealth()));}
                        else if(!finished||!fence.exactlyOne())retired=true;
                    }catch(RuntimeException|LinkageError denied){retired=true;}
                }
            }
        };
    }
    private Optional<Contribution> terminalSnapshot(UUID actualBattle,UUID player,UUID originalLead,UUID guardianPokemon,boolean registered){
        try{
            if(retired||find(battle)!=this||!battle.getEnded()||!sides()||(registered?BattleRegistry.getBattle(battle.getBattleId())!=battle:BattleRegistry.getBattle(battle.getBattleId())!=null)
                ||total<=0||receipts<=0||actualBattle==null||!battle.getBattleId().equals(actualBattle)||!lead.getActor().getUuid().equals(player)||
                !lead.getOriginalPokemon().getUuid().equals(originalLead)||!target.getOriginalPokemon().getUuid().equals(guardianPokemon)||
                target.getHealth()!=0||target.getFaintedAt()==null||target.getFaintedAt()<0||
                hits.size()!=receipts||hits.stream().mapToInt(h->h.before()-h.after()).sum()!=total)return Optional.empty();
            return Optional.of(new Contribution(actualBattle,player,originalLead,guardianPokemon,total,List.copyOf(hits)));
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    /** Stock BATTLE_ENDED fires before the native registry closes. Freeze
     * this exact contribution but do not expose terminal authority yet. */
    Optional<Contribution> endedContribution(UUID actualBattle,UUID player,UUID originalLead,UUID guardianPokemon){
        if(endedContribution!=null)return Optional.empty();
        var result=terminalSnapshot(actualBattle,player,originalLead,guardianPokemon,true);result.ifPresent(c->endedContribution=c);return result;
    }
    /** Post-close BATTLE_VICTORY must retain the same immutable direct HP witnesses. */
    Optional<Contribution> contribution(UUID actualBattle,UUID player,UUID originalLead,UUID guardianPokemon){
        if(endedContribution==null)return Optional.empty();
        return terminalSnapshot(actualBattle,player,originalLead,guardianPokemon,false).filter(endedContribution::equals);
    }
    int total(){try{return endedContribution!=null?contribution(endedContribution.battle(),endedContribution.player(),endedContribution.originalLead(),endedContribution.guardianPokemon()).map(Contribution::total).orElse(0):0;}
        catch(RuntimeException|LinkageError denied){return 0;}}
}
