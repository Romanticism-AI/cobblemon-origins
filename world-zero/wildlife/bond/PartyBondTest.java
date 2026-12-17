package origins.partybond;

import java.util.UUID;

final class PartyBondTest {
    private static final UUID A=new UUID(0,1), B=new UUID(0,2), P=new UUID(0,3), Q=new UUID(0,4);
    private static void expect(UUID expected, UUID existing, boolean request, PidgeyPartyBond.Lead lead) {
        if (!java.util.Objects.equals(expected,PidgeyPartyBond.binding(A,existing,request,lead)))
            throw new AssertionError("wrong party binding decision");
    }
    public static void main(String[] args) {
        var lead=new PidgeyPartyBond.Lead(A,A,P,"cobblemon:pidgey");
        expect(null,null,false,lead);
        expect(P,null,true,lead);
        expect(P,P,false,lead);
        expect(null,P,false,null);
        expect(null,null,true,new PidgeyPartyBond.Lead(B,A,P,"cobblemon:pidgey"));
        expect(null,null,true,new PidgeyPartyBond.Lead(A,null,P,"cobblemon:pidgey"));
        expect(null,null,true,new PidgeyPartyBond.Lead(A,B,P,"cobblemon:pidgey"));
        expect(null,null,true,new PidgeyPartyBond.Lead(A,A,P,"cobblemon:pidgeotto"));
        expect(null,null,true,new PidgeyPartyBond.Lead(A,A,P,"foreign:pidgey"));
        expect(null,P,true,new PidgeyPartyBond.Lead(A,A,Q,"cobblemon:pidgey"));
        System.out.println("10 deterministic party binding checks passed; no native client or combat.");
    }
}
