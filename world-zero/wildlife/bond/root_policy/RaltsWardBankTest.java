package origins.partybond.root;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import static origins.partybond.root.RaltsWardBank.*;
public final class RaltsWardBankTest{
    static final UUID P=UUID.randomUUID(),A=UUID.randomUUID();
    static final Object W=new Object(),X=new Object(),C=new Object(),R=new Object(),T=new Object(),S=new Object(),L=new Object(),OPT=new Object();
    static final Target ALLY=new Target(A,W,X,S,L,R,T,OPT);
    static Donor donor(){return new Donor(P,C,new Object(),new Object(),new Object(),new Object(),new Object());}
    static void req(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var live=new AtomicBoolean(true);var bank=new RaltsWardBank((t,d,tick)->live.get());
        var d=donor();
        req(!bank.install(ALLY,d,null,2*SCALE,20*SCALE,0,80)); // would exceed the 6% HP cap
        req(!bank.install(ALLY,d,null,SCALE,20*SCALE,0,79)); // wrong lifetime
        req(bank.install(ALLY,d,null,SCALE,20*SCALE,0,80));
        var first=bank.exact(ALLY,0);req(first!=null&&first.remaining()==SCALE);
        req(!bank.install(ALLY,d,null,SCALE,20*SCALE,1,81)); // CAS miss
        req(!bank.install(ALLY,donor(),first,SCALE,20*SCALE,1,81)); // no stack or refresh at equal amount
        req(bank.install(ALLY,donor(),first,9*SCALE/8,20*SCALE,1,81));
        var strongest=bank.exact(ALLY,1);req(!first.ward().equals(strongest.ward())&&strongest.remaining()==9*SCALE/8);
        var a=new Attack(UUID.randomUUID(),new Object(),ALLY,2,true,false);
        var fox=new Attack(UUID.randomUUID(),new Object(),ALLY,2,false,false);
        req(bank.debit(fox,3)==null);
        var unavoidable=new Attack(UUID.randomUUID(),new Object(),ALLY,2,true,true);
        req(bank.debit(unavoidable,3)==null);
        var cross=new Target(A,W,X,new Object(),L,R,T,OPT);
        req(bank.exact(cross,2)==null);
        var token=bank.debit(a,.5f);req(token!=null&&token.resulting()==0&&token.amount()==SCALE/2);
        req(bank.debit(a,1)==null&&bank.exact(ALLY,2)==null);
        req(bank.finish(token,a)&&!bank.finish(token,a)&&bank.debit(a,1)==null);
        req(bank.exact(ALLY,2).remaining()==5*SCALE/8);
        var b=new Attack(UUID.randomUUID(),new Object(),ALLY,3,true,false);
        token=bank.debit(b,4);req(token!=null&&token.resulting()==3.375f&&bank.finish(token,b));
        req(bank.exact(ALLY,3)==null&&bank.debit(new Attack(UUID.randomUUID(),new Object(),ALLY,4,true,false),1)==null);
        req(bank.install(ALLY,d,null,SCALE,20*SCALE,10,90));
        live.set(false);req(bank.exact(ALLY,11)==null&&bank.debit(new Attack(UUID.randomUUID(),new Object(),ALLY,11,true,false),4)==null);
        live.set(true);req(bank.exact(ALLY,12)==null&&bank.exact(ALLY,90)==null);
        req(bank.install(ALLY,d,null,SCALE,20*SCALE,90,170));
        var c=new Attack(UUID.randomUUID(),new Object(),ALLY,91,true,false);
        token=bank.debit(c,1);req(token!=null);bank.uncertain(token);
        req(bank.exact(ALLY,92)==null&&!bank.finish(token,c)&&!bank.install(ALLY,d,null,SCALE,20*SCALE,92,172));
        var foreign=new AtomicBoolean(true);
        var thread=Thread.ofPlatform().start(()->foreign.set(bank.exact(ALLY,92)!=null));thread.join();req(!foreign.get());
        System.out.println("PASS Ralts ward exact cap/timing, stronger replacement, actual debit/no double spend, no PvP or stale consent");
    }
}
