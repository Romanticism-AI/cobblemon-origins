package origins.hushstone.abra;

import static origins.hushstone.abra.AbraSpaceDecision.*;
import static origins.hushstone.abra.AbraSpaceDecision.Action.*;

final class AbraSpaceDecisionTest {
    private static int n;
    private static final Point P=new Point(-1955.5,88,-610.5);
    private static final Point LOOK=new Point(-1952.5,90,-617.5);
    private static void need(boolean correct){if(!correct)throw new AssertionError("Abra case "+(n+1));n++;}
    private static Frame near(int t,double z,boolean sprint,boolean crouch,boolean contact){
        return new Frame(t,new Point(-1952.5,90,z),P,sprint,crouch,contact);
    }
    public static void main(String[] args){
        need(HushstoneNativeAbraWithdrawal.arm(false,null,null,null,null,null)==null);
        need(HushstoneNativeAbraWithdrawal.arm(true,null,null,null,null,null)==null);
        need(index(P)==0&&contact(LOOK,P));
        need(!contact(new Point(-1952.5,93,-617.5),P)&&!contact(new Point(-1955.5,88,-613.5),P));
        need(index(new Point(-1955.5,88.3,-610.5))==-1&&index(new Point(Double.NaN,88,-610.5))==-1);
        need(away(LOOK,P,ROUTE.get(1),true));
        need(!away(new Point(-1955.5,88,-613.4),P,ROUTE.get(1),true));
        need(!away(LOOK,P,ROUTE.get(0),true));
        var calm=new AbraSpaceDecision();
        for(int i=0;i<18;i++)need(calm.sample(near(i,-618+i*.1,false,false,true))==WAIT);
        var crouched=new AbraSpaceDecision();
        for(int i=0;i<12;i++)need(crouched.sample(near(i,-618+i*.1,true,true,true))==WAIT);
        var noisy=new AbraSpaceDecision();
        for(int i=0;i<4;i++)need(noisy.sample(near(i,-618+i*.15,true,false,true))==WAIT);
        need(noisy.sample(near(4,-617.4,true,false,true))==WITHDRAW);
        need(noisy.sample(near(4,-617.4,true,false,true))==WAIT);
        need(noisy.sample(near(5,-617.4,false,false,true))==WITHDRAW);
        need(noisy.sample(near(6,-617.4,false,false,false))==RETIRE);
        need(noisy.sample(near(7,-617.4,true,false,true))==RETIRE);
        var interrupted=new AbraSpaceDecision();
        for(int i=0;i<4;i++)need(interrupted.sample(near(i,-618+i*.15,true,false,true))==WAIT);
        need(interrupted.sample(near(5,-617.25,true,false,true))==WAIT);
        need(interrupted.sample(near(6,-616.25,true,false,true))==WAIT);
        need(interrupted.sample(near(7,-616.4,true,false,true))==WAIT);
        need(interrupted.sample(near(5,-616.3,true,false,true))==RETIRE);
        for(int j=0;j<ROUTE.size()-1;j++){
            Cell x=ROUTE.get(j),y=ROUTE.get(j+1);
            need(Math.abs(x.x()-y.x())+Math.abs(x.z()-y.z())==1);
        }
        System.out.println(n+" Abra closed scope, calm approach, genuine closing steps and bounded retirement decisions passed.");
    }
}
