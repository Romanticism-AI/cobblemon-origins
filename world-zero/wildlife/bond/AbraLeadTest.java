package origins.partybond;

import java.util.Objects;
import java.util.UUID;

final class AbraLeadTest {
    private static final UUID PLAYER=new UUID(0,11), OTHER=new UUID(0,12), ABRA=new UUID(0,13);

    private static void expect(UUID id,PidgeyPartyBond.Lead lead) {
        if (!Objects.equals(id,PidgeyPartyBond.observeAbra(PLAYER,lead)))
            throw new AssertionError("incorrect exact Abra owner observation");
    }

    public static void main(String[] args) {
        expect(ABRA,new PidgeyPartyBond.Lead(PLAYER,PLAYER,ABRA,"cobblemon:abra"));
        expect(null,null);
        expect(null,new PidgeyPartyBond.Lead(OTHER,PLAYER,ABRA,"cobblemon:abra"));
        expect(null,new PidgeyPartyBond.Lead(PLAYER,OTHER,ABRA,"cobblemon:abra"));
        expect(null,new PidgeyPartyBond.Lead(PLAYER,null,ABRA,"cobblemon:abra"));
        expect(null,new PidgeyPartyBond.Lead(PLAYER,PLAYER,null,"cobblemon:abra"));
        expect(null,new PidgeyPartyBond.Lead(PLAYER,PLAYER,ABRA,"cobblemon:kadabra"));
        expect(null,new PidgeyPartyBond.Lead(PLAYER,PLAYER,ABRA,"other:abra"));
        if (PidgeyPartyBond.binding(PLAYER,null,true,new PidgeyPartyBond.Lead(PLAYER,PLAYER,ABRA,"cobblemon:abra"))!=null)
            throw new AssertionError("Abra must not enter the Pidgey path");
        System.out.println("Nine exact native Abra lead decisions verified offline; no affinity or ring grant.");
    }
}
