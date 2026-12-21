package origins.partybond.root;
final class CharmanderHeatWindowTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static void through(CharmanderHeatWindow w,int a,int b){for(int t=a;t<=b;t++)w.advance(t);}
    public static void main(String[] args){var w=new CharmanderHeatWindow();ok(w.gain(1)==1&&w.gain(2)==2&&w.tailflare(2)==0&&w.advance(2)==2&&w.gain(3)==3&&w.gain(4)==3);through(w,5,163);ok(w.advance(163)==3&&w.advance(164)==0);ok(w.gain(165)==1&&w.gain(166)==2&&w.vent(166)==2&&w.advance(166)==0);ok(w.gain(167)==1&&w.gain(168)==2&&w.gain(169)==3&&w.tailflare(169)==3&&w.advance(169)==0);w.gain(170);ok(w.advance(172)==0);System.out.println("PASS F065 exact Heat max3 refresh decay160t, Vent all, Tailflare only3, gap reset");}
}
