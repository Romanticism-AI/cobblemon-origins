package origins.reedlock.weedle;
import static origins.reedlock.weedle.WeedleThreadWindow.Zone.*;
import static origins.reedlock.weedle.WeedleThreadWindow.Intent.*;
public final class WeedleThreadWindowTest{
    private static int n;
    private static void need(boolean ok){n++;if(!ok)throw new AssertionError("check "+n);}
    public static void main(String[] args){
        for(int delay=1;delay<=25;delay++){
            var w=new WeedleThreadWindow();
            need(w.advance(20,OUTSIDE,true)==NONE);
            need(w.advance(21,FRINGE,true)==WARN);
            for(int i=1;i<delay;i++)need(w.advance(21+i,FRINGE,true)==NONE);
            need(w.advance(21+delay,INNER,true)==(delay>=6&&delay<=22?THREAD:NONE));
            need(w.finished()&&w.advance(22+delay,INNER,true)==NONE);
        }
        for(var unsafe:WeedleThreadWindow.Zone.values()){
            var w=new WeedleThreadWindow();
            need(w.advance(0,FRINGE,true)==WARN);
            need(w.advance(1,unsafe,false)==NONE&&w.finished());
            need(w.advance(2,FRINGE,true)==NONE);
        }
        var stayed=new WeedleThreadWindow();
        need(stayed.advance(1,FRINGE,true)==WARN);
        for(int i=2;i<30;i++)need(stayed.advance(i,FRINGE,true)==NONE);
        need(stayed.finished());
        var a=new WeedleThreadWindow();
        need(a.advance(10,INNER,true)==NONE&&a.finished());
        var b=new WeedleThreadWindow();
        need(b.advance(10,FRINGE,true)==WARN);
        need(b.advance(12,INNER,true)==NONE&&b.finished());
        var c=new WeedleThreadWindow();
        need(c.advance(10,FRINGE,true)==WARN);
        need(c.advance(11,OUTSIDE,true)==NONE&&c.finished());
        need(c.advance(12,FRINGE,true)==NONE);
        need(WeedleThreadHabitat.zone(1247.5,63,475.1)==FRINGE);
        need(WeedleThreadHabitat.zone(1247.5,63,475.999)==FRINGE);
        need(WeedleThreadHabitat.zone(1247.5,63,476)==INNER);
        need(WeedleThreadHabitat.zone(1247.5,63,477.999)==INNER);
        need(WeedleThreadHabitat.zone(1247.5,63,478)==OUTSIDE);
        need(WeedleThreadHabitat.zone(1246.5,63,476)==OUTSIDE);
        need(WeedleThreadHabitat.zone(1247.5,63.3,476)==OUTSIDE);
        need(WeedleThreadHabitat.zone(Double.NaN,63,476)==OUTSIDE);
        need(WeedleThreadHabitat.bed(1247.5,63,478.5));
        need(WeedleThreadHabitat.TREADS.size()==18&&WeedleThreadHabitat.RAYS.size()==18);
        need(WeedleThreadHabitat.pins(WeedleThreadHabitat.ARCHIVE,WeedleThreadHabitat.REGION));
        need(!WeedleThreadHabitat.pins("bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c",WeedleThreadHabitat.REGION));
        need(ReedlockNativeWeedleThread.arm(false,null,null,null,null,null)==null);
        need(ReedlockNativeWeedleThread.arm(true,null,null,null,null,null)==null);
        System.out.println(n+" Weedle threshold, refusal, exact geometry and closed native arm cases passed");
    }
}
