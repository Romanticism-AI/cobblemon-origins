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
        System.out.println("Chingling V4 managed map and independent current host default deny verified; OFF");
    }
}
