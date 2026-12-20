package origins.partybond.root;
import static origins.partybond.root.PriestAidInputWindow.*;
public final class PrivatePriestAidTriggerTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    static final Object BOARD=new Object(),OBJ=new Object(),C=new Object(),A=new Object(),B=new Object();
    static final Seat CASTER=new Seat(C,new Object(),new Object(),true);
    static final Seat A1=new Seat(A,new Object(),new Object(),false);
    static final Seat A2=new Seat(A,A1.connection(),new Object(),false);
    static final Seat B1=new Seat(B,new Object(),new Object(),false);
    static Input input(Seat s,int value,int t){return new Input(BOARD,OBJ,s,s.player(),value,value,true,true,true,t);}
    public static void main(String[] args)throws Exception{
        check(PrivatePriestAidTrigger.arm(false,null,null,null,null,null)==null);
        check(PrivatePriestAidTrigger.arm(true,null,null,null,null,null)==null);
        var p=new PriestAidInputWindow(BOARD,OBJ,CASTER);
        check(!p.accept(new Input(BOARD,OBJ,A1,A,1,1,true,true,false,0),true,0));
        check(!p.accept(new Input(BOARD,OBJ,A1,A,1,1,false,true,true,0),true,0));
        check(!p.accept(new Input(BOARD,OBJ,A1,B,1,1,true,true,true,0),true,0));
        check(!p.accept(input(A1,1,0),false,0));
        check(!p.accept(input(CASTER,1,0),true,0));
        check(!p.accept(input(A1,3,0),true,0));
        check(p.accept(input(A1,1,0),true,0));check(p.opted(A1,0).expires()==600&&p.opted(A2,0)==null);
        check(p.accept(input(B1,1,0),true,0));
        check(!p.accept(input(CASTER,3,1),true,1));check(p.accept(input(CASTER,3,1),true,0));
        var pending=p.pending(1);check(pending.serial()==1);
        check(p.accept(input(A1,2,1),true,0));check(p.opted(A1,1)==null&&p.opted(B1,1)!=null);
        check(!p.accept(input(A1,1,1),true,0));check(!p.accept(input(CASTER,3,1),true,0));
        p.acknowledged(new Object());check(p.pending(1)==pending);
        p.acknowledged(pending.operation());check(p.pending(1)==null);
        check(!p.accept(input(CASTER,3,1),true,0));
        check(p.opted(A1,2)==null);check(p.accept(input(A2,1,2),true,0));
        check(p.opted(A1,2)==null&&p.opted(A2,2).expires()==602);
        p.retireSeat(A);check(p.opted(A2,2)==null);
        check(p.opted(B1,599)!=null&&p.opted(B1,600)==null);
        check(!p.accept(input(B1,1,599),true,0));
        p.close();check(!p.accept(input(CASTER,3,601),true,0));
        System.out.println("PASS Priest native trigger exact input and same-tick withdrawal first, even after cast cue");
    }
}
