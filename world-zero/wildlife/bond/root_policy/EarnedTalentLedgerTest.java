package origins.partybond.root;
import static origins.partybond.root.EarnedTalentLedger.*;
public final class EarnedTalentLedgerTest{
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored){
        int[] xp={0,1,3,6,10,15,21,28,36,45},tiers={2,4,7,10};
        int checked=0;
        for(int role=1;role<=6;role++)for(int level=1;level<=10;level++)for(int points=0;points<=9;points++)
            for(int code=0;code<81;code++){
                int n=code,spent=0;boolean legal=role<=5;int[] choices=new int[4];
                for(int i=0;i<4;i++){choices[i]=n%3;n/=3;if(choices[i]>0){spent++;if(level<tiers[i])legal=false;}}
                legal&=points+spent==level-1;
                var p=exact(role,level,xp[level-1],points,choices);ok((p!=null)==legal);
                if(p!=null){ok(p.spent()==spent);for(int i=0;i<4;i++)ok(p.branch(tiers[i])==choices[i]);}
                checked++;
            }
        var nine=exact(1,10,45,5,1,2,1,2);ok(nine!=null&&nine.spent()==4&&nine.points()==5&&nine.exactPrivatePractice()==Practice.BRACED_GUARD);
        ok(exact(1,10,45,4,1,2,1,2)==null&&exact(6,10,45,5,1,2,1,2)==null);
        ok(exact(2,4,6,2,0,2,0,0).exactPrivatePractice()==Practice.LONGSTEP);
        ok(exact(3,2,1,0,2,0,0,0).exactPrivatePractice()==Practice.MEASURED_RECOVERY);
        ok(exact(4,2,1,0,1,0,0,0).exactPrivatePractice()==Practice.LONG_FOCUS);
        ok(exact(5,4,6,2,0,1,0,0).exactPrivatePractice()==Practice.SHELTER_AFTERCARE);
        ok(exact(4,4,6,2,0,1,0,0).exactPrivatePractice()==null); // unresolved independent later node remains storage only
        ok(!nine.equals(exact(1,10,45,5,1,1,1,2)));
        System.out.println("PASS canonical earned talent ledger "+checked+" profile cases; legacy nine-point conservation, exact five private practice pairs, unresolved tiers no effect");
    }
}
