package origins.snowcap.snom;

final class SnowcapNativeSnomRestClosedTest {
    public static void main(String[] args){
        if(SnowcapNativeSnomRest.arm(false,null,null,null,null,null)!=null
            ||SnowcapNativeSnomRest.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("no native private deployment or approach is approved");
        System.out.println("Snowcap typed rest OFF/refuses absent exact native private encounter");
    }
}
