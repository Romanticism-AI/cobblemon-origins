package origins.qa.lifecycle;

import java.util.List;
import static origins.qa.lifecycle.FabricHuntProgressionSnapshot.*;
import static origins.qa.lifecycle.ArrivalClassSnapshot.Session;

final class FabricHuntProgressionSnapshotTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static Scores s(int level,int xp,int points,int role,int guardian,int realm,int service,int survey,int step,List<Integer> talents){
        return new Scores(realm,realm,1,role,level,xp,points,3,service,0,0,1,1,survey,step,guardian,talents);
    }
    public static void main(String[] args)throws Exception{
        int missing=Integer.MIN_VALUE;var no=List.of(0,0,0,0);var one=List.of(2,0,0,0);
        var base=s(3,3,2,2,missing,1,4,0,missing,no);need(base.valid());
        need(s(3,5,1,2,missing,2,4,0,0,one).valid());
        need(s(10,45,5,6,1,3,4,0,0,List.of(1,2,1,2)).valid());
        need(!s(3,6,2,2,0,1,4,0,0,no).valid());need(!s(4,5,3,2,0,1,4,0,0,no).valid());
        need(!s(3,3,3,2,0,1,4,0,0,no).valid());need(!s(3,3,2,2,0,1,4,0,0,one).valid());
        need(!s(3,3,1,2,0,1,4,0,0,List.of(0,1,0,0)).valid());
        need(!s(3,3,2,6,0,1,4,0,0,no).valid());need(!s(3,3,2,2,1,1,4,0,0,no).valid());
        need(!s(3,3,2,2,0,1,3,0,0,no).valid());need(!s(3,3,2,2,0,1,4,1,0,no).valid());
        need(!s(3,3,2,2,0,1,4,missing,0,no).valid());need(!s(3,3,2,2,0,1,4,0,1,no).valid());
        need(!s(3,3,2,2,0,0,4,0,0,no).valid());
        var a=new Object();var b=new Object();var c=new Object();var d=new Object();var session=new Session("a".repeat(32),"b".repeat(32));
        var f=new Frame(a,b,c,d,session,12,9999,2);
        need(sample(f,base,f,base).isPresent());
        for(var g:List.of(new Frame(a,b,c,d,session,13,9999,2),new Frame(a,b,c,d,session,12,9998,2),
            new Frame(a,b,c,d,session,12,9999,3),new Frame(a,b,new Object(),d,session,12,9999,2),
            new Frame(a,b,c,d,new Session("a".repeat(32),"c".repeat(32)),12,9999,2)))need(sample(f,base,g,base).isEmpty());
        need(sample(f,base,f,s(3,4,2,2,missing,1,4,0,missing,no)).isEmpty());
        need(FabricPrivateLifecycle.regionalHuntProgressionOnly(false,null,null).read(null,null,0).isEmpty());
        try{FabricPrivateLifecycle.regionalHuntProgressionOnly(true,null,null);throw new AssertionError("false authority");}
        catch(java.io.IOException expected){n++;}
        System.out.println("PASS "+n+" exact first-service/class/XP/talent/survey/native snapshot conditions; no native writer");
    }
}
