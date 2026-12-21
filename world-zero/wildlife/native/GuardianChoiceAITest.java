package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.ai.BattleAI;
import com.cobblemon.mod.common.battles.PassActionResponse;
import java.util.concurrent.atomic.AtomicInteger;

final class GuardianChoiceAITest {
    static void need(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    public static void main(String[] args){
        var stack=GuardianChoiceAI.NORMAL_STACK;
        need(GuardianChoiceAI.nextTurn(0,stack)==1&&GuardianChoiceAI.nextTurn(8,stack)==9,
            "actual normal callback precedes published turn");
        need(GuardianChoiceAI.nextTurn(0,java.util.List.of())==0,"not a native normal frame");
        need(GuardianChoiceAI.nextTurn(0,stack.reversed())==0,"wrong call order");
        var wrong=new java.util.ArrayList<>(stack);
        var frame=wrong.get(1);wrong.set(1,new GuardianChoiceAI.Frame(frame.owner(),frame.method(),frame.bci()+1));
        need(GuardianChoiceAI.nextTurn(0,wrong)==0,"wrong native call site");
        need(GuardianChoiceAI.nextTurn(Integer.MAX_VALUE,stack)==0,"turn overflow");
        var latch=new GuardianChoiceAI.TurnFence();
        var one=new Object();var two=new Object();var three=new Object();
        need(!latch.consume(null,1)&&!latch.consume(one,0),"missing request/pre-turn");
        need(latch.consume(one,1),"exact first turn");
        need(!latch.consume(one,1)&&!latch.consume(two,1),"same or reissued request cannot repeat custom action");
        need(!latch.consume(one,2),"old request object not adopted next turn");
        need(latch.consume(two,2),"fresh next native request");
        need(!latch.consume(three,1),"reversed turn");
        need(latch.consume(three,4),"native skipped turn allowed once");
        latch.retire();
        need(!latch.consume(new Object(),5),"retired candidate cannot propose");
        var stockCalls=new AtomicInteger();
        BattleAI stock=(a,b,s,m,f)->{stockCalls.incrementAndGet();return PassActionResponse.INSTANCE;};
        var ai=new GuardianChoiceAI(stock,cue->{throw new AssertionError("unbound cue");});
        need(!ai.bindAfterStart(null,null,null,null),"no implicit binding");
        need(ai.choose(null,null,null,null,false)==PassActionResponse.INSTANCE,"unbound exact stock delegation");
        need(ai.choose(null,null,null,null,true)==PassActionResponse.INSTANCE,"force switch stock delegation");
        ai.retire();
        need(ai.choose(null,null,null,null,false)==PassActionResponse.INSTANCE&&stockCalls.get()==3,"retired stock delegation");
        System.out.println("PASS: one custom native turn/request fence, stock fallback and no implicit actor binding");
    }
}
