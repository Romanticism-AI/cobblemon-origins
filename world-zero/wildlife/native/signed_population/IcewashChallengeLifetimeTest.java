package origins.population.signed;

import java.util.UUID;
import static origins.hunt.control.HuntControlSlots.*;

public final class IcewashChallengeLifetimeTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    public static void main(String[] args){
        for(int t=80;t<=125;t++){
            for(boolean exact:new boolean[]{false,true}){
                need(IcewashChallengeLifetime.mayWait(t,120,false,-1,exact)==(exact&&t<120));
                need(IcewashChallengeLifetime.mayWait(t,120,true,100,exact)==(exact&&(t==100||t==101)));
            }
        }
        need(!IcewashChallengeLifetime.mayWait(-1,120,false,-1,true));
        need(!IcewashChallengeLifetime.mayWait(100,120,true,-1,true));
        need(!IcewashChallengeLifetime.mayWait(100,120,false,100,true));
        need(!IcewashChallengeLifetime.mayWait(Integer.MAX_VALUE,Integer.MAX_VALUE,true,Integer.MAX_VALUE-1,true));
        need(IcewashChallengeLifetime.mayWait(Integer.MAX_VALUE-1,Integer.MAX_VALUE,true,Integer.MAX_VALUE-2,true));
        // Shared control remains reserved while a committed native writer
        // unwinds; then a later independent controller may occupy it.
        var s=new Scope(new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),
            new UUID(1,1),new UUID(1,2),new UUID(1,3),new UUID(1,4));
        var old=reserve(Kind.ICEWASH_CHALLENGE,s);need(old!=null&&beginEffect(old));
        markClosing(old);finishRelease(old);need(!current(old));
        need(reserve(Kind.ICEWASH_BRACE,s)==null);
        endEffect(old);
        var next=reserve(Kind.ICEWASH_BRACE,s);need(next!=null&&current(next));finishRelease(next);
        System.out.println(n+" Icewash challenge expiration, one-tick take and shared release assertions passed");
    }
}
