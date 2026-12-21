package origins.frostpine.cleffa;
public final class CleffaManagedClosedTest {
    public static void main(String[] args){
        if(FrostpineNativeCleffaGlints.armManaged(true,null,null,null,null,null,null)!=null
            ||FrostpineNativeCleffaGlints.arm(false,null,null,null,null,null)!=null
            ||!FrostpineNativeCleffaGlints.mapPins(true,FrostpineNativeCleffaGlints.COMPOSED_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(false,FrostpineNativeCleffaGlints.COMPOSED_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(true,FrostpineNativeCleffaGlints.ARCHIVE,FrostpineNativeCleffaGlints.REGION)
            ||!FrostpineNativeCleffaGlints.mapPins(false,FrostpineNativeCleffaGlints.ARCHIVE,FrostpineNativeCleffaGlints.REGION))
            throw new AssertionError("managed map not isolated");
        System.out.println("F011 managed and historical map admission isolated; missing durable/native scope OFF");
    }
}
