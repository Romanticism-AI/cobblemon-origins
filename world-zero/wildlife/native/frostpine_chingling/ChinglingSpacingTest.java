package origins.frostpine.chingling;

import static origins.frostpine.chingling.ChinglingSpaceWindow.*;
import static origins.frostpine.chingling.ChinglingSpaceWindow.Cue.*;

final class ChinglingSpacingTest {
    private static int n;
    private static void need(boolean good){if(!good)throw new AssertionError("space case "+(n+1));n++;}
    private static Frame step(int tick,double x){
        return new Frame(tick,physicalTread(x,110,-383.5),true,true,true,x,-383.5);
    }
    private static void approach(ChinglingSpaceWindow window,int t){
        for(int i=t;i<t+4;i++)need(window.sample(step(i,-1352.1))==NONE);
    }
    public static void main(String[] args){
        need(FrostpineNativeChinglingBell.arm(false,null,null,null,null,null)==null);
        need(FrostpineNativeChinglingBell.arm(true,null,null,null,null,null)==null);
        need(physicalTread(-1352.5,110,-383.5)==0&&physicalTread(-1351.5,110,-383.5)==1);
        need(physicalTread(-1350.5,110,-383.5)==2);
        need(physicalTread(-1351.5,110,-384.5)==-1&&physicalTread(-1351.5,111,-383.5)==-1);
        need(body(-1356.724,111,-383.724,-1356.276,111.498,-383.276));
        need(!body(-1356.8,111,-383.724,-1356.276,111.498,-383.276));
        need(!body(-1356.724,111,-383.724,-1356.276,111.52,-383.276));
        var good=new ChinglingSpaceWindow();
        approach(good,1);
        need(good.sample(step(5,-1351.9))==NONE);
        need(good.sample(step(6,-1351.5))==NONE);
        need(good.sample(step(7,-1351.1))==NONE);
        need(good.sample(step(8,-1350.9))==CHIME);
        need(good.sample(step(9,-1350.8))==RETIRE);
        var still=new ChinglingSpaceWindow();
        for(int i=1;i<65;i++)need(still.sample(step(i,-1352.2))==NONE);
        var shortcut=new ChinglingSpaceWindow();
        approach(shortcut,1);
        need(shortcut.sample(step(5,-1350.7))==NONE&&shortcut.sample(step(6,-1350.6))==NONE);
        var sprint=new ChinglingSpaceWindow();
        approach(sprint,1);
        need(sprint.sample(new Frame(5,1,false,true,true,-1351.9,-383.5))==NONE);
        need(sprint.sample(step(6,-1351.8))==NONE);
        var loss=new ChinglingSpaceWindow();
        approach(loss,1);
        need(loss.sample(step(5,-1351.95))==NONE);
        need(loss.sample(new Frame(6,1,true,false,true,-1351.85,-383.5))==NONE);
        need(loss.sample(step(7,-1351.55))==NONE);
        need(loss.sample(step(8,-1351.18))==NONE);
        need(loss.sample(step(9,-1350.85))==NONE);
        var reversal=new ChinglingSpaceWindow();
        approach(reversal,1);
        need(reversal.sample(step(5,-1351.9))==NONE&&reversal.sample(step(6,-1352.1))==NONE);
        need(reversal.sample(step(7,-1351.9))==NONE);
        var gap=new ChinglingSpaceWindow();
        approach(gap,1);
        need(gap.sample(step(7,-1351.9))==NONE&&gap.sample(step(8,-1351.5))==NONE);
        need(gap.sample(step(9,-1351.1))==NONE&&gap.sample(step(10,-1350.9))==NONE);
        need(gap.sample(step(2,-1351.5))==RETIRE);
        System.out.println(n+" Chingling native OFF, voluntary spacing, occlusion, motion and replay decisions passed; no game.");
    }
}
