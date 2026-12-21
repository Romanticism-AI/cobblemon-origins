package origins.frostpine.cleffa;
public final class CleffaCurrentMapClosedTest{
    public static void main(String[]args){
        var host=(FrostpineNativeCleffaGlints.PrivateHost)(a,b,c,d,e)->null;
        if(FrostpineNativeCleffaGlints.armManagedCurrent(true,null,null,null,null,null,null)!=null
            ||host.approvedCurrentCleffa(null,null,null,null,null,null,0)
            ||!FrostpineNativeCleffaGlints.mapPins(true,false,true,FrostpineNativeCleffaGlints.CURRENT_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(true,true,true,FrostpineNativeCleffaGlints.CURRENT_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(false,false,true,FrostpineNativeCleffaGlints.CURRENT_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(true,false,false,FrostpineNativeCleffaGlints.CURRENT_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(true,false,true,FrostpineNativeCleffaGlints.FINAL_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION))
            throw new AssertionError("current map not separately isolated");
        if(FrostpineNativeCleffaGlints.armManagedCommercial(true,null,null,null,null,null,null)!=null
            ||host.approvedCommercialCleffa(null,null,null,null,null,null,0)
            ||!FrostpineNativeCleffaGlints.mapPins(true,false,false,true,FrostpineNativeCleffaGlints.COMMERCIAL_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(true,false,false,true,FrostpineNativeCleffaGlints.CURRENT_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION)
            ||FrostpineNativeCleffaGlints.mapPins(true,false,true,FrostpineNativeCleffaGlints.COMMERCIAL_ARCHIVE,FrostpineNativeCleffaGlints.COMPOSED_REGION))
            throw new AssertionError("commercial map not separately isolated");
        System.out.println("Cleffa V4/V5 managed maps and independent current host default deny verified; OFF");
    }
}
