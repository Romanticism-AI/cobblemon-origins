package origins.nativeproof;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.model.ai.BattleAI;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.battles.ai.RandomBattleAI;
import com.cobblemon.mod.common.net.messages.client.battle.BattleHealthChangePacket;
import java.util.*;

/** Selected profile stock choice only, exact current request/logical turn.
 * No packet/response writes, direct damage, or unreviewed move injection. */
final class GuardianSelectedChoiceAI implements BattleAI {
    interface Guard{boolean active(PokemonBattle battle,PokemonBattleActor actor);}
    record Cue(int turn,String phase,String move){}
    @FunctionalInterface interface CueSink{void offer(PokemonBattle battle,PokemonBattleActor actor,Cue cue);}
    private final GuardianSelectedNativeScope.Profile profile;private final Guard guard;private final CueSink cues;private final BattleAI stock=new RandomBattleAI();
    private PokemonBattle battle;private PokemonBattleActor actor;private boolean busy,closed,pressureAnnounced;
    private final GuardianChoiceAI.TurnFence fence=new GuardianChoiceAI.TurnFence();
    private static final StackWalker STACK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    GuardianSelectedChoiceAI(GuardianSelectedNativeScope.Profile p,Guard g){this(p,g,(b,a,c)->{});}
    GuardianSelectedChoiceAI(GuardianSelectedNativeScope.Profile p,Guard g,CueSink c){profile=Objects.requireNonNull(p);guard=Objects.requireNonNull(g);cues=Objects.requireNonNull(c);}
    private void cue(PokemonBattle b,int turn,String move,int hp,int max){
        if(!profile.alpha()||max<=0||!guard.active(b,actor))return;
        boolean pressure=100L*hp<=35L*max;
        String phase=null;
        if(pressure&&!pressureAnnounced&&profile.pressure()!=profile.rhythm()){pressureAnnounced=true;phase="pressure";}
        else if(!pressure&&turn==profile.openingTurn()&&move.equals(profile.opening()))phase="opening";
        else if(move.equals(profile.signature())&&!move.equals(profile.basic()))phase="signature";
        if(phase!=null)try{cues.offer(b,actor,new Cue(turn,phase,move));}catch(RuntimeException|LinkageError ignored){/* cosmetic cue cannot replace the already accepted stock response */}
    }
    boolean bind(PokemonBattle b,PokemonBattleActor a){if(closed||battle!=null||b==null||a==null||a.getBattleAI()!=this||!guard.active(b,a))return false;battle=b;actor=a;return true;}
    static String preferred(GuardianSelectedNativeScope.Profile p,int turn,int hp,int max,Set<String> legal){
        if(p==null||turn<1||hp<1||max<hp||legal==null)return null;boolean press=100L*hp<=35L*max;
        var order=new LinkedHashSet<String>();if(!press&&turn==p.openingTurn()&&p.opening()!=null)order.add(p.opening());
        if(turn%(press?p.pressure():p.rhythm())==0){order.add(p.signature());order.add(p.basic());}else{order.add(p.basic());order.add(p.signature());}
        for(var m:order)if(legal.contains(m)&&p.moves().stream().anyMatch(s->s.id().equals(m)))return m;
        return null;
    }
    private ShowdownActionRequest request(ActiveBattlePokemon active,PokemonBattle b,BattleSide side,ShowdownMoveset moves,boolean forced){
        if(closed||battle!=b||actor==null||!guard.active(b,actor)||active==null||side==null||moves==null||forced||actor.getBattleAI()!=this||!actor.getMustChoose()||!actor.getResponses().isEmpty()||!actor.getExpectingPassActions().isEmpty()||actor.getSide()!=side||active.getSide()!=side||active.getActor()!=actor||active.getBattle()!=b||!active.isAlive()||actor.getActivePokemon().size()!=1||actor.getActivePokemon().getFirst()!=active||actor.getPokemon()!=active.getBattlePokemon()||moves.hasActiveGimmick())return null;
        var r=actor.getRequest();return r!=null&&!r.getWait()&&r.getActive()!=null&&r.getActive().size()==1&&r.getActive().getFirst()==moves&&r.getForceSwitch().size()<=1&&r.getForceSwitch().stream().noneMatch(Boolean.TRUE::equals)?r:null;
    }
    @Override public ShowdownActionResponse choose(ActiveBattlePokemon active,PokemonBattle b,BattleSide side,ShowdownMoveset moves,boolean forced){
        if(busy||closed||battle==null)return stock.choose(active,b,side,moves,forced);busy=true;
        try{
            var req=request(active,b,side,moves,forced);if(req!=null){
                int published=b.getTurn();int turn=GuardianChoiceAI.nextTurn(published,STACK.walk(s->s.map(f->new GuardianChoiceAI.Frame(f.getDeclaringClass(),f.getMethodName(),f.getByteCodeIndex())).toList()));
                if(fence.available(req,turn)){
                    var legal=new HashMap<String,InBattleMove>();var seen=new HashSet<String>();for(var m:moves.getMoves()){if(m.getId()==null||!seen.add(m.getId()))return stock.choose(active,b,side,moves,forced);if(m.canBeUsed()&&!m.getDisabled()&&m.getPp()>0)legal.put(m.getId(),m);}
                    var mon=active.getBattlePokemon();String move=preferred(profile,turn,mon.getHealth(),mon.getMaxHealth(),legal.keySet());if(move!=null){
                        var m=legal.get(move);var target=m.getTarget();String pnx=null;boolean allowed=false;
                        if(Set.of(MoveTarget.normal,MoveTarget.any,MoveTarget.adjacentFoe).contains(target)){
                            var options=m.getTargets(active);if(options!=null){var expected=Arrays.asList(battle.getSide1().getActors());var foes=options.stream().filter(t->t instanceof ActiveBattlePokemon a&&a.isAlive()&&a.hasPokemon()&&expected.stream().anyMatch(p->p==a.getActor())&&!active.isAllied(t)&&t.getPNX()!=null).map(Targetable::getPNX).distinct().sorted().toList();
                                if(!foes.isEmpty()){pnx=foes.get(Math.floorMod(turn-1,foes.size()));allowed=true;}}
                        }else if(Set.of(MoveTarget.self,MoveTarget.allAdjacentFoes,MoveTarget.foeSide,MoveTarget.all).contains(target)){allowed=true;} // field/opening and known spread only
                        if(allowed){var response=new MoveActionResponse(move,pnx,null);if(response.isValid(active,moves,false)&&request(active,b,side,moves,forced)==req&&b.getTurn()==published&&fence.consume(req,turn)){try{cue(b,turn,move,mon.getHealth(),mon.getMaxHealth());}catch(RuntimeException|LinkageError ignored){}return response;}}
                    }
                }
            }
        }catch(RuntimeException|LinkageError denied){/* stock fallback */}
        finally{busy=false;}
        return stock.choose(active,b,side,moves,forced);
    }
    @Override public void onHealthChange(BattleHealthChangePacket packet){stock.onHealthChange(packet);}
    void close(){closed=true;fence.retire();battle=null;actor=null;}
}
