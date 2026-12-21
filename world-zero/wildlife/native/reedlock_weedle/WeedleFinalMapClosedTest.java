package origins.reedlock.weedle;
public final class WeedleFinalMapClosedTest{
    public static void main(String[] args){
        if(ReedlockNativeWeedleThread.armFinal(true,null,null,null,null,null,null)!=null
            ||WeedleThreadHabitat.finalPins(WeedleThreadHabitat.ARCHIVE,WeedleThreadHabitat.REGION)
            ||WeedleThreadHabitat.pins(WeedleThreadHabitat.FINAL_ARCHIVE,WeedleThreadHabitat.REGION)
            ||!WeedleThreadHabitat.finalPins(WeedleThreadHabitat.FINAL_ARCHIVE,WeedleThreadHabitat.REGION))
            throw new AssertionError("wrong map admitted");
        System.out.println("F062 final map requires separate native holder and scope; old map not admitted");
    }
}
