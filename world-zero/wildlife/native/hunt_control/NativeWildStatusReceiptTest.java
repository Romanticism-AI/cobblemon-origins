package origins.hunt.control;
final class NativeWildStatusReceiptTest {
    private static void need(boolean value){if(!value)throw new AssertionError("exact status receipt");}
    public static void main(String[] args){
        for(int ticks:new int[]{24,26,30,40,60,80,100}){
            need(NativeWildStatusReceipt.values(ticks,0,ticks,0));
            need(!NativeWildStatusReceipt.values(0,ticks,ticks,0)); // prior reversed readback
            need(!NativeWildStatusReceipt.values(ticks-1,0,ticks,0));
            need(!NativeWildStatusReceipt.values(ticks,1,ticks,0));
        }
        need(!NativeWildStatusReceipt.exact(false,null,null,30,0));
        need(!NativeWildStatusReceipt.exact(true,null,null,30,0));
        System.out.println("Native wildlife status duration/amplifier exact numeric and absent-receipt regressions passed.");
    }
}
