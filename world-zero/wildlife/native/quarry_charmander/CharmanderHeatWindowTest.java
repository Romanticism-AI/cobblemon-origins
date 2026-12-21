package origins.quarry.charmander;
import static origins.quarry.charmander.CharmanderHeatWindow.Intent.*;
import java.util.UUID;
public final class CharmanderHeatWindowTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static void warning(CharmanderHeatWindow w,int start,boolean hostile){
        for(int i=start;i<start+7;i++)need(w.tick(i,true,hostile)==NONE);
        need(w.tick(start+7,true,hostile)==WARN&&w.warned(start+7,true));
    }
    public static void main(String[]args){
        for(boolean hostile:new boolean[]{false,true}){
            var w=new CharmanderHeatWindow();warning(w,1,hostile);
            for(int i=9;i<22;i++)need(w.tick(i,true,hostile)==NONE);
            need(w.tick(22,true,hostile)==(hostile?HEAT:END));
            need(w.tick(23,true,true)==END);
        }
        for(int exit=9;exit<=22;exit++){
            var w=new CharmanderHeatWindow();warning(w,1,true);
            for(int i=9;i<exit;i++)need(w.tick(i,true,true)==NONE);
            need(w.tick(exit,false,true)==END&&w.tick(exit+1,true,true)==END);
        }
        var w=new CharmanderHeatWindow();
        for(int i=1;i<8;i++)need(w.tick(i,true,true)==NONE);
        need(w.tick(8,true,true)==WARN);
        need(!w.warned(8,false)&&w.tick(9,true,true)==END);
        w=new CharmanderHeatWindow();warning(w,1,true);
        need(w.tick(10,true,true)==END);
        w=new CharmanderHeatWindow();warning(w,1,true);
        need(!w.warned(8,true)&&w.tick(9,true,true)==END);
        w=new CharmanderHeatWindow();for(int i=1;i<7;i++)need(w.tick(i,true,true)==NONE);
        need(w.tick(7,false,true)==NONE);
        warning(w,8,true);
        need(CharmanderHeatWindow.contact(-2005.5,78,1609.5));
        need(!CharmanderHeatWindow.contact(-2006.5,78,1609.5));
        need(!CharmanderHeatWindow.contact(-2005.5,77,1609.5));
        need(!CharmanderHeatWindow.contact(Double.NaN,78,1609.5));
        need(QuarryNativeCharmanderHeat.armWarning(false,null,null,null,null,null)==null);
        need(QuarryNativeCharmanderHeat.armWarning(true,null,null,null,null,null)==null);
        need(QuarryNativeCharmanderHeat.armHostileProposal(false,null,null,null,null,null)==null);
        need(QuarryNativeCharmanderHeat.armHostileProposal(true,null,null,null,null,null)==null);
        var host=(QuarryNativeCharmanderHeat.PrivateHost)(a,b,c,d,e)->null;
        need(!host.approvedWarmLee(null,null,null,null,null,0)&&!host.approvedHostileHeat(null,null,null,null,null,0));
        need(QuarryNativeCharmanderHeat.mapPins("9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc","21957604daba490af02eaea63c271bb9684c59eabd483db002ad73eb0c91c99f"));
        need(!QuarryNativeCharmanderHeat.mapPins("02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7","21957604daba490af02eaea63c271bb9684c59eabd483db002ad73eb0c91c99f"));
        UUID u=new UUID(1,2);
        need(new QuarryNativeCharmanderHeat.HeatReceipt(u,u,u,u,u,u,1,0,20).exact());
        need(new QuarryNativeCharmanderHeat.HeatReceipt(u,u,u,u,u,u,1,-20,20).exact());
        need(!new QuarryNativeCharmanderHeat.HeatReceipt(u,u,u,u,u,u,1,1,20).exact());
        need(!new QuarryNativeCharmanderHeat.HeatReceipt(u,u,u,u,u,u,1,0,19).exact());
        String commercial="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
        String region="21957604daba490af02eaea63c271bb9684c59eabd483db002ad73eb0c91c99f";
        need(QuarryNativeCharmanderHeat.mapPins(true,commercial,region));
        need(!QuarryNativeCharmanderHeat.mapPins(false,commercial,region));
        need(!QuarryNativeCharmanderHeat.mapPins(true,commercial,"wrong"));
        need(!host.approvedCommercialWarmLee(null,null,null,null,null,0));
        need(!host.approvedCommercialHostileHeat(null,null,null,null,null,0));
        need(QuarryNativeCharmanderHeat.armCommercialWarning(true,null,null,null,null,null)==null);
        need(QuarryNativeCharmanderHeat.armCommercialHostileProposal(true,null,null,null,null,null)==null);
        var effect=new QuarryNativeCharmanderHeat.HeatReceipt(u,u,u,u,u,u,1,0,20);
        need(new QuarryNativeCharmanderHeat.CommercialHeatReceipt(effect,commercial,region).exact());
        need(!new QuarryNativeCharmanderHeat.CommercialHeatReceipt(effect,"9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc",region).exact());
        need(!new QuarryNativeCharmanderHeat.CommercialHeatReceipt(null,commercial,region).exact());
        need(QuarryNativeCharmanderHeat.armCommercialWarningBound(true,null,null,null,null,null,null)==null);
        need(QuarryNativeCharmanderHeat.armCommercialHostileBound(true,null,null,null,null,null,null)==null);
        System.out.println(n+" exact thermal warning, voluntary exit, delivery/replay and separate hostile refusal cases passed");
    }
}
