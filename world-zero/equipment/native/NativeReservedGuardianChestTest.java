package origins.equipment;
import java.util.UUID;
public final class NativeReservedGuardianChestTest {
    private static void require(boolean yes){if(!yes)throw new AssertionError();}
    public static void main(String[] ignored){
        require(NativeReservedGuardianChest.candidateOnly(true,null,null).exact(null,null,1)==null);
        require(NativeReservedGuardianChest.permitsReservedSeat(0));
        for(int role=1;role<=6;role++)require(!NativeReservedGuardianChest.permitsReservedSeat(role));
        var t=new NativeReservedGuardianChest.Title(UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),2,"a".repeat(64));
        String item="origins_signature:f033/riveted_oreguard",finger="a".repeat(64);
        require(NativeReservedGuardianChest.exactChest(t,38,2,item,"chest","F033","cobblemon:aron",2,finger));
        require(!NativeReservedGuardianChest.exactChest(t,0,2,item,"chest","F033","cobblemon:aron",2,finger));
        require(!NativeReservedGuardianChest.exactChest(t,36,2,item,"chest","F033","cobblemon:aron",2,finger));
        require(!NativeReservedGuardianChest.exactChest(t,38,1,item,"chest","F033","cobblemon:aron",2,finger));
        require(!NativeReservedGuardianChest.exactChest(t,38,2,item,"chest","F033","cobblemon:aron",2,"b".repeat(64)));
        require(!NativeReservedGuardianChest.exactChest(t,38,2,item,"chest","F033","cobblemon:aron",1,finger));
        System.out.println("PASS typed Aron reserved noncanonical scope, true chest/epoch/fingerprint binding, closed host");
    }
}
