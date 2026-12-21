package origins.reedlock.weedle;
public final class WeedleCurrentMapClosedTest{
    public static void main(String[]args){
        var host=(ReedlockNativeWeedleThread.PrivateHost)(a,b,c,d,e)->null;
        if(ReedlockNativeWeedleThread.armCurrent(true,null,null,null,null,null,null)!=null
            ||host.approvedCurrentWeedle(null,null,null,null,null,null,0)
            ||!WeedleThreadHabitat.currentPins(WeedleThreadHabitat.CURRENT_ARCHIVE,WeedleThreadHabitat.REGION)
            ||WeedleThreadHabitat.currentPins(WeedleThreadHabitat.FINAL_ARCHIVE,WeedleThreadHabitat.REGION)
            ||WeedleThreadHabitat.finalPins(WeedleThreadHabitat.CURRENT_ARCHIVE,WeedleThreadHabitat.REGION)
            ||WeedleThreadHabitat.pins(WeedleThreadHabitat.CURRENT_ARCHIVE,WeedleThreadHabitat.REGION))
            throw new AssertionError("current map not separately isolated");
        if(ReedlockNativeWeedleThread.armCommercial(true,null,null,null,null,null,null)!=null
            ||host.approvedCommercialWeedle(null,null,null,null,null,null,0)
            ||!WeedleThreadHabitat.commercialPins(WeedleThreadHabitat.COMMERCIAL_ARCHIVE,WeedleThreadHabitat.REGION)
            ||WeedleThreadHabitat.commercialPins(WeedleThreadHabitat.CURRENT_ARCHIVE,WeedleThreadHabitat.REGION)
            ||WeedleThreadHabitat.currentPins(WeedleThreadHabitat.COMMERCIAL_ARCHIVE,WeedleThreadHabitat.REGION))
            throw new AssertionError("commercial map not separately isolated");
        System.out.println("Weedle V4/V5 managed maps and independent current host default deny verified; OFF");
    }
}
