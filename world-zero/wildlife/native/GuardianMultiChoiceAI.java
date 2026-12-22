package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.model.ai.BattleAI;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.net.messages.client.battle.BattleHealthChangePacket;
import java.util.*;

/** Optional unregistered symmetric tactical choice adapter. Never sends
 * a response directly, never writes native active slots or starts combat. */
final class GuardianMultiChoiceAI implements BattleAI {
    record Cue(String run,UUID battle,String site,boolean support,int turn,String phase,String text,String move,String target) {}
    @FunctionalInterface interface CueSink {boolean offer(Cue cue);}
    private final String site;
    private final GuardianMultiArena.Scope scope;
    private final boolean helper;
    private final BattleAI stock;
    private final CueSink sink;
    private final GuardianChoiceAI.TurnFence fence=new GuardianChoiceAI.TurnFence();
    private GuardianMultiEvidence evidence;
    private PokemonBattle battle;
    private PokemonBattleActor actor;
    private String run;
    private boolean busy,retired;
    private static final StackWalker STACK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    GuardianMultiChoiceAI(String site,boolean support,BattleAI stock,CueSink sink){
        this(site,support,stock,sink,GuardianMultiArena.ROOM_ONLY);}
    GuardianMultiChoiceAI(String site,boolean support,BattleAI stock,CueSink sink,GuardianMultiArena.Scope scope){
        if(GuardianMultiEvidence.supportProfile(site,scope)==null)throw new IllegalArgumentException("canonical pair site");
        this.site=site;this.scope=scope;helper=support;this.stock=Objects.requireNonNull(stock);this.sink=Objects.requireNonNull(sink);
    }
    static List<GuardianTactics.Pick> choices(String site,boolean support,int turn,int hp,int maximum,Set<String> legal){
        return choices(site,support,turn,hp,maximum,legal,GuardianMultiArena.ROOM_ONLY);}
    static List<GuardianTactics.Pick> choices(String site,boolean support,int turn,int hp,int maximum,Set<String> legal,GuardianMultiArena.Scope scope){
        if(GuardianMultiEvidence.supportProfile(site,scope)==null)return List.of();
        if(!support)return GuardianTactics.choices(site,turn,hp,maximum,legal);
        // Supporting specimens always use a single-target basic attack from
        // their existing reviewed envelope. No simultaneous support spread,
        // status spam or duplicate enraged phase.
        var profile=GuardianTactics.profile(GuardianMultiEvidence.supportProfile(site,scope));
        return profile!=null&&turn>0&&hp>0&&maximum>=hp&&legal!=null&&legal.contains(profile.basic())
            ?List.of(new GuardianTactics.Pick(profile.basic(),"Support","Covering strike",turn)):List.of();
    }
    boolean bind(GuardianMultiEvidence evidence,GuardianMultiEvidence.Reservation reserve,PokemonBattle battle,PokemonBattleActor actor){
        if(retired||this.evidence!=null||evidence==null||reserve==null||!site.equals(reserve.site())||actor==null)return false;
        try{
            if(actor.getBattleAI()!=this||!evidence.activeForChoice(battle,actor,helper))return false;
            this.evidence=evidence;this.battle=battle;this.actor=actor;this.run=reserve.run();return true;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    private ShowdownActionRequest request(ActiveBattlePokemon active,PokemonBattle b,BattleSide side,ShowdownMoveset moves,boolean forced){
        if(retired||evidence==null||b!=battle||actor==null||active==null||moves==null||side==null||forced
            ||!evidence.activeForChoice(b,actor,helper)||actor.getBattleAI()!=this||!actor.getMustChoose()
            ||!actor.getResponses().isEmpty()||!actor.getExpectingPassActions().isEmpty()||actor.getSide()!=side
            ||active.getSide()!=side||active.getActor()!=actor||active.getBattle()!=b||!active.isAlive()
            ||actor.getActivePokemon().size()!=1||actor.getActivePokemon().getFirst()!=active
            ||actor.getPokemon()!=active.getBattlePokemon()||moves.hasActiveGimmick())return null;
        var r=actor.getRequest();
        return r!=null&&!r.getWait()&&r.getActive()!=null&&r.getActive().size()==1&&r.getActive().getFirst()==moves
            &&r.getForceSwitch().size()<=1&&r.getForceSwitch().stream().noneMatch(Boolean.TRUE::equals)?r:null;
    }
    private record Selection(GuardianTactics.Pick pick,String target,MoveActionResponse response) {}
    private Selection select(ActiveBattlePokemon active,ShowdownMoveset moves,int turn){
        var available=new HashMap<String,InBattleMove>();var seen=new HashSet<String>();
        for(var move:moves.getMoves()){
            if(move.getId()==null||!seen.add(move.getId()))return null;
            if(move.canBeUsed()&&!move.getDisabled()&&move.getPp()>0)available.put(move.getId(),move);
        }
        var mon=active.getBattlePokemon();
        for(var pick:choices(site,helper,turn,mon.getHealth(),mon.getMaxHealth(),available.keySet(),scope)){
            var move=available.get(pick.move());var target=move.getTarget();if(target==null)continue;
            String pnx=null;
            if(Set.of(MoveTarget.normal,MoveTarget.any,MoveTarget.adjacentFoe).contains(target)){
                var options=move.getTargets(active);if(options==null)continue;
                var human=Arrays.asList(battle.getSide1().getActors());
                var exact=options.stream().filter(t->t instanceof ActiveBattlePokemon a&&a.isAlive()&&a.hasPokemon()
                     &&human.stream().anyMatch(p->p==a.getActor())&&!active.isAllied(t)&&t.getPNX()!=null)
                    .map(Targetable::getPNX).distinct().sorted().toList();
                if(exact.isEmpty())continue;
                pnx=exact.get(Math.floorMod(pick.targetOffset(),exact.size()));
            }else if(helper||!Set.of(MoveTarget.allAdjacentFoes,MoveTarget.foeSide).contains(target))continue;
            var response=new MoveActionResponse(pick.move(),pnx,null);
            if(response.isValid(active,moves,false))return new Selection(pick,pnx,response);
        }
        return null;
    }
    @Override public ShowdownActionResponse choose(ActiveBattlePokemon active,PokemonBattle b,BattleSide side,ShowdownMoveset moves,boolean forced){
        if(busy||retired||evidence==null)return stock.choose(active,b,side,moves,forced);
        busy=true;
        try{
            var r=request(active,b,side,moves,forced);
            if(r!=null){
                int published=b.getTurn();int turn=GuardianChoiceAI.nextTurn(published,STACK.walk(s->s.map(f->
                    new GuardianChoiceAI.Frame(f.getDeclaringClass(),f.getMethodName(),f.getByteCodeIndex())).toList()));
                if(fence.available(r,turn)){
                    var selected=select(active,moves,turn);
                    if(selected!=null&&request(active,b,side,moves,forced)==r&&fence.consume(r,turn)){
                        var p=selected.pick();var cue=new Cue(run,b.getBattleId(),site,helper,turn,p.phase(),p.cue(),p.move(),selected.target());
                        if(sink.offer(cue)&&b.getTurn()==published&&request(active,b,side,moves,forced)==r
                            &&selected.response().isValid(active,moves,false))return selected.response();
                    }
                }
            }
        }catch(RuntimeException|LinkageError denied){/* native stock fallback */}
        finally{busy=false;}
        return stock.choose(active,b,side,moves,forced);
    }
    @Override public void onHealthChange(BattleHealthChangePacket packet){stock.onHealthChange(packet);}
    void retire(){retired=true;fence.retire();evidence=null;actor=null;battle=null;}
}
