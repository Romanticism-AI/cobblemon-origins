package origins.hangingwater.hoothoot;
public final class HoothootManagedClosedTest {
    public static void main(String[] args){
        if(HangingwaterNativeHoothootCall.armManaged(true,null,null,null,null,null,null)!=null
            ||HangingwaterNativeHoothootCall.arm(false,null,null,null,null,null)!=null
            ||!HangingwaterNativeHoothootCall.mapPins(true,HangingwaterNativeHoothootCall.COMPOSED_ARCHIVE,HangingwaterNativeHoothootCall.COMPOSED_REGION)
            ||HangingwaterNativeHoothootCall.mapPins(false,HangingwaterNativeHoothootCall.COMPOSED_ARCHIVE,HangingwaterNativeHoothootCall.COMPOSED_REGION)
            ||HangingwaterNativeHoothootCall.mapPins(true,HangingwaterNativeHoothootCall.ARCHIVE,HangingwaterNativeHoothootCall.REGION)
            ||!HangingwaterNativeHoothootCall.mapPins(false,HangingwaterNativeHoothootCall.ARCHIVE,HangingwaterNativeHoothootCall.REGION))
            throw new AssertionError("managed map not isolated");
        System.out.println("F013 managed and historical map admission isolated; missing durable/native scope OFF");
    }
}
