package origins.partybond.root;

/** Detached canonical policy tests, not a cast or live native damage write. */
final class SquirtleShellBraceTest {
    private static int checks;
    private static void ok(boolean b){if(!b)throw new AssertionError("F026 Shell Brace check "+checks);checks++;}
    private static boolean at(float yaw,double degree){double rad=Math.toRadians(degree);return SquirtleShellBrace.frontal(yaw,-Math.sin(rad)*5,Math.cos(rad)*5);}
    public static void main(String[] ignored){
        ok(SquirtleShellBrace.PERCENT==35&&SquirtleShellBrace.COOLDOWN==200&&SquirtleShellBrace.DURATION==20&&SquirtleShellBrace.CAST==0);
        ok(at(0,55));
        ok(at(0,-55));
        ok(!at(0,55.01));
        ok(!at(0,-55.01));
        ok(at(90,90));
        ok(!at(0,180));
        ok(!SquirtleShellBrace.frontal(0,0,0));
        ok(!at(Float.NaN,0));
        ok(!SquirtleShellBrace.frontal(0,Double.NaN,1));
        float stock=20;
        ok(SquirtleShellBrace.operand(stock,0,true,true,false)==13);
        ok(SquirtleShellBrace.operand(stock,30,true,true,false)==13);
        ok(SquirtleShellBrace.operand(stock,35,true,true,false)==20);
        ok(SquirtleShellBrace.operand(stock,36,true,true,false)==20);
        ok(SquirtleShellBrace.operand(stock,0,false,true,false)==20);
        ok(SquirtleShellBrace.operand(stock,0,true,false,false)==20);
        ok(SquirtleShellBrace.operand(stock,0,true,true,true)==20);
        ok(SquirtleShellBrace.operand(stock,-1,true,true,false)==20);
        ok(SquirtleShellBrace.operand(stock,101,true,true,false)==20);
        ok(Float.isNaN(SquirtleShellBrace.operand(Float.NaN,0,true,true,false)));
        ok(SquirtleShellBrace.operand(.1f,0,true,true,false)>=(double).1f*.65);
        long t=1L<<34;
        ok(SquirtleShellBrace.active(t,t));
        ok(SquirtleShellBrace.active(t,t+19));
        ok(!SquirtleShellBrace.active(t,t+20));
        ok(!SquirtleShellBrace.active(t,t-1));
        ok(!SquirtleShellBrace.active(Long.MAX_VALUE,Long.MAX_VALUE));
        // Blocked amount exact=7: exactly 5% at 140 HP, but not at next float.
        ok(SquirtleShellBrace.qualifiesTorrent(20,13,140,50,0,37,0,true));
        ok(!SquirtleShellBrace.qualifiesTorrent(20,13,Math.nextUp(140f),50,0,37,0,true));
        // Genuine stock absorption, no health loss; positive absorbed loss counts.
        ok(SquirtleShellBrace.qualifiesTorrent(20,13,100,50,20,50,7,true));
        // A made-up reduction, no readback, lethal result and changed absorption fail.
        ok(!SquirtleShellBrace.qualifiesTorrent(20,12,100,50,0,38,0,true));
        ok(!SquirtleShellBrace.qualifiesTorrent(20,13,100,50,0,50,0,true));
        ok(!SquirtleShellBrace.qualifiesTorrent(20,13,100,13,0,0,0,true));
        ok(!SquirtleShellBrace.qualifiesTorrent(20,13,100,50,0,37,1,true));
        ok(!SquirtleShellBrace.qualifiesTorrent(20,13,100,50,0,37,0,false));
        ok(!SquirtleShellBrace.qualifiesTorrent(20,13,100,50,0,36,0,true));
        ok(!SquirtleShellBrace.qualifiesTorrent(20,13,100,50,0,38,0,true));
        System.out.println("F026 exact Shell Brace and Torrent blocked operand checks="+checks+"; detached policy only, no native actor/auth");
    }
}
