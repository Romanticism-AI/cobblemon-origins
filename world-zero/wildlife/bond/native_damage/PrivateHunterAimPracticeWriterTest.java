package origins.partybond.root;
import static origins.partybond.root.HunterAimPracticePermit.*;
public final class PrivateHunterAimPracticeWriterTest{
    static void check(boolean yes){if(!yes)throw new AssertionError();}
    private static final Object W=new Object(),P=new Object(),D=new Object(),C=new Object(),S=new Object(),A=new Object(),O=new Object();
    static Use cast(long i,int t,Variant v){return new Use(W,P,D,C,S,A,O,i,t,v,true,true);}
    static V d(V x,V y){var a=new V(y.x()-x.x(),y.y()+.15-x.y(),y.z()-x.z());var n=a.norm();return new V(a.x()/n,a.y()/n,a.z()/n);}
    public static void main(String[] args){
        check(PrivateHunterAimPracticeWriter.arm(false,null,null,null,null,null,null)==null);
        check(PrivateHunterAimPracticeWriter.arm(true,null,null,null,null,null,null)==null);
        var a0=new PrivateHunterAimPracticeWriter.Ledger(7,21,3,Variant.PIERCING_AIM,0x58);
        var b0=new PrivateHunterAimPracticeWriter.Ledger(7,21,3,Variant.MEASURED_RECOVERY,0x98);
        var again=new PrivateHunterAimPracticeWriter.Ledger(7,21,3,Variant.PIERCING_AIM,0x58);
        var higherXp=new PrivateHunterAimPracticeWriter.Ledger(7,22,3,Variant.PIERCING_AIM,0x58);
        var otherTier=new PrivateHunterAimPracticeWriter.Ledger(7,21,3,Variant.PIERCING_AIM,0x68);
        var intent=new PrivateHunterAimPracticeWriter.Intent(O,S,A,10,20,a0,true,true);
        check(intent.matches(S,A,20,a0)&&intent.matches(S,A,20,again));
        check(!intent.matches(S,A,20,b0)&&!intent.matches(S,A,20,higherXp)&&!intent.matches(S,A,20,otherTier));
        check(!intent.matches(S,A,21,a0)&&!intent.matches(new Object(),A,20,a0)&&!intent.matches(S,A,20,null));
        check(PrivateHunterAimPracticeWriter.scopedCastStance(new V(-1293.5,105,-454.5)));
        check(!PrivateHunterAimPracticeWriter.scopedCastStance(new V(-1294.5,105,-449.5)));
        var feet=new V(-1294.5,105,-446.5);var eye=new V(-1293.5,106.62,-454.5);
        var close=new V(-1294.5,106.62,-449.5);var out=new V(-1294.5,106.62,-459.6);
        var r=aim(eye,d(eye,feet),feet,Variant.PIERCING_AIM,(x,y)->Read.OPEN);
        check(r!=null&&r.sample()>=14&&r.sample()<=24);
        check(aim(close,d(close,feet),feet,Variant.MEASURED_RECOVERY,(x,y)->Read.OPEN)==null);
        check(aim(out,d(out,feet),feet,Variant.PIERCING_AIM,(x,y)->Read.OPEN)==null);
        check(aim(eye,d(eye,feet),feet,Variant.PIERCING_AIM,(x,y)->y.z()>-452?Read.OBSTRUCTED:Read.OPEN)==null);
        class Fixture implements Host {
            int cd,nominal,damageCalls,shortenCalls;boolean hit=true,shorten=true;
            public boolean claimExactPracticeCooldown(){cd=180;return true;}
            public boolean damageOneExactPracticeDummy(Variant v,Ray path){nominal=v.nominal;damageCalls++;return hit;}
            public boolean shortenCooldownOnConfirmedHit(int from,int to){shortenCalls++;check(from==180&&to==150&&cd==from);
                if(shorten)cd=to;return shorten;}
        }
        var f=new Fixture();var a=new HunterAimPracticePermit();var a1=cast(1,0,Variant.PIERCING_AIM);
        check(a.cast(a1,a1,r,null,f)==Status.INVALID);
        check(a.cast(a1,a1,r,r,f)==Status.HIT&&f.nominal==5&&f.cd==180&&f.shortenCalls==0);
        var duplicate=cast(2,0,Variant.PIERCING_AIM);
        check(a.cast(duplicate,duplicate,r,r,f)==Status.REPLAY&&f.damageCalls==1);
        var b=cast(2,180,Variant.MEASURED_RECOVERY);
        check(a.cast(b,b,null,null,f)==Status.MISS&&f.cd==180&&f.damageCalls==1&&f.shortenCalls==0);
        var c=cast(3,360,Variant.MEASURED_RECOVERY);f.hit=false;
        check(a.cast(c,c,r,r,f)==Status.NATIVE_REFUSED&&f.nominal==4&&f.cd==180&&f.shortenCalls==0);
        var d=cast(4,540,Variant.MEASURED_RECOVERY);f.hit=true;
        check(a.cast(d,d,r,r,f)==Status.HIT&&f.cd==150&&f.shortenCalls==1);
        check(a.cast(d,d,r,r,f)==Status.REPLAY);
        var e=cast(5,690,Variant.MEASURED_RECOVERY);f.shorten=false;
        check(a.cast(e,e,r,r,f)==Status.UNKNOWN_RETIRED&&f.cd==180);
        check(a.cast(cast(6,870,Variant.MEASURED_RECOVERY),cast(6,870,Variant.MEASURED_RECOVERY),r,r,f)==Status.OFF);
        System.out.println("PASS Hunter original min/max samples, A5/180 and B4/150 only after actual hit");
    }
}