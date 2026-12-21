package origins.huntxp;
import static origins.huntxp.HuntXpScoreMirror.*;
final class HuntXpScoreMirrorTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static final class P implements Port{
        Values value;int fail=0,calls=0;boolean frozen=true;
        P(Values v){value=v;}
        public boolean exactFreeze(){return frozen;}
        public Values read(){return value;}
        public boolean xp(int n){if(++calls==fail)return false;value=new Values(n,value.level(),value.points());return true;}
        public boolean level(int n){if(++calls==fail)return false;value=new Values(value.xp(),n,value.points());return true;}
        public boolean points(int n){if(++calls==fail)return false;value=new Values(value.xp(),value.level(),n);return true;}
    }
    public static void main(String[] args){
        var mark=HuntXpNativeSaveTest.mark(40,4,6,5,1,"EARNED");
        var before=new Values(5,3,2);var after=new Values(6,4,3);
        for(int i=1;i<=3;i++){
            var p=new P(before);p.fail=i;need(reconcile(p,mark)==Result.HELD);p.fail=0;
            need(reconcile(p,mark)==Result.COMPLETE&&p.value.equals(after));int calls=p.calls;
            need(reconcile(p,mark)==Result.COMPLETE&&p.calls==calls);
        }
        var p=new P(new Values(7,4,3));need(reconcile(p,mark)==Result.REFUSED&&p.calls==0);
        p=new P(before);p.frozen=false;need(reconcile(p,mark)==Result.REFUSED&&p.calls==0);
        need(HuntXpScoreMirror.candidateOnly(false,null,null).mirror(null,null,null)==Result.OFF);
        System.out.println("PASS "+n+" native absolute XP mirror and partial-write repeat without extra point/XP; no live scoreboard write");
    }
}
