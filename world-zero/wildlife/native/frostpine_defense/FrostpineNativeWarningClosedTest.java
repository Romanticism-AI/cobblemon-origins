package origins.frostpine.defense;

final class FrostpineNativeWarningClosedTest {
    public static void main(String[] args){
        if(FrostpineNativeWarning.arm(false,null,null,null,null,null)!=null
            ||FrostpineNativeWarning.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("missing native scope should never arm");
        System.out.println("Frostpine typed warning OFF/missing private scope refused; no events registered");
    }
}
