package origins.rushwater.pursuit;

final class RushwaterNativePursuitClosedTest {
    public static void main(String[] args){
        if(RushwaterNativePursuit.arm(false,null,null,null,null,null)!=null
            ||RushwaterNativePursuit.arm(true,null,null,null,null,null)!=null
            ||RushwaterNativePursuit.armCurrent(true,null,null,null,null,null,null)!=null
            ||((RushwaterNativePursuit.PrivateEncounter)(a,b,c,d,e)->null).approvedCurrentMap(null,null,null,null,null,null,0))
            throw new AssertionError("missing native authority should never arm");
        if(!RushwaterNativePursuit.profile(2,1)||!RushwaterNativePursuit.profile(2,10)||RushwaterNativePursuit.profile(2,0)
            ||RushwaterNativePursuit.profile(2,11)||RushwaterNativePursuit.profile(3,4))throw new AssertionError("current issued realm/level mismatch");
        if(RushwaterNativePursuit.armCommercial(true,null,null,null,null,null,null)!=null
            ||((RushwaterNativePursuit.PrivateEncounter)(a,b,c,d,e)->null).approvedCommercialMap(null,null,null,null,null,null,0))
            throw new AssertionError("missing V5 native independent authority");
        System.out.println("Rushwater typed pursuit OFF/missing independent managed encounter refused");
    }
}
