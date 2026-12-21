package origins.partybond.root;
public final class NativeDamageReadbackTest{
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored){
        ok(NativeDamageReadback.bounded(20,4,20,0,4)&&NativeDamageReadback.bounded(20,4,19.2f,0,4.8f));
        ok(!NativeDamageReadback.bounded(20,4,16,0,4.8f)); // HP alone wrongly passes
        ok(!NativeDamageReadback.bounded(20,4,19,0,4)); // unmitigated combined loss
        ok(NativeDamageReadback.bounded(20,0,20,0,0)&&!NativeDamageReadback.bounded(20,0,19,0,0));
        ok(!NativeDamageReadback.bounded(20,0,20,1,1)&&!NativeDamageReadback.bounded(20,0,21,0,1)
            &&!NativeDamageReadback.bounded(Float.NaN,0,20,0,1));
        System.out.println("PASS native reduced operand HP+absorption conservation, unmitigated mixed-loss refusal");
    }
}
