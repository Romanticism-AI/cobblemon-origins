package origins.nativeproof;

import java.time.Instant;
import java.util.*;

/** Tests the same pure opponent decision required immediately before native handoff. */
public final class GuardianTerminalOpponentTest {
    private static final UUID ENTITY=new UUID(0,1), MON=new UUID(0,2), OWNER=new UUID(0,3);
    private static final Instant T=Instant.ofEpochSecond(100);
    public enum Kind { NONE, PLAYER }
    public static final class Original {
        UUID id=MON,owner;
        boolean clone;
        Kind kind=Kind.NONE;
        Object originalTrainer;
        final Store store=new Store();
        public UUID getUuid(){return id;}
        public UUID getOwnerUUID(){return owner;}
        public boolean isBattleClone(){return clone;}
        public Kind getOriginalTrainerType(){return kind;}
        public Object getOriginalTrainer(){return originalTrainer;}
        public Store getStoreCoordinates(){return store;}
    }
    public static final class Store {
        Object attached;
        public Object get(){return attached;}
    }
    public static final class BattleMon {
        Original original;
        int health;
        Integer fainted=17;
        BattleMon(Original original){this.original=original;}
        public Original getOriginalPokemon(){return original;}
        public int getHealth(){return health;}
        public Integer getFaintedAt(){return fainted;}
    }
    public static final class Opponent {
        BattleMon mon;
        Opponent(BattleMon value){mon=value;}
        public BattleMon getPokemon(){return mon;}
    }
    private static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    public static void main(String[] ignored)throws Exception{
        var original=new Original();
        var mon=new BattleMon(original);
        var opponent=new Opponent(mon);
        var match=new GuardianEvidence.Active(
            new GuardianEvidence.Binding("0".repeat(32),"minecraft:overworld",ENTITY,MON,Set.of(OWNER),T.plusSeconds(30)),
            Map.of(),new GuardianEvidence.BattleIdentity(new Object(),opponent,mon,original));
        var proof=new GuardianEvidence.Proof("cobblemon:"+new UUID(0,4),match.run().encounterId(),OWNER,"guardian",
            "native-victory",T,ENTITY,Set.of(OWNER));
        var end=new GuardianEvidence.Terminal(match,proof,17);
        check(GuardianEvidence.sameDefeat(end,opponent),"same original faint permitted");
        check(!GuardianEvidence.sameDefeat(end,new Opponent(mon)),"changed wild actor");
        mon.health=1;
        check(!GuardianEvidence.sameDefeat(end,opponent),"revived after END");
        mon.health=0;mon.fainted=null;
        check(!GuardianEvidence.sameDefeat(end,opponent),"lost faint stamp");
        mon.fainted=18;
        check(!GuardianEvidence.sameDefeat(end,opponent),"different faint tick");
        mon.fainted=17;opponent.mon=new BattleMon(original);
        check(!GuardianEvidence.sameDefeat(end,opponent),"swapped battle Pokemon with same original UUID");
        opponent.mon=mon;mon.original=new Original();
        check(!GuardianEvidence.sameDefeat(end,opponent),"swapped original object with same UUID");
        mon.original=original;original.id=OWNER;
        check(!GuardianEvidence.sameDefeat(end,opponent),"rewritten original UUID");
        original.id=MON;original.owner=OWNER;
        check(!GuardianEvidence.sameDefeat(end,opponent),"new owner");
        original.owner=null;original.originalTrainer=new Object();
        check(!GuardianEvidence.sameDefeat(end,opponent),"new trainer handle");
        original.originalTrainer=null;original.kind=Kind.PLAYER;
        check(!GuardianEvidence.sameDefeat(end,opponent),"wrong trainer type");
        original.kind=Kind.NONE;original.store.attached=new Object();
        check(!GuardianEvidence.sameDefeat(end,opponent),"transferred into storage");
        original.store.attached=null;original.clone=true;
        check(!GuardianEvidence.sameDefeat(end,opponent),"clone flag appeared");
        System.out.println("Original faint accepted; twelve post-END opponent changes refuse in current GuardianEvidence.");
    }
}
