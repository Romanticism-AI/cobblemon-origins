package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativeOshawottShellDuel.*;
import static origins.partybond.root.OshawottShellDuel.*;

public final class NativeOshawottShellDuelTest {
    static void require(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativeOshawottShellDuel.candidateOnly(false,null,null,null,null,null,null,null);
        require(off.arm(new Object(),0).state()==State.OFF&&off.classifyRiposte(new Object(),0).state()==State.OFF);
        require(off.beforeNativeAbsorption(null,8,0)==8&&!off.afterNativeDamage(null,0));
        var s=new Object();var l=new Object();var p=new Object();var b=new Object();var r=new Object();var id=UUID.randomUUID();
        var scope=new Scope(s,l,p,b,id,r,true,true);
        require(scope.same(new Scope(s,l,p,b,id,r,true,true)));
        require(!scope.same(new Scope(s,l,new Object(),b,id,r,true,true)));
        require(!scope.same(new Scope(s,l,p,b,id,r,false,true))&&!scope.same(new Scope(s,l,p,b,id,r,true,false)));
        require(direction(Float.NaN)==null&&Math.abs(direction(0)[1]-1)<1e-9&&Math.abs(direction(90)[0]+1)<1e-9);
        require(saneHealth(20,19,4)&&saneHealth(20,20,4)&&!saneHealth(20,15,4)&&!saneHealth(20,21,4));
        require(!saneHealth(20,14,4.8f) && saneHealth(20,16,4.8f)); // unmitigated HP loss cannot confirm the guard
        require(!saneHealth(Float.NaN,14,8)&&!saneHealth(20,14,-1));
        for(float amount:new float[]{.0625f,1,8,20,512}){
            int units=NativeAronIronBrace.units(amount);int reduced=(int)((long)units*40/100);
            float after=NativeAronIronBrace.conservative(amount,reduced);
            require(after<amount&&after>0&&amount-(double)after<=(double)reduced/NativeAronIronBrace.SCALE);
        }
        require(GUARD_TICKS==16&&GUARD_CD==280&&TOKEN_TICKS==40&&RIPOSTE_CD==140&&GUARD_PERCENT==40);
        System.out.println("PASS typed Shell Guard OFF, directional native axis, conservative 40% operand and same-scope receipt boundaries");
    }
}
