package origins.qa.lifecycle;
import static origins.qa.lifecycle.GuardianSelectionLease.*;

final class GuardianSelectionLeaseTest{
    static void need(boolean ok){if(!ok)throw new AssertionError();}
    static final class Mock implements Port{
        int step;final int failure;boolean revoked,seen,global;int session,leave;
        Mock(int failure){this.failure=failure;}
        boolean pass(){return ++step!=failure;}
        public boolean valid(){return pass();}
        public boolean clearSeen(){seen=false;return pass();}
        public boolean setSession(int n){session=n;return pass();}
        public boolean syncNativeLeave(int n){return pass();}
        public boolean setLeave(int n){leave=n;return pass();}
        public boolean setSeen(int n){seen=true;return pass();}
        public boolean setGlobalGate(){global=true;return pass();}
        public boolean readBack(int n,int l,int t){return pass()&&session==n&&leave==l&&seen&&global&&t==3;}
        public void revoke(){revoked=true;seen=false;session=0;leave=0;}
    }
    public static void main(String[] ignored){
        need(queryTime(2147483650L)==3&&queryTime(4294967297L)==3);
        var ok=new Mock(-1);need(transaction(ok,11,2,2147483650L)==Outcome.LEASED&&!ok.revoked);
        for(int n=1;n<=10;n++){
            var bad=new Mock(n);need(transaction(bad,11,2,2147483650L)==Outcome.REFUSED);
            need(!bad.seen&&(n==1?!bad.revoked:bad.revoked));
        }
        var bad=new Mock(-1);need(transaction(bad,0,2,2147483650L)==Outcome.REFUSED&&bad.step==0);
        need(transaction(bad,1,-1,1)==Outcome.REFUSED&&bad.step==0);
        need(transaction(bad,1,0,-1)==Outcome.REFUSED&&bad.step==0);
        var q=new Request(null,null,null,null,new ArrivalClassSnapshot.Session("1".repeat(32),"2".repeat(32)),1,3,1,0);
        need(scope(new Review(q,GEOMETRY,CLASS_PACK,11,true,true,true,true),q));
        need(!scope(new Review(q,GEOMETRY,CLASS_PACK,11,true,true,false,true),q));
        need(!scope(new Review(q,"wrong",CLASS_PACK,11,true,true,true,true),q));
        need(!scope(new Review(q,GEOMETRY,"wrong",11,true,true,true,true),q));
        need(!scope(new Review(q,GEOMETRY,CLASS_PACK,11,true,false,true,true),q));
        need(!scope(new Review(q,GEOMETRY,CLASS_PACK,11,true,true,true,false),q));
        need(GuardianSelectionLease.candidateOnly(false,null,null,null).refresh(null,null,0)==Outcome.OFF);
        System.out.println("PASS private Guardian selection custody, exact native time modulo, 10 failed write/validation windows revoke and OFF");
    }
}
