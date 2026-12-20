"""Run the real GuardianEvidence dispatcher against offline ABI fixtures (no game)."""
from argparse import ArgumentParser
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

SOURCES = {
'net.minecraft.class_3222': '''
public final class class_3222 {
    public final java.util.UUID id;
    public class_8609 field_13987;
    private final Object world;
    public class_3222(java.util.UUID id,Object world){
        this.id=id;this.world=world;field_13987=new class_8609(this);
    }
    public java.util.UUID method_5667(){return id;}
    public Object method_37908(){return world;}
}''',
'net.minecraft.class_8609': '''
public final class class_8609 {
    private final Channel field_45013=new Channel();
    private final class_3222 player;
    public class_8609(class_3222 player){this.player=player;}
    public class_3222 method_32311(){return player;}
    public static final class Channel {public boolean method_10758(){return true;}}
}''',
'com.cobblemon.mod.common.api.reactive.ObservableSubscription': '''
public record ObservableSubscription(java.util.function.Consumer<Object> accept) {}
''',
'com.cobblemon.mod.common.api.events.CobblemonEvents': '''
import java.util.*;
import java.util.function.Consumer;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
public final class CobblemonEvents {
    public static final Signal BATTLE_STARTED_POST=new Signal(),BATTLE_ENDED=new Signal(),BATTLE_VICTORY=new Signal();
    public static final class Signal {
        private final Set<ObservableSubscription> listeners=new HashSet<>();
        public ObservableSubscription subscribe(Consumer<Object> consumer){
            var token=new ObservableSubscription(consumer);listeners.add(token);return token;
        }
        public void unsubscribe(ObservableSubscription token){listeners.remove(token);}
        public void emit(Object event){for(var t:List.copyOf(listeners))t.accept().accept(event);}
    }
}''',
'com.cobblemon.mod.common.battles.BattleRegistry': '''
import java.util.*;
public final class BattleRegistry {
    public static final Map<UUID,Object> LIVE=new HashMap<>();
    public static Object getBattle(UUID id){return LIVE.get(id);}
}
''',
'com.cobblemon.mod.common.api.events.battles.BattleStartedEvent': '''
public final class BattleStartedEvent {
    public static final class Post {
        private final Object b;
        public Post(Object b){this.b=b;}
        public Object getBattle(){return b;}
    }
}''',
'com.cobblemon.mod.common.api.events.battles.BattleEndedEvent': '''
public record BattleEndedEvent(Object battle,Result result) {
    public enum Result {VICTORY,DEFEAT}
    public Object getBattle(){return battle;}
    public Result getResult(){return result;}
    public boolean isPvW(){return true;}
    public boolean getWasVictory(){return result==Result.VICTORY;}
    public boolean getWasCapture(){return false;}
    public boolean getWasForfeit(){return false;}
    public boolean getWasFled(){return false;}
    public boolean getWasStopped(){return false;}
    public Object getForfeitedBy(){return null;}
}''',
'com.cobblemon.mod.common.api.events.battles.BattleVictoryEvent': '''
import java.util.*;
public record BattleVictoryEvent(Object battle,List<Object> winners,List<Object> losers,boolean capture) {
    public Object getBattle(){return battle;}
    public List<Object> getWinners(){return winners;}
    public List<Object> getLosers(){return losers;}
    public boolean getWasWildCapture(){return capture;}
}''',
'com.cobblemon.mod.common.battles.actor.PlayerBattleActor': '''
import java.util.*;
import net.minecraft.class_3222;
public final class PlayerBattleActor {
    public class_3222 player;
    public Object faced;
    public PlayerBattleActor(class_3222 player,Object faced){this.player=player;this.faced=faced;}
    public class_3222 getEntity(){return player;}
    public UUID getUuid(){return player.id;}
    public List<Mon> getPokemonList(){return List.of(new Mon(faced));}
    public record Mon(Object faced){public Set<Object> getFacedOpponents(){return Set.of(faced);}}
}''',
'com.cobblemon.mod.common.battles.actor.PokemonBattleActor': '''
import java.util.*;
public final class PokemonBattleActor {
    public final Original original;
    public final Entity entity;
    public final Mon mon;
    public PokemonBattleActor(Object world,UUID guardian,UUID pokemon){
        original=new Original(pokemon);entity=new Entity(world,guardian,original);mon=new Mon(original);
    }
    public Entity getEntity(){return entity;}
    public Mon getPokemon(){return mon;}
    public enum Trainer {NONE}
    public record Original(UUID id) {
        public UUID getUuid(){return id;}
        public Object getOwnerUUID(){return null;}
        public Trainer getOriginalTrainerType(){return Trainer.NONE;}
    }
    public record Entity(Object world,UUID id,Original original) {
        public Object method_37908(){return world;}
        public UUID method_5667(){return id;}
        public Original getPokemon(){return original;}
        public boolean isUncatchable(){return true;}
        public boolean isBattleClone(){return false;}
    }
    public static final class Mon {
        private final Original original;
        public int hp;
        Mon(Original original){this.original=original;}
        public Original getOriginalPokemon(){return original;}
        public int getHealth(){return hp;}
        public Integer getFaintedAt(){return hp==0?3:null;}
    }
}''',
'origins.nativeproof.GuardianTerminalEventTest': '''
import static com.cobblemon.mod.common.api.events.CobblemonEvents.*;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.actor.*;
import java.time.*;
import java.util.*;
import net.minecraft.class_3222;
import net.minecraft.class_8609;

public final class GuardianTerminalEventTest {
    static void check(boolean yes,String label){if(!yes)throw new AssertionError(label);}
    static UUID id(int i){return new UUID(0,i);}
    public static final class World {
        public long tick=12_000_000_123L;
        public long method_8510(){return tick;}
    }
    static final class Host implements GuardianEvidence.Authority {
        Instant now=Instant.ofEpochSecond(200);
        final World world=new World();
        final GuardianEvidence.Binding binding;
        Host(){this(false);}
        Host(boolean solo){
            binding=new GuardianEvidence.Binding("11111111111111111111111111111111","minecraft:overworld",
                id(11),id(12),solo?Set.of(id(1)):Set.of(id(1),id(2)),now.plusSeconds(20));
        }
        final PokemonBattleActor wild=new PokemonBattleActor(world,id(11),id(12));
        final PlayerBattleActor a=new PlayerBattleActor(new class_3222(id(1),world),wild.mon);
        final PlayerBattleActor b=new PlayerBattleActor(new class_3222(id(2),world),wild.mon);
        final List<GuardianEvidence.Proof> proofs=new ArrayList<>();
        boolean revoked;
        public Instant now(){return now;}
        public boolean serverThread(){return true;}
        public Optional<GuardianEvidence.Binding> lookup(UUID e,UUID p){
            return !revoked && e.equals(binding.guardian()) && p.equals(binding.pokemon())? Optional.of(binding):Optional.empty();
        }
        public Optional<GuardianEvidence.Binding> lookupAtStart(GuardianEvidence.NativeStart start){
            return start.matches(wild.entity,world) && start.participants().equals(binding.enrolled())
                ?lookup(start.guardian(),start.pokemon()):Optional.empty();
        }
        public boolean eligible(GuardianEvidence.Binding r,UUID p){return !revoked && r.enrolled().contains(p);}
        public void submit(GuardianEvidence.Binding r,GuardianEvidence.Proof p){proofs.add(p);}
    }
    public static final class Battle {
        final Host h;
        final UUID id=id(31);
        boolean ended,shrink;
        int reads;
        Battle(Host h){this.h=h;}
        public UUID getBattleId(){return id;}
        public boolean getEnded(){return ended;}
        public boolean isPvW(){return true;}
        public List<Object> getActors(){return h.binding.enrolled().size()==1?List.of(h.a,h.wild):List.of(h.a,h.b,h.wild);}
        public List<Object> getWinners(){return (h.binding.enrolled().size()==1||shrink && ++reads>1)?List.of(h.a):List.of(h.a,h.b);}
        public List<Object> getLosers(){return List.of(h.wild);}
        void start(){BattleRegistry.LIVE.put(id,this);BATTLE_STARTED_POST.emit(new BattleStartedEvent.Post(this));}
        void end(BattleEndedEvent.Result r){ended=true;BATTLE_ENDED.emit(new BattleEndedEvent(this,r));}
        void close(){BattleRegistry.LIVE.remove(id);}
        void win(){win(false);}
        void win(boolean capture){BATTLE_VICTORY.emit(new BattleVictoryEvent(this,getWinners(),getLosers(),capture));}
    }
    interface Case {void at(Host h,Battle b);}
    static void run(Case verify)throws Exception {
        var h=new Host();
        try(var relay=GuardianEvidence.openPrivate(h,GuardianTerminalEventTest.class.getClassLoader())){
            if(relay==null)throw new AssertionError();
            verify.at(h,new Battle(h));
        } finally {BattleRegistry.LIVE.clear();}
    }
    static void runObservation(int mode)throws Exception{
        var h=new Host(mode==6);
        var b=new Battle(h);
        var values=new ArrayList<GuardianEvidence.NativeVictoryObservation>();
        try(var relay=GuardianEvidence.openPrivateObservation(h,GuardianTerminalEventTest.class.getClassLoader(),values::add)){
            check(relay!=null,"Observer fixture attached");
            if(mode==5)h.b.faced=new Object();
            b.start();
            b.end(BattleEndedEvent.Result.VICTORY);
            b.win();
            check(values.isEmpty(),"Only authentic post-close winner may emit");
            b.close();
            if(mode==1)h.b.player.field_13987=new class_8609(h.b.player);
            if(mode==2)h.revoked=true;
            if(mode==3)h.world.tick=-1;
            b.win(mode==4);
            b.win();
            check(h.proofs.isEmpty(),"Read-only observer must not submit legacy proof");
            check(values.size()==(mode==0||mode==6?1:0),"Exact native winner and same party: "+mode);
            if(mode==0||mode==6){
                var e=values.getFirst();
                check(e.binding().equals(h.binding)&&e.proof().participants().equals(h.binding.enrolled())
                    &&e.world()==h.world&&e.worldTick()==h.world.tick&&e.battle().equals(b.getBattleId()),
                    "Exact original world, saved clock, battle and authority");
                var a=e.seats().get(h.a.player.id);
                check(a.nativePlayer()==h.a.player&&a.listener()==h.a.player.field_13987,
                    "Original first owner's native references");
                if(mode==0){
                    var c=e.seats().get(h.b.player.id);
                    check(c.nativePlayer()==h.b.player&&c.listener()==h.b.player.field_13987
                        &&a.connection()!=c.connection(),"Original second owner's unique connection");
                }
            }
        } finally {BattleRegistry.LIVE.clear();}
    }
    public static void main(String[] ignored)throws Exception {
        run((h,b)->{
            b.start();b.end(BattleEndedEvent.Result.VICTORY);
            check(h.proofs.isEmpty(),"BATTLE_ENDED alone minted a receipt before showdown attestation");
            b.win();check(h.proofs.isEmpty(),"Victory before registry close");
            b.close();
            var rival=new Battle(h);
            rival.win();check(h.proofs.isEmpty(),"Same UUID on another battle cannot claim");
            b.win();b.win();
            check(h.proofs.size()==1,"Correct native completion must grant once");
            var p=h.proofs.getFirst();
            check(p.participants().equals(h.binding.enrolled()) && p.observedAt().equals(h.now),
                "Original participant identity and terminal timestamp preserved");
        });
        run((h,b)->{
            b.start();b.shrink=true;b.end(BattleEndedEvent.Result.VICTORY);b.close();b.win();
            check(h.proofs.isEmpty(),"Second native winners list dropped a participant");
        });
        run((h,b)->{
            b.start();b.end(BattleEndedEvent.Result.DEFEAT);b.close();b.win();
            check(h.proofs.isEmpty(),"Defeat did not qualify");
        });
        run((h,b)->{
            h.wild.mon.hp=1;b.start();b.end(BattleEndedEvent.Result.VICTORY);b.close();b.win();
            check(h.proofs.isEmpty(),"Healthy original guardian cannot qualify");
        });
        run((h,b)->{
            b.start();b.end(BattleEndedEvent.Result.VICTORY);b.close();b.win(true);b.win();
            check(h.proofs.isEmpty(),"Capture outcome cannot qualify or be retried");
        });
        run((h,b)->{
            b.start();b.end(BattleEndedEvent.Result.VICTORY);b.close();
            h.b.player.field_13987=new class_8609(h.b.player);b.win();
            check(h.proofs.isEmpty(),"Replaced listener on same player");
        });
        run((h,b)->{
            b.start();b.end(BattleEndedEvent.Result.VICTORY);b.close();
            h.revoked=true;b.win();
            check(h.proofs.isEmpty(),"Revoked frozen party authority");
        });
        run((h,b)->{
            b.start();b.end(BattleEndedEvent.Result.VICTORY);b.close();
            h.now=h.now.plusSeconds(2);b.win();
            check(h.proofs.isEmpty(),"No deferred or stale post-close victory");
        });
        run((h,b)->{
            b.start();b.end(BattleEndedEvent.Result.VICTORY);b.close();
            BATTLE_VICTORY.emit(new BattleVictoryEvent(b,List.of(h.a),b.getLosers(),false));b.win();
            check(h.proofs.isEmpty(),"Different actor roster cannot be repaired by a retry");
        });
        for(int i=0;i<7;i++)runObservation(i);
        System.out.println("Seven closed same-session observation cases passed without submitting legacy proof.");
        System.out.println("Nine real dispatcher cases passed with isolated ABI fixtures. No game.");
    }
}'''
}


def check(implementation,java):
    with TemporaryDirectory(prefix='origins-native-terminal-offline-') as d:
        root=Path(d)
        sources=[]
        for name,body in SOURCES.items():
            path=root/(name.replace('.','/')+'.java')
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text('package '+name.rsplit('.',1)[0]+';\n'+body)
            sources.append(str(path))
        out=root/'compiled'
        out.mkdir()
        source=root/'GuardianEvidence.java'
        source.write_bytes(implementation.read_bytes())
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-Werror','-Xlint:all',
                        '-source','21','-target','21','-d',str(out),str(source),*sources],
                       check=True,timeout=30)
        subprocess.run([java,'-cp',str(out),'origins.nativeproof.GuardianTerminalEventTest'],
                       check=True,timeout=20)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--implementation',type=Path,default=Path(__file__).with_name('GuardianEvidence.java'))
    p.add_argument('--java',default='java')
    a=p.parse_args()
    check(a.implementation,a.java)
