package origins.frostpine.defense;

final class FrostpineNativeWarningClosedTest {
    public static void main(String[] args){
        if(FrostpineNativeWarning.arm(false,null,null,null,null,null)!=null
            ||FrostpineNativeWarning.arm(true,null,null,null,null,null)!=null
            ||FrostpineNativeWarning.armCurrent(true,null,null,null,null,null,null)!=null
            ||((FrostpineNativeWarning.PrivateHost)(a,b,c,d,e)->null).approvedCurrentMap(null,null,null,null,null,null,0))
            throw new AssertionError("missing native scope should never arm");
        if(!FrostpineNativeWarning.profile(1,1)||!FrostpineNativeWarning.profile(1,10)||FrostpineNativeWarning.profile(1,0)
            ||FrostpineNativeWarning.profile(1,11)||FrostpineNativeWarning.profile(2,4))throw new AssertionError("current issued realm/level mismatch");
        if(FrostpineNativeWarning.armCommercial(true,null,null,null,null,null,null)!=null
            ||((FrostpineNativeWarning.PrivateHost)(a,b,c,d,e)->null).approvedCommercialMap(null,null,null,null,null,null,0))
            throw new AssertionError("missing V5 native independent authority");
        System.out.println("Frostpine typed warning OFF/missing private scope refused; no events registered");
    }
}
