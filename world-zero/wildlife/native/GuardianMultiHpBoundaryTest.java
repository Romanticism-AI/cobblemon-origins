package origins.nativeproof;

final class GuardianMultiHpBoundaryTest {
    public static void main(String[] args){
        Object target=new Object(),unrelated=new Object();
        var writes=new GuardianMultiHpBoundary.WriteFence(target);
        if(writes.exactlyOne()||writes.observe(unrelated)||writes.exactlyOne())throw new AssertionError("foreign mutation");
        if(!writes.observe(target)||!writes.exactlyOne())throw new AssertionError("first mutation");
        if(writes.observe(target)||writes.exactlyOne())throw new AssertionError("duplicate mutation");
        System.out.println("PASS: scoped setter identity, foreign and duplicate mutation refusal");
    }
}
