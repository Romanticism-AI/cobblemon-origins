package origins.encounters.nativepair;
import java.util.*;

final class CanonicalPairNativeTest {
    static void need(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    static final class FixturePort implements CanonicalPairNative.Port {
        final boolean[] seats=new boolean[2];
        final int failure;
        int binds,rollbacks;
        FixturePort(int failure){this.failure=failure;}
        public boolean preflight(){return failure!=1;}
        public boolean bind(int role){
            binds++;seats[role-1]=true;
            if(failure==2&&role==1)return false;
            if(failure==3&&role==2)return false;
            if(failure==4&&role==2)throw new IllegalStateException("fixture second write");
            return true;
        }
        public boolean verify(){return seats[0]&&seats[1]&&failure!=5&&failure!=6&&failure!=7;}
        public boolean rollback(){
            rollbacks++;
            if(failure==6){seats[0]=false;return false;}
            seats[0]=false;seats[1]=false;
            return true;
        }
        public boolean clean(){return !seats[0]&&!seats[1]&&failure!=7;}
    }
    public static void main(String[] args)throws Exception{
        need(CanonicalPairNative.Site.values().length==8,"eight exact duo sites");
        for(var site:CanonicalPairNative.Site.values()){
            var p=site.pads.getFirst();var q=site.pads.getLast();
            need(p.y()==q.y()&&Math.abs(p.x()-q.x())+Math.abs(p.z()-q.z())==1,"distinct adjacent role pads");
            need(site.code!=2,"canonical Reedglass remains single");
        }
        for(int mode=0;mode<=7;mode++){
            var port=new FixturePort(mode);
            var tx=new CanonicalPairNative.Transaction();
            var result=tx.execute(port);
            switch(mode){
                case 0 -> need(result==CanonicalPairNative.Result.BOUND&&port.binds==2&&port.rollbacks==0,"both committed");
                case 1 -> need(result==CanonicalPairNative.Result.REFUSED&&port.binds==0&&port.rollbacks==0,"preflight no writes");
                case 6,7 -> need(result==CanonicalPairNative.Result.HOLD&&port.rollbacks==1,"uncertain rollback must hold");
                default -> need(result==CanonicalPairNative.Result.ROLLED_BACK&&port.rollbacks==1&&!port.seats[0]&&!port.seats[1],"partial both canceled");
            }
            if(mode!=1)need(tx.execute(new FixturePort(0))==CanonicalPairNative.Result.REFUSED,"nonce cannot retry mutation");
        }
        need(CanonicalPairNative.reviewedCandidateOnly(false,null,null,null,null)==null,"disabled candidate");
        System.out.println("PASS: eight exact native pair pads, both-seat transaction/compensation/hold and one-shot fence");
    }
}
