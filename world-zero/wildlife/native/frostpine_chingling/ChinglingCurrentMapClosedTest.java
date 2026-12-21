package origins.frostpine.chingling;
public final class ChinglingCurrentMapClosedTest{
    public static void main(String[]args){
        var host=(FrostpineNativeChinglingBell.PrivateHost)(a,b,c,d,e)->null;
        if(FrostpineNativeChinglingBell.armManagedCurrent(true,null,null,null,null,null,null)!=null
            ||host.approvedCurrentChingling(null,null,null,null,null,null,0)
            ||!FrostpineNativeChinglingBell.mapPins(true,false,true,FrostpineNativeChinglingBell.CURRENT_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(true,true,true,FrostpineNativeChinglingBell.CURRENT_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(false,false,true,FrostpineNativeChinglingBell.CURRENT_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(true,false,false,FrostpineNativeChinglingBell.CURRENT_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(true,false,true,FrostpineNativeChinglingBell.FINAL_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION))
            throw new AssertionError("current map not separately isolated");
        if(FrostpineNativeChinglingBell.armManagedCommercial(true,null,null,null,null,null,null)!=null
            ||host.approvedCommercialChingling(null,null,null,null,null,null,0)
            ||!FrostpineNativeChinglingBell.mapPins(true,false,false,true,FrostpineNativeChinglingBell.COMMERCIAL_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(true,false,false,true,FrostpineNativeChinglingBell.CURRENT_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(true,false,true,FrostpineNativeChinglingBell.COMMERCIAL_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION))
            throw new AssertionError("commercial map not separately isolated");
        System.out.println("Chingling V4/V5 managed maps and independent current host default deny verified; OFF");
    }
}
