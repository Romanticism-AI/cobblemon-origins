package origins.splitweir.rattata;
import static origins.splitweir.rattata.RattataWoundEscape.Intent.*;
public final class RattataWoundEscapeTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static void wound(RattataWoundEscape w,int t,Object source){
        w.before(t,source,10,2,true);need(w.after(t,source,8,2,2,false,true));
    }
    public static void main(String[]args){
        Object source=new Object();
        var w=new RattataWoundEscape();
        for(int t=1;t<=8;t++)need(w.tick(t,true,false,false)==NONE);
        wound(w,9,source);need(w.tick(9,true,false,false)==ESCAPE);
        need(w.arrived(14,false));
        for(int t=15;t<=33;t++)need(w.tick(t,true,true,true)==NONE);
        need(w.tick(34,true,true,true)==RETURN&&w.arrived(40,true));
        need(w.tick(41,true,true,false)==ABORT);
        for(int reason=0;reason<10;reason++){
            w=new RattataWoundEscape();w.before(10,source,10,2,true);
            if(reason==0){w.before(10,source,10,2,true);need(w.tick(10,true,true,false)==ABORT);continue;}
            need(!w.after(reason==1?11:10,reason==2?new Object():source,reason==3?0:reason==4?10:8,
                reason==5?0:2,reason==6?0:2,reason==7,reason!=8&&reason!=9));
            need(w.tick(10,true,true,false)==ABORT);
        }
        w=new RattataWoundEscape();w.before(5,source,10,2,true);need(w.tick(5,true,true,false)==ABORT);
        w=new RattataWoundEscape();need(!w.after(10,source,8,2,2,false,true));
        w=new RattataWoundEscape();wound(w,10,source);need(w.tick(12,true,true,false)==ABORT);
        w=new RattataWoundEscape();wound(w,10,source);need(w.tick(10,false,true,false)==ABORT);
        w=new RattataWoundEscape();wound(w,10,source);need(w.tick(10,true,true,false)==ESCAPE&&w.arrived(12,false));
        for(int t=13;t<=72;t++)need(w.tick(t,true,false,true)==NONE);
        need(w.tick(73,true,true,true)==ABORT);
        w=new RattataWoundEscape();wound(w,10,source);need(w.tick(10,true,true,false)==ESCAPE&&w.arrived(12,false));
        for(int t=13;t<=30;t++)need(w.tick(t,true,true,true)==NONE);
        need(w.tick(31,true,false,true)==NONE);
        for(int t=32;t<=50;t++)need(w.tick(t,true,true,true)==NONE);
        need(w.tick(51,true,true,true)==RETURN);
        need(RattataWoundEscape.westernContact(-838.5,91,687.5));
        need(!RattataWoundEscape.westernContact(-836.5,91,687.5));
        need(!RattataWoundEscape.westernContact(-838.5,92,687.5));
        need(!RattataWoundEscape.westernContact(-838.5,91,688.5));
        need(SplitWeirNativeRattataEscape.arm(false,null,null,null,null,null)==null);
        need(SplitWeirNativeRattataEscape.arm(true,null,null,null,null,null)==null);
        need(SplitWeirNativeRattataEscape.armBound(true,null,null,null,null,null,null)==null);
        need(SplitWeirNativeRattataEscape.armBound(false,null,null,null,null,null,null)==null);
        var host=(SplitWeirNativeRattataEscape.PrivateHost)(a,b,c,d,e)->null;
        need(!host.approvedSplitWeir(null,null,null,null,null,0));
        need(SplitWeirNativeRattataEscape.mapPins("02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7","dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7"));
        need(!SplitWeirNativeRattataEscape.mapPins("eacc6d94645c2933a56fef3f3b5e7d17bf8eb099a72238f7676aeb9a8084ff2c","dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7"));
        String commercial="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
        String combined="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
        String region="dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7";
        need(SplitWeirNativeRattataEscape.mapPins(true,commercial,region));
        need(!SplitWeirNativeRattataEscape.mapPins(true,combined,region));
        need(!SplitWeirNativeRattataEscape.mapPins(false,commercial,region));
        need(!SplitWeirNativeRattataEscape.mapPins(true,commercial,"wrong"));
        need(!host.approvedCommercialMap(null,null,null,null,null,0));
        need(SplitWeirNativeRattataEscape.armCommercialBound(true,null,null,null,null,null,null)==null);
        System.out.println(n+" actual wound pairing, western contact, native OFF, quiet return and replay cases passed");
    }
}
