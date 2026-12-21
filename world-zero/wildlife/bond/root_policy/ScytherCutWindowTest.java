package origins.partybond.root;
import static origins.partybond.root.ScytherCutWindow.Side.*;
final class ScytherCutWindowTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static void through(ScytherCutWindow w,int a,int b){for(int t=a;t<=b;t++)ok(w.advance(t));}
    public static void main(String[] args){var w=new ScytherCutWindow();ok(w.gain(LEFT,0)==0);through(w,1,79);
        ok(w.opposite(RIGHT,79)&&w.gain(RIGHT,79)==1);through(w,80,158);ok(w.gain(LEFT,158)==2);through(w,159,238);
        ok(w.count(238)==2&&w.count(239)==0&&w.consume(239)==0);ok(w.gain(LEFT,239)==0&&w.gain(RIGHT,239)==1&&w.consume(239)==1&&w.count(239)==0);
        ok(w.gain(LEFT,240)==1&&w.count(242)==0&&!w.opposite(RIGHT,242));
        w.clear();w.gain(LEFT,0);through(w,1,80);ok(!w.opposite(RIGHT,80));System.out.println("PASS F054 contiguous exact 80t prior side, max two Edge, first 160t expiry, consume and gap invalidation");}
}
