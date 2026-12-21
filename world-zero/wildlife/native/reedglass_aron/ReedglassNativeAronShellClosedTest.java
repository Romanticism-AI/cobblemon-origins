package origins.reedglass.aron;
final class ReedglassNativeAronShellClosedTest {
    public static void main(String[] args){
        if(ReedglassNativeAronShell.arm(false,null,null,null,null,null)!=null
            ||ReedglassNativeAronShell.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("Missing host must never install callback bank");
        System.out.println("PASS native F033 shell remains closed without exact host");
    }
}
