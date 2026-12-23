package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleSide;
import com.cobblemon.mod.common.battles.actor.PlayerBattleActor;
import java.util.*;
import net.minecraft.*;

/** Native-only immutable original seat/battle cancellation. No admission,
 * durable retirement, saved absence or reward authority. Once the exact
 * original player session is interrupted it can never resume this battle. */
final class GuardianSelectedInterruption {
    private final class_3218 world;
    private final List<class_3222> players;
    private final List<class_3244> handlers;
    private final Thread nativeThread;
    private PokemonBattle battle;
    private BattleSide human,wild;
    private boolean interrupted,stopAttempted;
    private GuardianSelectedInterruption(class_3218 w,List<class_3222> p){
        world=w;players=List.copyOf(p);handlers=p.stream().map(a->a.field_13987).toList();nativeThread=Thread.currentThread();
    }
    static GuardianSelectedInterruption create(class_3218 w,List<class_3222> p){
        if(w==null||p==null||p.isEmpty()||p.size()>2||!w.method_8503().method_18854()||p.stream().anyMatch(a->a==null||a.field_13987==null)||p.stream().map(class_3222::method_5667).distinct().count()!=p.size())return null;
        var i=new GuardianSelectedInterruption(w,p);return i.originalsCurrent()?i:null;
    }
    private boolean nativeCurrent(){return Thread.currentThread()==nativeThread&&world.method_8503().method_18854();}
    boolean originalsCurrent(){
        if(interrupted||!nativeCurrent())return false;
        try{for(int n=0;n<players.size();n++){var a=players.get(n);if(a.field_13987!=handlers.get(n)||a.method_37908()!=world||a.method_31481()||!a.method_5805()||world.method_8503().method_3760().method_14602(a.method_5667())!=a)return false;}return true;}
        catch(RuntimeException|LinkageError refused){return false;}
    }
    boolean bind(PokemonBattle b,BattleSide h,BattleSide w){
        if(!originalsCurrent()||battle!=null||b==null||h==null||w==null||b.getSide1()!=h||b.getSide2()!=w||!b.isPvW()||b.getEnded()||BattleRegistry.getBattle(b.getBattleId())!=b||h.getActors().length!=players.size())return false;
        for(int n=0;n<players.size();n++)if(!(h.getActors()[n] instanceof PlayerBattleActor a)||a.getEntity()!=players.get(n)||!a.getUuid().equals(players.get(n).method_5667()))return false;
        battle=b;human=h;wild=w;return true;
    }
    /** Exact object only: a reconnected player or unrelated observer cannot
     * cancel this run, even with equal UUID. */
    boolean signal(class_3222 actor){if(!nativeCurrent()||interrupted||players.stream().noneMatch(a->a==actor))return false;interrupted=true;return true;}
    boolean observe(){if(!nativeCurrent())return false;if(!interrupted&&!originalsCurrent())interrupted=true;return interrupted;}
    boolean interrupt(){if(!nativeCurrent())return false;interrupted=true;return true;}
    /** Caller closes its reward/HP observers before calling stop. This is the
     * stock stop path once, and only on the retained exact registry battle. */
    boolean stop(){
        if(!nativeCurrent()||!interrupted||stopAttempted||battle==null)return false;
        stopAttempted=true;
        try{if(battle.getEnded()||BattleRegistry.getBattle(battle.getBattleId())!=battle||battle.getSide1()!=human||battle.getSide2()!=wild||!battle.isPvW())return false;battle.stop();return true;}
        catch(RuntimeException|LinkageError refused){return false;}
    }
}
