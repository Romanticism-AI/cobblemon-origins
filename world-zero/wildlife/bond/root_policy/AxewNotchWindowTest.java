package origins.partybond.root;
import static origins.partybond.root.AxewNotchWindow.Kind.*;
final class AxewNotchWindowTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static void through(AxewNotchWindow w,int a,int b){for(int t=a;t<=b;t++)ok(w.advance(t));}
    public static void main(String[] args){var w=new AxewNotchWindow();ok(w.impact(CLAW,0)==0);through(w,1,160);ok(w.impact(FURROW,160)==1&&w.impact(CLAW,160)==1);through(w,161,200);ok(w.impact(FURROW,200)==2&&w.impact(CLAW,200)==2);through(w,201,359);ok(w.count(359)==2&&w.count(360)==1);through(w,361,399);ok(w.count(399)==1&&w.count(400)==0);ok(w.impact(CLAW,400)==0&&w.impact(FURROW,400)==1&&w.consume(400)==1&&w.count(400)==0);w.impact(CLAW,401);ok(w.impact(FURROW,403)==0);System.out.println("PASS F063 two distinct actual casts consume pair, inclusive160t, independently expiring max2 Notches, atomic consume and gap");}
}
