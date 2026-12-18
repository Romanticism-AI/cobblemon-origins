package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.ActiveBattlePokemon;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.entity.npc.NPCBattleActor;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;
import net.minecraft.class_3218;

/** Read-only probe for the private zero-player NPC fixture. Never writes choices, ticks, or events. */
final class NpcBattleProgress {
    private static final Pattern TOKEN=Pattern.compile("^\\|([a-zA-Z-]+)\\|?.*");
    static boolean checkpoint(int tick){return switch(tick){case 20,40,80,140,240,600,1200->true;default->false;};}
    record Wire(int frames,int start,int sideRequest1,int sideRequest2,int switches,int turns,int moves,
                int damage,int faint,int win,int errors,List<String> lastTokens) {}
    static Wire summarize(List<String> frames) {
        int start=0,r1=0,r2=0,s=0,t=0,m=0,d=0,f=0,w=0,e=0;
        var last=new ArrayList<String>();
        for(var frame:frames){
            var lines=frame.split("\n");
            var side=lines.length>1&&lines[0].equals("sideupdate")?lines[1]:"";
            for(var line:lines){
                var token=TOKEN.matcher(line);
                if(!token.matches())continue;
                var name=token.group(1);
                switch(name){
                    case "start" -> start++;
                    case "request" -> { if(side.equals("p1"))r1++;if(side.equals("p2"))r2++; }
                    case "switch" -> s++;
                    case "turn" -> t++;
                    case "move" -> m++;
                    case "-damage" -> d++;
                    case "faint" -> f++;
                    case "win" -> w++;
                    case "error" -> e++;
                    default -> {continue;}
                }
                if(last.size()==8)last.removeFirst();
                last.add(name);
            }
        }
        return new Wire(frames.size(),start,r1,r2,s,t,m,d,f,w,e,List.copyOf(last));
    }
    record Actions(int p1,int p2,List<String> lastActionKinds,List<String> errorCategories) {}
    static Actions actions(List<String> battleLog,List<String> incoming) {
        int a=0,b=0;
        var types=new ArrayList<String>();
        var errors=new ArrayList<String>();
        var action=Pattern.compile("^>p([12]) (move|switch|pass|team|default|[^ ]+)(?: .*|$)");
        for(var frame:battleLog)for(var line:frame.split("\n")){
            var m=action.matcher(line);
            if(m.matches()){
                if(m.group(1).equals("1"))a++;else b++;
                if(types.size()==8)types.removeFirst();
                types.add("p"+m.group(1)+":"+m.group(2).replaceAll("[^a-zA-Z0-9_-]","?"));
            }
        }
        for(var frame:incoming)for(var line:frame.split("\n")){
            if(!line.startsWith("|error|"))continue;
            if(errors.size()==8)errors.removeFirst();
            errors.add(line.equals("|error|[Invalid choice] Can't choose for Team Preview: You're not in a Team Preview phase")?
                "PREVIEW_NOT_ACTIVE":line.equals("|error|[Invalid choice] Can't do anything: It's not your turn")?
                "NOT_YOUR_TURN":line.startsWith("|error|[Invalid choice]")?"OTHER_INVALID_CHOICE":"OTHER_ERROR");
        }
        return new Actions(a,b,List.copyOf(types),List.copyOf(errors));
    }
    /** Refuse callback-only "victories": private engine proof requires stock choices and a true faint. */
    static boolean qualifiedStockEnd(Wire wire,Actions choices,int winnerHp,int defeatedHp) {
        return wire.start()==1 && wire.sideRequest1()>0 && wire.sideRequest2()>0 && wire.switches()>=2
            && wire.turns()>0 && wire.moves()>0 && wire.damage()>0 && wire.faint()==1 && wire.win()==1
            && wire.errors()<=2 && choices.errorCategories().size()==wire.errors()
            && choices.errorCategories().stream().allMatch("PREVIEW_NOT_ACTIVE"::equals)
            && choices.lastActionKinds().contains("p1:move") && choices.lastActionKinds().contains("p2:move")
            && winnerHp>0 && defeatedHp==0;
    }

    record Actor(String positionId,int npcAge,boolean npcAlive,boolean npcChunkAlreadyLoaded,
                 boolean npcRecognizesBattle,boolean originalOwnedByExactNpc,boolean effectOwnerIsExactNpc,
                 int livingActive,int nativePokemonEntities,int tickingPokemonAge,int frontBeamMode,
                 int sendOutCounter,boolean mustChoose,boolean requestPresent,boolean requestWait,
                 int requestUsableMoveCount,List<String> responses,List<Integer> rosterHp) {}
    record Point(int fixtureTick,boolean registered,boolean started,boolean ended,int battleTimeSeconds,
                 int appliedTurns,String dispatchStatus,int dispatchQueue,Wire show,Actions direction,Actor actor1,Actor actor2) {}

    static Point read(PokemonBattle battle,NPCBattleActor first,NPCBattleActor second,int tick) {
        // Deliberately do not call DispatchResult.canProceed(): some implementations
        // consume their delay or have stateful behavior. Only report its class.
        return new Point(tick,BattleRegistry.getBattle(battle.getBattleId())==battle,battle.getStarted(),
            battle.getEnded(),battle.getTime(),battle.getTurn(),battle.getDispatchResult().getClass().getName(),
            battle.getDispatches().size(),summarize(List.copyOf(battle.getShowdownMessages())),
            actions(List.copyOf(battle.getBattleLog()),List.copyOf(battle.getShowdownMessages())),
            readActor(first),readActor(second));
    }

    private static Actor readActor(NPCBattleActor actor){
        var npc=actor.getNpc();
        var mon=actor.getPokemonList().getFirst();
        var visible=mon.getEntity();
        boolean loaded=npc.method_37908() instanceof class_3218 world &&
            world.method_14178().method_21730(npc.method_31476().field_9181,npc.method_31476().field_9180)!=null;
        var request=actor.getRequest();
        int moveCount=-1;
        if(request!=null&&request.getActive()!=null){
            moveCount=0;
            for(var set:request.getActive()) if(set!=null && set.getMoves()!=null)
                moveCount+=(int)set.getMoves().stream().filter(m->!m.getDisabled()&&m.getPp()>0).count();
        }
        return new Actor(actor.getShowdownId(),npc.field_6012,npc.method_5805(),loaded,npc.isInBattle(),
            mon.getOriginalPokemon().getOwnerNPC()==npc,mon.getEffectedPokemon().getOwnerNPC()==npc,
            (int)actor.getActivePokemon().stream().filter(ActiveBattlePokemon::isAlive).count(),
            (int)actor.getPokemonList().stream().map(BattlePokemon::getEntity).filter(e->e!=null).count(),
            visible==null?-1:visible.field_6012,visible==null?-1:visible.getBeamMode(),
            actor.getStillSendingOutCount(),actor.getMustChoose(),request!=null,request!=null&&request.getWait(),moveCount,
            actor.getResponses().stream().map(r->r.getClass().getSimpleName()).toList(),
            actor.getPokemonList().stream().map(BattlePokemon::getHealth).toList());
    }
}
