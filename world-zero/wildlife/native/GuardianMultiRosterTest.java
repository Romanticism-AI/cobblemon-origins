package origins.nativeproof;

import java.util.*;

final class GuardianMultiRosterTest {
    public static void main(String[] args){
        var a=UUID.randomUUID();var b=UUID.randomUUID();var c=UUID.randomUUID();var d=UUID.randomUUID();
        if(!GuardianMultiRoster.unique(List.of(a,b,c,d))
            ||GuardianMultiRoster.unique(List.of(a,b,c,c))
            ||GuardianMultiRoster.unique(List.of(a,b,c))
            ||GuardianMultiRoster.unique(Arrays.asList(a,b,c,null))
            ||GuardianMultiRoster.unique(List.of(a,b,c,d,UUID.randomUUID())))
            throw new AssertionError("Four exact distinct actor/specimen identities required");
        System.out.println("PASS: symmetric roster explicit four distinct UUIDs; duplicate/missing/extra refusal");
    }
}
