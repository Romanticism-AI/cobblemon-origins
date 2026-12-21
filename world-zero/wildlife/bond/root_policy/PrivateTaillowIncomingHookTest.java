package origins.partybond.root;
import static origins.partybond.root.PrivateTaillowIncomingHook.*;
final class PrivateTaillowIncomingHookTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        ok(arm(false,null,null,null,null,null,null,null,null)==null);
        ok(crossed(new Health(7,20,0),new Health(6.99f,20,0),1)&&crossed(new Health(8,20,2),new Health(6,20,0),4));
        ok(!crossed(new Health(6.99f,20,0),new Health(5,20,0),2)&&!crossed(new Health(8,20,0),new Health(7,20,0),1)&&!crossed(new Health(8,20,0),new Health(0,20,0),8));
        ok(!crossed(new Health(8,20,0),new Health(6,21,0),3)&&!crossed(new Health(8,20,0),new Health(6,20,0),1)&&!crossed(new Health(8,20,3),new Health(8,20,0),3));
        System.out.println("PASS F060 exact >=35 to <35 nonlethal actual HP crossing, same max, bounded raw damage, no absorption-only/old-low/foreign source proof; hook OFF");
    }
}
