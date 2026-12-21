package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.model.ai.BattleAI;
import com.cobblemon.mod.common.api.battles.model.actor.AIBattleActor;
import com.cobblemon.mod.common.api.battles.model.actor.BattleActor;
import com.cobblemon.mod.common.battles.interpreter.instructions.TurnInstruction;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.net.messages.client.battle.BattleHealthChangePacket;
import java.util.*;

/**
 * Explicit unregistered native BattleAI choice adapter. The stock
 * PokemonBattleActor remains the sole dispatcher: this returns a legal
 * response to the native choose() call, never writes Showdown or responses.
 * No factory installation, approved boss, event registration or live test.
 */
final class GuardianChoiceAI implements BattleAI {
    record Cue(String run,UUID battle,String site,int turn,String phase,String text,String move,String targetPnx) {}
    @FunctionalInterface interface CueSink {
        /** A future reviewed read-only host may accept this immediate selection cue. */
        boolean offer(Cue cue);
    }
    /** One custom selection/cue per exact request and turn. */
    static final class TurnFence {
        private Object lastRequest;
        private int lastTurn=0;
        private boolean retired;
        boolean available(Object request,int turn){
            return !retired&&request!=null&&turn>lastTurn&&request!=lastRequest;
        }
        boolean consume(Object request,int turn){
            if(!available(request,turn))return false;
            lastRequest=request;lastTurn=turn;
            return true;
        }
        void retire(){retired=true;lastRequest=null;}
    }
    // The pinned native turn dispatcher sends the choice before publishing
    // PokemonBattle.turn. Only the actual ordinary actor.turn call chain
    // can use the next logical turn; forced/reissued/other callbacks use stock.
    record Frame(Class<?> owner,String method,int bci) {}
    static final List<Frame> NORMAL_STACK=List.of(
        new Frame(AIBattleActor.class,"onChoiceRequested",24),
        new Frame(BattleActor.class,"turn",122),
        new Frame(PokemonBattle.class,"turn",46),
        new Frame(TurnInstruction.class,"invoke$lambda$0",50));
    static boolean exactNormalStack(List<Frame> frames){
        int i=0;
        for(var f:frames)if(i<NORMAL_STACK.size()&&f.equals(NORMAL_STACK.get(i)))i++;
        return i==NORMAL_STACK.size();
    }
    static int nextTurn(int published,List<Frame> frames){
        return published>=0&&published<Integer.MAX_VALUE&&exactNormalStack(frames)?published+1:0;
    }
    private static final StackWalker STACK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    private static List<Frame> nativeFrames(){return STACK.walk(s->s.map(f->new Frame(
        f.getDeclaringClass(),f.getMethodName(),f.getByteCodeIndex())).toList());}
    private final BattleAI stock;
    private final CueSink cues;
    private final TurnFence fence=new TurnFence();
    private GuardianProposalStartGate gate;
    private GuardianProposalStartGate.Reservation reservation;
    private PokemonBattle battle;
    private PokemonBattleActor actor;
    private GuardianTactics tactics;
    private boolean busy,retired;
    GuardianChoiceAI(BattleAI stock,CueSink cues){
        this.stock=Objects.requireNonNull(stock);this.cues=Objects.requireNonNull(cues);
    }
    /** Explicit post-start host call; cannot adopt another battle or actor. */
    boolean bindAfterStart(GuardianProposalStartGate gate,GuardianProposalStartGate.Reservation reserve,
                           PokemonBattle battle,PokemonBattleActor actor){
        if(retired||this.gate!=null||gate==null||reserve==null||battle==null||actor==null||!gate.onServerThread())return false;
        try{
            var b=reserve.binding();
            if(b==null||!gate.active(b.guardian(),b.pokemon()).filter(b::equals).isPresent()
                ||actor.getClass()!=PokemonBattleActor.class||actor.getBattleAI()!=this
                ||BattleRegistry.getBattle(battle.getBattleId())!=battle||actor.getBattle()!=battle||!battle.isPvW()
                ||battle.getEnded()||actor.getEntity()!=reserve.entity()||actor.getPokemon().getOriginalPokemon()!=reserve.pokemon())
                return false;
            this.gate=gate;reservation=reserve;this.battle=battle;this.actor=actor;
            tactics=new GuardianTactics(gate,reserve,battle);
            return true;
        }catch(RuntimeException|LinkageError rejected){return false;}
    }
    private ShowdownActionRequest exactRequest(ActiveBattlePokemon active,PokemonBattle b,BattleSide side,
                                               ShowdownMoveset moves,boolean forceSwitch){
        if(retired||gate==null||!gate.onServerThread()||b!=battle||active==null||moves==null||forceSwitch
                ||side==null||actor==null||!actor.getMustChoose()||!actor.getResponses().isEmpty()
                ||!actor.getExpectingPassActions().isEmpty()||actor.getBattleAI()!=this
                ||actor.getSide()!=side||active.getSide()!=side||active.getActor()!=actor
                ||active.getBattle()!=battle||actor.getActivePokemon().size()!=1
                ||actor.getActivePokemon().getFirst()!=active)return null;
        var request=actor.getRequest();
        if(request==null||request.getWait()||request.getActive()==null||request.getActive().size()!=1
                ||request.getActive().getFirst()!=moves||request.getForceSwitch().size()>1
                ||request.getForceSwitch().stream().anyMatch(Boolean.TRUE::equals))return null;
        var owner=reservation.binding();
        if(!gate.active(owner.guardian(),owner.pokemon()).filter(owner::equals).isPresent()
                ||BattleRegistry.getBattle(battle.getBattleId())!=battle||battle.getEnded()||!battle.isPvW()
                ||actor.getEntity()!=reservation.entity()||actor.getPokemon()!=active.getBattlePokemon()
                ||active.getBattlePokemon().getOriginalPokemon()!=reservation.pokemon())return null;
        return request;
    }
    @Override public ShowdownActionResponse choose(ActiveBattlePokemon active,PokemonBattle b,BattleSide side,
                                                    ShowdownMoveset moves,boolean forceSwitch){
        if(busy||retired||gate==null)return stock.choose(active,b,side,moves,forceSwitch);
        busy=true;
        try{
            var request=exactRequest(active,b,side,moves,forceSwitch);
            if(request!=null){
                int published=b.getTurn();
                int turn=nextTurn(published,nativeFrames());
                if(fence.available(request,turn)){
                    var result=tactics.proposeAtTurn(active,moves,turn).orElse(null);
                    if(result!=null&&result.turn()==turn&&exactRequest(active,b,side,moves,forceSwitch)==request
                        &&result.response().isValid(active,moves,false)&&fence.consume(request,turn)){
                        // Burn exactly one override before offering the cue;
                        // a refused or re-entrant cue cannot replay this turn.
                        var pick=result.pick();
                        var cue=new Cue(reservation.binding().encounterId(),b.getBattleId(),reservation.dungeon(),turn,
                            pick.phase(),pick.cue(),pick.move(),result.targetPnx());
                        if(cues.offer(cue)&&b.getTurn()==published&&exactRequest(active,b,side,moves,forceSwitch)==request
                            &&result.response().isValid(active,moves,false))
                            return result.response();
                    }
                }
            }
        }catch(RuntimeException|LinkageError rejected){/* use existing native stock AI, never a second dispatch */}
        finally{busy=false;}
        return stock.choose(active,b,side,moves,forceSwitch);
    }
    @Override public void onHealthChange(BattleHealthChangePacket message){stock.onHealthChange(message);}
    void retire(){retired=true;fence.retire();gate=null;reservation=null;battle=null;actor=null;tactics=null;}
}
