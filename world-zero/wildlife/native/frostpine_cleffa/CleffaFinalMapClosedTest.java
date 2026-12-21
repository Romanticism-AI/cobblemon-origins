package origins.frostpine.cleffa;
public final class CleffaFinalMapClosedTest{
    public static void main(String[] args){
        if(FrostpineNativeCleffaGlints.armManagedFinal(true,null,null,null,null,null,null)!=null
            ||FrostpineNativeCleffaGlints.mapPins(true,true,FrostpineNativeCleffaGlints.COMPOSED_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(true,false,FrostpineNativeCleffaGlints.FINAL_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||!FrostpineNativeCleffaGlints.mapPins(true,true,FrostpineNativeCleffaGlints.FINAL_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION))
            throw new AssertionError("wrong final map admitted");
        System.out.println("Cleffa final map isolated; missing native final holder refused");
    }
}
