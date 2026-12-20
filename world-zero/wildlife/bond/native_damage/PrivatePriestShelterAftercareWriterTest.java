package origins.partybond.root;
import static origins.partybond.root.PriestAidPermit.*;
public final class PrivatePriestShelterAftercareWriterTest{
    private static final Object W=new Object(),PRIEST=new Object(),ALLY=new Object(),A=new Object(),B=new Object(),CONSENT=new Object(),
        S=new Object(),T=new Object(),AUTH=new Object(),CAST=new Object();
    static void check(boolean b){if(!b)throw new AssertionError();}
    static Aid aid(long n,int t,float hp){return new Aid(W,PRIEST,ALLY,A,B,CONSENT,S,T,AUTH,CAST,n,t,4,1,hp,20,true,true,true);}
    static class Fixture implements Native {
        float after=20;boolean recovery=true,allowed=true,ward=true;int heals,charges,wards,lastCooldown,wardChecks;
        @Override public float healInstantIAndMeasure(){heals++;return after;}
        @Override public boolean installRecovery(int cooldown){charges++;lastCooldown=cooldown;return recovery;}
        @Override public boolean shouldAttemptAftercareNow(){wardChecks++;return allowed;}
        @Override public boolean grantResistanceI40Ticks(){wards++;return ward;}
    }
    public static void main(String[] args)throws Exception{
        check(PrivatePriestShelterAftercareWriter.arm(false,null,null,null,null,null,null)==null);
        check(PrivatePriestShelterAftercareWriter.arm(true,null,null,null,null,null,null)==null);
        check(PrivatePriestShelterAftercareWriter.atCourt(-1175.5,116,-501.5));
        check(!PrivatePriestShelterAftercareWriter.atCourt(-1175.5,116,-499.49));
        check(MAX_HEAL==4&&AFTERCARE_TICKS==40&&RECOVERY_TICKS==200);
        var x=new PriestAidPermit();var f=new Fixture();
        var a=aid(1,0,16);
        var foreignConsent=new Aid(W,PRIEST,ALLY,A,B,new Object(),S,T,AUTH,CAST,1,0,4,1,16,20,true,true,true);
        var wrongRecipient=new Aid(W,PRIEST,new Object(),A,B,CONSENT,S,T,AUTH,CAST,1,0,4,1,16,20,true,true,true);
        var withdrawal=new Aid(W,PRIEST,ALLY,A,B,CONSENT,S,T,AUTH,CAST,1,0,4,1,16,20,true,false,true);
        var overlapping=new Aid(W,PRIEST,ALLY,A,B,CONSENT,S,T,AUTH,CAST,1,0,4,1,16,20,true,true,false);
        var ambiguous=new Aid(W,PRIEST,ALLY,A,B,CONSENT,S,T,AUTH,CAST,1,0,4,1,16,20,false,true,true);
        check(x.attempt(a,foreignConsent,f).state()==Status.INVALID);
        check(x.attempt(a,wrongRecipient,f).state()==Status.INVALID);
        check(x.attempt(withdrawal,withdrawal,f).state()==Status.INVALID);
        check(x.attempt(overlapping,overlapping,f).state()==Status.INVALID);
        check(x.attempt(ambiguous,ambiguous,f).state()==Status.INVALID);
        check(x.attempt(aid(1,0,20),aid(1,0,20),f).state()==Status.INVALID);
        check(x.attempt(aid(1,0,0),aid(1,0,0),f).state()==Status.INVALID);
        check(f.heals==0);
        f.allowed=false;check(x.attempt(a,a,f).state()==Status.HEALED&&f.heals==1&&f.charges==1&&f.wards==0);
        check(x.attempt(a,a,f).state()==Status.REPLAY);
        f.allowed=true;a=aid(2,1,19);check(x.attempt(a,a,f).equals(new Outcome(Status.SHELTERED,1))&&f.wards==1&&f.lastCooldown==200);
        a=aid(3,2,19);f.after=19;check(x.attempt(a,a,f).state()==Status.NATIVE_REFUSED&&f.charges==2);
        a=aid(4,3,15);f.after=20;check(x.attempt(a,a,f).state()==Status.AMBIGUOUS_RETIRED&&f.charges==2);
        a=aid(5,4,16);check(x.attempt(a,a,f).state()==Status.OFF);
        var two=new PriestAidPermit();var g=new Fixture();
        var steady=new Aid(W,PRIEST,ALLY,A,B,CONSENT,S,T,AUTH,CAST,1,10,4,2,16,20,true,true,true);
        check(two.attempt(aid(1,10,16),steady,g).state()==Status.INVALID&&g.heals==0);
        check(two.attempt(steady,steady,g).equals(new Outcome(Status.HEALED,4)));
        check(g.lastCooldown==150&&g.heals==1&&g.wards==0&&g.wardChecks==0);
        var sameTick=new Aid(W,PRIEST,ALLY,A,B,CONSENT,S,T,AUTH,CAST,2,10,4,2,18,20,true,true,true);
        check(two.attempt(sameTick,sameTick,g).state()==Status.REPLAY&&g.heals==1&&g.charges==1);
        var noGain=new PriestAidPermit();var unchanged=new Fixture();unchanged.after=16;
        check(noGain.attempt(steady,steady,unchanged).state()==Status.NATIVE_REFUSED&&unchanged.charges==0);
        var failedRecovery=new PriestAidPermit();var half=new Fixture();half.recovery=false;
        check(failedRecovery.attempt(steady,steady,half).equals(new Outcome(Status.AMBIGUOUS_RETIRED,4)));
        check(half.wards==0&&failedRecovery.attempt(steady,steady,half).state()==Status.OFF);
        System.out.println("PASS private Priest A/B exact heal, 200t/40t Aftercare vs 150t/no ward, foreign consent/overheal/zero/partial/same-tick refusal");
    }
}
