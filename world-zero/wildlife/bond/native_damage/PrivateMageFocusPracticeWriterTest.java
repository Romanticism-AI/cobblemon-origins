package origins.partybond.root;
import static origins.partybond.root.MageFocusPracticePermit.*;
public final class PrivateMageFocusPracticeWriterTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    private static final Object W=new Object(),P=new Object(),T=new Object(),H=new Object(),S=new Object(),A=new Object(),O=new Object();
    static Use use(long n,int tick,Variant v){return new Use(W,P,T,H,S,A,O,n,tick,v,true,true);}
    static V aimed(V eye,V feet){
        var dir=new V(feet.x()-eye.x(),feet.y()+.15-eye.y(),feet.z()-eye.z());double d=dir.norm();
        return new V(dir.x()/d,dir.y()/d,dir.z()/d);
    }
    public static void main(String[] args)throws Exception{
        check(PrivateMageFocusPracticeWriter.arm(false,null,null,null,null,null,null)==null);
        check(PrivateMageFocusPracticeWriter.arm(true,null,null,null,null,null,null)==null);
        var a0=new PrivateMageFocusPracticeWriter.Ledger(7,21,3,Variant.LONG_FOCUS,0x58);
        var b0=new PrivateMageFocusPracticeWriter.Ledger(7,21,3,Variant.CONDENSED_PULSE,0x98);
        var again=new PrivateMageFocusPracticeWriter.Ledger(7,21,3,Variant.LONG_FOCUS,0x58);
        var higherXp=new PrivateMageFocusPracticeWriter.Ledger(7,22,3,Variant.LONG_FOCUS,0x58);
        var otherTier=new PrivateMageFocusPracticeWriter.Ledger(7,21,3,Variant.LONG_FOCUS,0x68);
        var intent=new PrivateMageFocusPracticeWriter.Intent(O,S,A,10,20,a0,true,true);
        check(intent.matches(S,A,20,a0)&&intent.matches(S,A,20,again));
        check(!intent.matches(S,A,20,b0)&&!intent.matches(S,A,20,higherXp)&&!intent.matches(S,A,20,otherTier));
        check(!intent.matches(S,A,21,a0)&&!intent.matches(new Object(),A,20,a0)&&!intent.matches(S,A,20,null));
        var feet=new V(-1294.5,105,-446.5);var far=new V(-1295.5,106.62,-456.5);var near=new V(-1295.5,106.62,-452.5);
        check(PrivateMageFocusPracticeWriter.scopedCastStance(new V(-1295.5,105,-456.5))
            &&!PrivateMageFocusPracticeWriter.scopedCastStance(new V(-1295.71,105,-456.5)));
        var wanted=aim(far,aimed(far,feet),feet,Variant.LONG_FOCUS,(x,y)->Read.OPEN);
        check(wanted!=null&&wanted.sample()>=19&&wanted.sample()<=22&&Variant.LONG_FOCUS.nominal==2);
        check(aim(far,aimed(far,feet),feet,Variant.CONDENSED_PULSE,(x,y)->Read.OPEN)==null);
        check(aim(near,aimed(near,feet),feet,Variant.CONDENSED_PULSE,(x,y)->Read.OPEN)!=null&&Variant.CONDENSED_PULSE.nominal==5);
        check(aim(far,aimed(far,feet),feet,Variant.LONG_FOCUS,(x,y)->y.z()>-452?Read.OBSTRUCTED:Read.OPEN)==null);
        check(aim(far,aimed(far,feet),feet,Variant.LONG_FOCUS,(x,y)->y.z()>-452?Read.UNKNOWN:Read.OPEN)==null);
        check(aim(far,new V(0,0,0),feet,Variant.LONG_FOCUS,(x,y)->Read.OPEN)==null);
        var a=new MageFocusPracticePermit();
        class HostSpy implements Host {
            int cooldowns,hits,nominal;boolean cool=true,actual=true;
            public boolean claimExactPracticeCooldown(){cooldowns++;return cool;}
            public boolean damageOneExactPracticeDummy(Variant branch,Ray r){hits++;nominal=branch.nominal;return actual;}
        }
        var spy=new HostSpy();var u=use(1,0,Variant.LONG_FOCUS);
        check(a.cast(u,u,wanted,null,spy)==Status.INVALID&&spy.hits==0&&spy.cooldowns==0);
        var replaced=new Use(W,P,new Object(),H,S,A,O,1,0,Variant.LONG_FOCUS,true,true);
        check(a.cast(u,replaced,wanted,wanted,spy)==Status.INVALID);
        check(a.cast(u,u,wanted,wanted,spy)==Status.HIT&&spy.nominal==2&&spy.cooldowns==1);
        check(a.cast(u,u,wanted,wanted,spy)==Status.REPLAY&&spy.hits==1);
        var duplicate=use(2,0,Variant.LONG_FOCUS);
        check(a.cast(duplicate,duplicate,wanted,wanted,spy)==Status.REPLAY&&spy.hits==1);
        var miss=use(2,1,Variant.CONDENSED_PULSE);
        check(a.cast(miss,miss,null,null,spy)==Status.MISS&&spy.cooldowns==2&&spy.hits==1);
        spy.cool=false;var uncharged=use(3,2,Variant.LONG_FOCUS);
        check(a.cast(uncharged,uncharged,wanted,wanted,spy)==Status.COOLDOWN_REFUSED&&spy.hits==1);
        a.close();check(a.cast(use(4,3,Variant.LONG_FOCUS),use(4,3,Variant.LONG_FOCUS),wanted,wanted,spy)==Status.OFF);
        System.out.println("PASS exact Mage A/B ranges, sampled/continuous ray admission and sole reviewed nominal hit");
    }
}