package origins.leegrass.pidgey;
import static origins.leegrass.pidgey.PidgeyAlertWindow.Decision.*;
import static origins.leegrass.pidgey.LeegrassNativePidgeyAlert.MapScope.*;
public final class PidgeyAlertWindowTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    public static void main(String[] args){
        for(double step:new double[]{.15,.2,.3,.4}){
            var w=new PidgeyAlertWindow();
            int warnings=0,retreats=0;
            for(int i=0;i<24;i++){
                double x=751+i*step;
                var decision=w.tick(i,x<755,true,true,x);
                if(decision==WARNING)warnings++;
                if(decision==RETREAT)retreats++;
            }
            need(warnings==1&&retreats==1&&w.finished());
        }
        for(double step:new double[]{0,-.2,.001,.6,2}){
            var w=new PidgeyAlertWindow();
            for(int i=0;i<25;i++)need(w.tick(i,true,true,true,752+i*step)==NONE);
        }
        for(boolean contact:new boolean[]{false,true}){
            var w=new PidgeyAlertWindow();
            for(int i=0;i<25;i++)need(w.tick(i,contact,false,true,751+i*.2)==NONE);
        }
        for(int reason=0;reason<4;reason++){
            var w=new PidgeyAlertWindow();
            for(int i=0;i<3;i++)need(w.tick(i,true,true,true,751+i*.2)==NONE);
            need(w.tick(3,true,true,true,751.6)==WARNING);
            need(w.tick(reason==3?5:4,reason!=0,reason!=1,reason!=2,751.8)==NONE&&w.finished());
        }
        var w=new PidgeyAlertWindow();
        for(int i=0;i<3;i++)need(w.tick(i,true,true,true,751+i*.2)==NONE);
        need(w.tick(3,true,true,true,751.6)==WARNING);
        need(w.tick(4,true,true,true,752.5)==NONE&&w.finished());
        need(PidgeyAlertWindow.approach(752.1,72,403.5));
        need(!PidgeyAlertWindow.approach(752.1,72,404.5));
        need(!PidgeyAlertWindow.approach(755,72,403.5));
        need(PidgeyAlertWindow.centered(755.5,72,405.5,PidgeyAlertWindow.BED));
        need(LeegrassNativePidgeyAlert.arm(false,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.arm(true,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.armPhysical(false,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.armPhysical(true,null,null,null,null,null)==null);
        String old="255d9f797b99ac151f10de2326340f41421f990aa870b37198b20741afc16a20";
        String physical="a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301";
        String region="1ceb4123cdc3f199a30c55bcfb20c1f1124e36e42bdef57f86631d9e595ced37";
        need(LeegrassNativePidgeyAlert.mapPins(BASE,old,region));
        need(LeegrassNativePidgeyAlert.mapPins(PHYSICAL,physical,region));
        need(!LeegrassNativePidgeyAlert.mapPins(PHYSICAL,old,region));
        need(!LeegrassNativePidgeyAlert.mapPins(BASE,physical,region));
        need(!LeegrassNativePidgeyAlert.mapPins(BASE,old,"wrong"));
        need(!LeegrassNativePidgeyAlert.mapPins(PHYSICAL,physical,"wrong"));
        String combined="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
        need(LeegrassNativePidgeyAlert.armCombined(false,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.armCombined(true,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.armCombinedBound(true,null,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.armCombinedBound(false,null,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.mapPins(COMBINED,combined,region));
        need(!LeegrassNativePidgeyAlert.mapPins(COMBINED,combined,"wrong"));
        need(!LeegrassNativePidgeyAlert.mapPins(COMBINED,old,region));
        need(!LeegrassNativePidgeyAlert.mapPins(COMBINED,physical,region));
        need(!LeegrassNativePidgeyAlert.mapPins(BASE,combined,region));
        need(!LeegrassNativePidgeyAlert.mapPins(PHYSICAL,combined,region));
        need(!LeegrassNativePidgeyAlert.mapPins(null,combined,region));
        var host=(LeegrassNativePidgeyAlert.PrivateCandidateHost)(a,b,c,d,e)->null;
        need(!host.approvedPhysicalMap(null,null,null,null,null,0));
        need(!host.approvedCombinedMap(null,null,null,null,null,0));
        need(!host.approvedRefugeRecovery(null,null,null,null,null,0));
        need(LeegrassNativePidgeyAlert.armCombinedRecovery(false,null,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.armCombinedRecovery(true,null,null,null,null,null,null)==null);
        String commercial="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
        need(LeegrassNativePidgeyAlert.mapPins(COMMERCIAL,commercial,region));
        need(!LeegrassNativePidgeyAlert.mapPins(COMMERCIAL,combined,region));
        need(!LeegrassNativePidgeyAlert.mapPins(COMBINED,commercial,region));
        need(!LeegrassNativePidgeyAlert.mapPins(COMMERCIAL,commercial,"wrong"));
        need(!host.approvedCommercialMap(null,null,null,null,null,0));
        need(!host.approvedCommercialRecovery(null,null,null,null,null,0));
        need(LeegrassNativePidgeyAlert.armCommercialBound(true,null,null,null,null,null,null)==null);
        need(LeegrassNativePidgeyAlert.armCommercialRecovery(true,null,null,null,null,null,null)==null);
        System.out.println(n+" directional Pidgey alert, quiet approach, motion/replay and closed native arm cases passed");
    }
}
