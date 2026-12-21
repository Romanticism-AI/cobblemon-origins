package origins.partybond.root;
import static origins.partybond.root.NativeBagonCliffStrike.*;
final class NativeBagonCliffStrikeTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);ok(off.cast(new Object(),1,Step.AIM).state()==State.OFF&&CAST==6&&CD==120&&nominal(1000)==1120);
        ok(slow(Kind.NORMAL)==20&&duration(Kind.NORMAL)==30&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==15&&slow(Kind.BOSS)==0&&duration(Kind.IMMUNE)==0);
        System.out.println("PASS F064 exact native closed first hostile Cliff Ram Strike 112%B/3.2/6t/120t, normal20%30t elite10%15t no boss control");}
}
