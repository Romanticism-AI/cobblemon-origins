package origins.frostpine.chingling;
public final class ChinglingFinalMapClosedTest{
    public static void main(String[] args){
        if(FrostpineNativeChinglingBell.armManagedFinal(true,null,null,null,null,null,null)!=null
            ||FrostpineNativeChinglingBell.mapPins(true,true,FrostpineNativeChinglingBell.COMPOSED_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(true,false,FrostpineNativeChinglingBell.FINAL_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||!FrostpineNativeChinglingBell.mapPins(true,true,FrostpineNativeChinglingBell.FINAL_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION))
            throw new AssertionError("wrong final map admitted");
        System.out.println("Chingling final map isolated; missing native final holder refused");
    }
}
