package origins.partybond.root;
import static origins.partybond.root.NativeTeleportReceipt.*;
import static origins.partybond.root.TideSlidePolicy.V;
public final class NativeTeleportReceiptTest{
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        Object h=new Object();var p=new V(10,70,10);var before=new State(h,8,null);var issued=new State(h,9,p);
        ok(idle(before)&&sameIdle(before,new State(h,8,null))&&issued(before,issued,p));
        ok(stillPending(issued,new State(h,9,p))&&!acknowledged(issued,new State(h,9,p)));
        ok(acknowledged(issued,new State(h,9,null))&&!acknowledged(issued,new State(h,10,null)));
        ok(!issued(before,new State(h,9,new V(11,70,10)),p)&&!issued(before,new State(h,10,p),p)
            &&!issued(before,new State(new Object(),9,p),p)&&!issued(new State(h,8,p),issued,p));
        ok(issued(new State(h,Integer.MAX_VALUE-1,null),new State(h,0,p),p));
        ok(NativeTeleportReceipt.exact()!=null);
        System.out.println("PASS pinned native teleport request/confirmation identity, pending rejection, exact ID wrap and stale/cross-handler refusal");
    }
}
