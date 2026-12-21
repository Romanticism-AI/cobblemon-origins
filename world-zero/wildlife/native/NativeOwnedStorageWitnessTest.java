package origins.nativeproof;
import com.cobblemon.mod.common.api.storage.PokemonStoreManager;
import com.cobblemon.mod.common.api.storage.party.PartyPosition;
import com.cobblemon.mod.common.api.storage.pc.PCPosition;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;

public final class NativeOwnedStorageWitnessTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    record Row(UUID id,boolean valid){}
    public static void main(String[] args)throws Exception{
        var s=new Object();var other=new Object();
        var pp=new PartyPosition(2);
        need(NativeOwnedStorageWitness.coordinateSame(s,pp,s,new PartyPosition(2)));
        need(!NativeOwnedStorageWitness.coordinateSame(s,pp,s,new PartyPosition(3)));
        need(!NativeOwnedStorageWitness.coordinateSame(s,pp,other,new PartyPosition(2)));
        need(!NativeOwnedStorageWitness.coordinateSame(s,pp,s,new PCPosition(0,2)));
        need(NativeOwnedStorageWitness.coordinateSame(s,new PCPosition(3,2),s,new PCPosition(3,2)));
        need(!NativeOwnedStorageWitness.coordinateSame(s,new PCPosition(3,2),s,new PCPosition(4,2)));
        need(!NativeOwnedStorageWitness.coordinateSame(null,pp,null,pp));
        need(!NativeOwnedStorageWitness.coordinateSame(s,null,s,null));
        var mon=new UUID(1,1);var different=new UUID(1,2);var owner=new UUID(1,3);
        var valid=new Row(mon,true);var copy=new Row(mon,true);var invalid=new Row(mon,false);var unrelated=new Row(different,false);
        need(NativeOwnedStorageWitness.unique(List.of(unrelated,valid),Row::id,mon,Row::valid)==valid);
        need(NativeOwnedStorageWitness.unique(List.of(valid,copy),Row::id,mon,Row::valid)==null);
        need(NativeOwnedStorageWitness.unique(List.of(invalid,valid),Row::id,mon,Row::valid)==null);
        need(NativeOwnedStorageWitness.unique(List.of(valid,invalid),Row::id,mon,Row::valid)==null);
        need(NativeOwnedStorageWitness.unique(List.of(unrelated),Row::id,mon,Row::valid)==null);
        need(NativeOwnedStorageWitness.unique(List.of(invalid),Row::id,mon,Row::valid)==null);
        need(NativeOwnedStorageWitness.unique(Arrays.asList(valid,null),Row::id,mon,Row::valid)==null);
        need(NativeOwnedStorageWitness.backupClear(List.of(unrelated),Row::id,mon));
        need(!NativeOwnedStorageWitness.backupClear(List.of(unrelated,copy),Row::id,mon));
        need(!NativeOwnedStorageWitness.backupClear(Arrays.asList(unrelated,null),Row::id,mon));
        need(!NativeOwnedStorageWitness.sameOwned(s,s));
        need(!NativeOwnedStorageWitness.sameOwned(null,null));
        need(NativeOwnedStorageWitness.unique(List.of(new Row(null,true),valid),Row::id,mon,Row::valid)==null);
        need(!NativeOwnedStorageWitness.backupClear(List.of(new Row(null,true)),Row::id,mon));
        need(NativeOwnedStorageWitness.cached(new PokemonStoreManager(),owner)==null);
        need(NativeOwnedStorageWitness.inspectOwned(new PokemonStoreManager(),null,null,owner,mon,"cobblemon:bergmite").isEmpty());
        need(NativeOwnedStorageWitness.inspectOwned(null,null,null,owner,mon,"cobblemon:bergmite").isEmpty());
        System.out.println(n+" exact native position classes, cache-missing, backup/duplicate and closed reader controls passed");
    }
}
