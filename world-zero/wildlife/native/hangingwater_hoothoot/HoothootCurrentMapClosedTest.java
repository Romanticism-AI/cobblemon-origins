package origins.hangingwater.hoothoot;
public final class HoothootCurrentMapClosedTest{
    public static void main(String[]args){
        var host=(HangingwaterNativeHoothootCall.PrivateHost)(a,b,c,d,e)->null;
        if(HangingwaterNativeHoothootCall.armManagedCurrent(true,null,null,null,null,null,null)!=null
            ||host.approvedCurrentHoothoot(null,null,null,null,null,null,0)
            ||!HangingwaterNativeHoothootCall.mapPins(true,true,HangingwaterNativeHoothootCall.CURRENT_ARCHIVE,HangingwaterNativeHoothootCall.COMPOSED_REGION)
            ||HangingwaterNativeHoothootCall.mapPins(false,true,HangingwaterNativeHoothootCall.CURRENT_ARCHIVE,HangingwaterNativeHoothootCall.COMPOSED_REGION)
            ||HangingwaterNativeHoothootCall.mapPins(true,false,HangingwaterNativeHoothootCall.CURRENT_ARCHIVE,HangingwaterNativeHoothootCall.COMPOSED_REGION)
            ||HangingwaterNativeHoothootCall.mapPins(true,true,HangingwaterNativeHoothootCall.COMPOSED_ARCHIVE,HangingwaterNativeHoothootCall.COMPOSED_REGION))
            throw new AssertionError("current map not separately isolated");
        if(HangingwaterNativeHoothootCall.armManagedCommercial(true,null,null,null,null,null,null)!=null
            ||host.approvedCommercialHoothoot(null,null,null,null,null,null,0)
            ||!HangingwaterNativeHoothootCall.mapPins(true,false,true,HangingwaterNativeHoothootCall.COMMERCIAL_ARCHIVE,"5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c")
            ||HangingwaterNativeHoothootCall.mapPins(true,false,true,HangingwaterNativeHoothootCall.CURRENT_ARCHIVE,HangingwaterNativeHoothootCall.COMPOSED_REGION)
            ||HangingwaterNativeHoothootCall.mapPins(true,true,HangingwaterNativeHoothootCall.COMMERCIAL_ARCHIVE,"5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c"))
            throw new AssertionError("commercial map not separately isolated");
        System.out.println("Hoothoot V4/V5 managed maps and independent current host default deny verified; OFF");
    }
}
