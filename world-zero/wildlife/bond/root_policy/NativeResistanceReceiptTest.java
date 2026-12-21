package origins.partybond.root;
public final class NativeResistanceReceiptTest{
    public static void main(String[] ignored){
        if(!NativeResistanceReceipt.matchesValues(40,0,40,0)||!NativeResistanceReceipt.matchesValues(60,0,60,0)
            ||NativeResistanceReceipt.matchesValues(0,40,40,0)||NativeResistanceReceipt.matchesValues(39,0,40,0)||NativeResistanceReceipt.confirmed(false,null,40,0))
            throw new AssertionError();
        try{NativeResistanceReceipt.confirmed(true,null,40,0);throw new AssertionError();}catch(IllegalStateException expected){}
        System.out.println("PASS Resistance receipt duration/amplifier order, exact readback and ambiguous acceptance retirement");
    }
}
