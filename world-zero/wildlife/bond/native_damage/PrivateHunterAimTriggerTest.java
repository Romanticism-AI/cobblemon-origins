package origins.partybond.root;
import static origins.partybond.root.WarriorGuardInputWindow.*;
public final class PrivateHunterAimTriggerTest{
    static void check(boolean test){if(!test)throw new AssertionError();}
    public static void main(String[] args){
        check(PrivateHunterAimTrigger.arm(false,null,null,null,null,null)==null);
        check(PrivateHunterAimTrigger.arm(true,null,null,null,null,null)==null);
        var b=new Object();var o=new Object();var p=new Object();var w=new Object();var s=new Object();
        var x=new WarriorGuardInputWindow(b,o,p,w,s,0);
        check(x.accept(new Request(b,o,p,p,w,s,1,1,true,true,false,0),0,true)==-1);
        check(x.accept(new Request(b,o,p,p,w,s,1,1,true,true,true,0),0,false)==-1);
        check(x.accept(new Request(b,o,p,p,w,s,1,1,true,true,true,0),180,true)==-1);
        check(x.accept(new Request(b,o,p,p,w,s,1,1,true,true,true,0),0,true)==1);
        check(x.accept(new Request(b,o,p,p,w,s,1,1,true,true,true,0),0,true)==-1);
        check(x.accept(new Request(b,o,p,p,w,s,1,1,true,true,true,180),0,true)==2);
        x.close();check(x.accept(new Request(b,o,p,p,w,s,1,1,true,true,true,360),0,true)==-1);
        System.out.println("PASS exact Hunter native trigger factory and foreign/unsafe/cooldown/duplicate refusals");
    }
}