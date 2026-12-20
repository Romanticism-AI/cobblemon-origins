package origins.rushwater.pursuit;

final class RushwaterNativePursuitClosedTest {
    public static void main(String[] args){
        if(RushwaterNativePursuit.arm(false,null,null,null,null,null)!=null
            ||RushwaterNativePursuit.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("missing native authority should never arm");
        System.out.println("Rushwater typed pursuit OFF/missing independent managed encounter refused");
    }
}
