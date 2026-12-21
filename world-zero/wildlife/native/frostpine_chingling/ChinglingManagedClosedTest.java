package origins.frostpine.chingling;
public final class ChinglingManagedClosedTest {
    public static void main(String[] args){
        if(FrostpineNativeChinglingBell.armManaged(true,null,null,null,null,null,null)!=null
            ||FrostpineNativeChinglingBell.arm(false,null,null,null,null,null)!=null
            ||!FrostpineNativeChinglingBell.mapPins(true,FrostpineNativeChinglingBell.COMPOSED_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(false,FrostpineNativeChinglingBell.COMPOSED_ARCHIVE,FrostpineNativeChinglingBell.COMPOSED_REGION)
            ||FrostpineNativeChinglingBell.mapPins(true,FrostpineNativeChinglingBell.ARCHIVE,FrostpineNativeChinglingBell.REGION)
            ||!FrostpineNativeChinglingBell.mapPins(false,FrostpineNativeChinglingBell.ARCHIVE,FrostpineNativeChinglingBell.REGION))
            throw new AssertionError("managed map not isolated");
        System.out.println("F010 managed and historical map admission isolated; missing durable/native scope OFF");
    }
}
