package origins.whiteout.snorunt;

public final class WhiteoutNativeSnoruntFrostClosedTest {
    public static void main(String[] args){
        if(WhiteoutNativeSnoruntFrost.arm(false,null,null,null,null,null)!=null
          ||WhiteoutNativeSnoruntFrost.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("unreviewed scope admitted");
        System.out.println("Closed F024 native arming refuses missing host and OFF request; no boot");
    }
}
