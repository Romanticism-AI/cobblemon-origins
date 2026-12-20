package origins.backswale.psyduck;

import static origins.backswale.psyduck.PsyduckQuietWatch.*;
import static origins.backswale.psyduck.PsyduckQuietWatch.Step.*;

final class PsyduckQuietWatchTest {
    private static int n;
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(n+1));n++;}
    private static Frame good(int t){return new Frame(t,true,true,true,true,false,true,true,1305.5,65,337.5);}
    public static void main(String[] args){
        need(BackswaleNativePsyduckCry.arm(false,null,null,null,null,null)==null);
        need(BackswaleNativePsyduckCry.arm(true,null,null,null,null,null)==null);
        need(body(1315.1,61,344.1,1315.9,62,344.9));
        need(!body(1315.0,61,344.1,1315.9,62,344.9));
        need(!body(1315.1,61,344.1,1315.9,62.1,344.9));
        need(!body(1315.6,61,344.1,1316.4,62,344.9));
        need(!body(Double.NaN,61,344.1,1315.9,62,344.9));
        need(aims(13,0,0,1,0,0)&&!aims(13,0,0,-1,0,0));
        need(!aims(13,0,0,0,0,1)&&!aims(10.5,0,0,1,0,0)&&!aims(15.1,0,0,1,0,0));
        need(!aims(13,0,0,2,0,0)&&!aims(13,0,0,1,.5,0));
        var once=new PsyduckQuietWatch();
        for(int i=1;i<24;i++){need(once.sample(good(i))==WAIT);need(once.sample(good(i))==WAIT);}
        need(once.sample(good(24))==CRY);
        need(once.sample(good(25))==RETIRE);
        var impatient=new PsyduckQuietWatch();
        for(int i=1;i<22;i++)need(impatient.sample(good(i))==WAIT);
        need(impatient.sample(new Frame(22,true,true,true,true,true,true,true,1305.5,65,337.5))==WAIT);
        need(impatient.sample(good(23))==WAIT);
        need(impatient.sample(new Frame(24,true,true,true,true,false,true,true,1305.56,65,337.5))==WAIT);
        need(impatient.sample(new Frame(25,true,false,true,true,false,true,true,1305.56,65,337.5))==WAIT);
        need(impatient.sample(good(27))==WAIT);
        need(impatient.sample(new Frame(28,false,true,true,true,false,true,true,1305.5,65,337.5))==RETIRE);
        need(impatient.sample(good(29))==RETIRE);
        var backward=new PsyduckQuietWatch();
        need(backward.sample(good(10))==WAIT&&backward.sample(good(9))==RETIRE);
        var gap=new PsyduckQuietWatch();
        for(int i=1;i<23;i++)need(gap.sample(good(i))==WAIT);
        need(gap.sample(good(24))==WAIT&&gap.sample(good(25))==WAIT);
        System.out.println(n+" Psyduck quiet tracking, exact body and one-shot private cue assertions passed; no game.");
    }
}
