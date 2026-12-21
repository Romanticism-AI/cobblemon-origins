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
        System.out.println("Hoothoot V4 managed map and independent current host default deny verified; OFF");
    }
}
