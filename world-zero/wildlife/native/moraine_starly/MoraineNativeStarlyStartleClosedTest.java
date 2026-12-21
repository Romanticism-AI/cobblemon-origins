package origins.moraine.starly;
public final class MoraineNativeStarlyStartleClosedTest {
    public static void main(String[] args){
        if(MoraineNativeStarlyStartle.arm(false,null,null,null,null,null)!=null
            ||MoraineNativeStarlyStartle.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("unreviewed native Starly scope");
        System.out.println("F027 Starly remains closed without exact independent native host");
    }
}
