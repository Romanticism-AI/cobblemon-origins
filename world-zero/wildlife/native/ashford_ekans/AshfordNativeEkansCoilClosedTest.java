package origins.ashford.ekans;
public final class AshfordNativeEkansCoilClosedTest {
    public static void main(String[] args){
        if(AshfordNativeEkansCoil.arm(false,null,null,null,null,null)!=null||AshfordNativeEkansCoil.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("unreviewed native scope");
        System.out.println("F070 coil closed without exact private reviewed host");
    }
}
