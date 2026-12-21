package origins.partybond.root;
import static origins.partybond.root.NativeCherubiFruitMend.*;
final class NativeCherubiFruitMendTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(off.cast(new Object(),1,Step.AIM).state()==State.OFF&&CAST==4&&CD==100);
        ok(amount(1000,2000,false)==780&&amount(1000,2000,true)==1050&&amount(1000,500,true)==500&&amount(1000,0,false)==0);
        var w=new CherubiSunReserve();var f=new Object();for(int t=0;t<120;t++)ok(w.advance(t,f,t>0)==0);
        ok(w.advance(120,f,true)==1);for(int t=121;t<200;t++)ok(w.advance(t,f,false)==1);ok(w.advance(200,f,false)==2);
        ok(!w.consume(1)&&w.consume(2)&&w.count()==1);ok(w.advance(201,null,true)==1&&w.advance(359,null,true)==1&&w.advance(360,null,true)==0);
        for(int t=361;t<440;t++)ok(w.advance(t,f,true)==0);ok(w.advance(441,f,true)==0);for(int t=442;t<521;t++)ok(w.advance(t,f,true)==0);ok(w.advance(521,f,true)==1);
        System.out.println("PASS F066 exact continuous combat reserve daylight interval, max2, gap/no idle gain, capped 78/105% Fruit Mend, no native activation");
    }
}
