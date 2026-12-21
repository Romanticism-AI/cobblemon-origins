package origins.nativeproof.l6return;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;

final class L6ReturnEvidenceTest {
    static final long WIN=12_000_000_123L;
    static final Object WORLD=new Object(),PLAYER=new Object(),LISTENER=new Object(),CHANNEL=new Object();
    static UUID id(int n){return new UUID(0,n);}
    static void eq(boolean ok,String failure){if(!ok)throw new AssertionError(failure);}
    static L6ReturnEvidence.Victory victory(L6ReturnEvidence.Site site,int count){
        return new L6ReturnEvidence.Victory(site,id(4),"d".repeat(32),id(7),id(8),id(9),
            count==1?List.of(id(1)):List.of(id(1),id(2)),11,12,WIN,WIN+300);
    }
    static L6ReturnEvidence.NativeSession session(Object listener,Object channel,int death){
        return new L6ReturnEvidence.NativeSession(PLAYER,listener,channel,WORLD,death);
    }
    static final L6ReturnEvidence.NativeSession OWN=session(LISTENER,CHANNEL,2);
    static final L6ReturnEvidence.NativeSession PARTNER=new L6ReturnEvidence.NativeSession(
        new Object(),new Object(),new Object(),WORLD,1);
    static L6ReturnEvidence.Tick tick(L6ReturnEvidence.Victory v,UUID who,int role,long at,
            L6ReturnEvidence.NativeSession prior,L6ReturnEvidence.NativeSession live,int stamp,boolean grounded,
            L6ReturnEvidence.Point pad,boolean authorized){
        return new L6ReturnEvidence.Tick(v,who,role,at,prior,live,authorized,stamp,grounded,pad);
    }
    static void run(L6ReturnEvidence.Site site,int owners){
        var v=victory(site,owners);
        var x=new L6ReturnEvidence(v);
        for(int n=1;n<=owners;n++){
            UUID p=id(n);
            var nativeSeat=n==1?OWN:PARTNER;
            eq(x.observe(tick(v,p,n,WIN,nativeSeat,nativeSeat,0,false,null,true)).isEmpty(),"A victory is not a qualified return");
            eq(x.observe(tick(v,p,n,WIN+10,nativeSeat,nativeSeat,0,true,site.exit,true)).isEmpty(),"No explicit controller stamp");
            eq(x.observe(tick(v,p,n,WIN+11,nativeSeat,nativeSeat,11,false,site.exit,true)).isEmpty(),"Airborne despite stamp");
            eq(x.observe(tick(v,p,n,WIN+12,nativeSeat,nativeSeat,11,true,site.witness,true)).isEmpty(),"Wrong local witness is not exit");
            var proof=x.observe(tick(v,p,n,WIN+13,nativeSeat,nativeSeat,11,true,site.exit,true)).orElseThrow();
            eq(proof.victory().equals(v)&&proof.owner().equals(p)&&proof.role()==n
                &&proof.observedAt()==WIN+13,"Exact post-victory world clock, actor and site");
            eq(x.observe(tick(v,p,n,WIN+14,nativeSeat,nativeSeat,11,true,site.exit,true)).isEmpty(),"No repeated observation");
        }
        eq(x.read().size()==owners,"Keep each of the original eligible roles");
        x.retire();eq(x.read().isEmpty(),"Retired observations removed");
        for(int mode=0;mode<9;mode++){
            var rejected=new L6ReturnEvidence(v);
            var foreign=victory(site==L6ReturnEvidence.Site.ICEGLASS?L6ReturnEvidence.Site.FULGAR:
                L6ReturnEvidence.Site.ICEGLASS,owners);
            UUID p=mode==0?id(5):id(1);
            long at=mode==4?WIN+2:mode==5?WIN-1:WIN;
            int role=mode==1?2:1;
            var state=tick(mode==2?foreign:v,p,role,at,OWN,mode==6?session(new Object(),CHANNEL,2):OWN,
                mode==3?11:0,false,null,mode!=7);
            eq(rejected.observe(state).isEmpty(),"Initial foreign/missing/pre-stamped result refuses "+mode);
            if(mode==8)rejected.revoke(id(1)); // network departure while pending
            eq(rejected.observe(tick(v,id(1),1,WIN+50,OWN,OWN,11,true,site.exit,true)).isEmpty(),
                "A failed initial segment cannot be retroactively adopted "+mode);
        }
        if(owners==2){
            var duplicate=new L6ReturnEvidence(v);
            duplicate.observe(tick(v,id(1),1,WIN,OWN,OWN,0,false,null,true));
            duplicate.observe(tick(v,id(2),2,WIN,OWN,OWN,0,false,null,true));
            eq(duplicate.observe(tick(v,id(2),2,WIN+5,OWN,OWN,11,true,site.exit,true)).isEmpty(),
                "Two owners cannot share the same native player and connection");
        }
        var changed=new L6ReturnEvidence(v);
        changed.observe(tick(v,id(1),1,WIN,OWN,OWN,0,false,null,true));
        var newSession=session(LISTENER,new Object(),2);
        eq(changed.observe(tick(v,id(1),1,WIN+4,newSession,newSession,11,true,site.exit,true)).isEmpty(),
            "Even a changed trusted lookup cannot replace the original confirmed channel");
        var clock=new L6ReturnEvidence(v);
        clock.observe(tick(v,id(1),1,WIN,OWN,OWN,0,false,null,true));
        clock.observe(tick(v,id(1),1,WIN+4,OWN,OWN,0,false,null,true));
        eq(clock.observe(tick(v,id(1),1,WIN+3,OWN,OWN,11,true,site.exit,true)).isEmpty(),"Clock reversal");
        eq(clock.observe(tick(v,id(1),1,WIN+5,OWN,OWN,11,true,site.exit,true)).isEmpty(),"Suspicious chronology is terminal");
        var expired=new L6ReturnEvidence(v);
        expired.observe(tick(v,id(1),1,WIN,OWN,OWN,0,false,null,true));
        eq(expired.observe(tick(v,id(1),1,v.expiresAt(),OWN,OWN,11,true,site.exit,true)).isEmpty(),"Closed victory window");
        System.out.println(site+" roles="+owners+" exact return and refusal cases passed");
    }
    interface Checked { void run() throws Exception; }
    static void denies(Checked checked)throws Exception{
        try{checked.run();}catch(IOException correct){return;}
        throw new AssertionError("Wrong original geometry input was accepted");
    }
    static void checkStarterPins(Path d)throws Exception{
        var moraine=d.resolve("moraine/Moraine-Intake-Geometry-Proof.json");
        var rooms=d.resolve("moraine/moraine_rooms.json");
        var back=d.resolve("moraine/moraine_return.json");
        var cinder=d.resolve("cinderline/Cinderline-Quarry-L3-Proof.json");
        var kiln=d.resolve("cinderline/Cinderline-Quarry-L3-Sparse-Job.json");
        var m=L6ReturnEvidence.Site.MORAINE;
        var c=L6ReturnEvidence.Site.CINDERLINE;
        var reed=d.resolve("reedglass/Reedglass-Sluice-L3-Proof.json");
        var reedJob=d.resolve("reedglass/Reedglass-Sluice-L3-Sparse-Job.json");
        var r=L6ReturnEvidence.Site.REEDGLASS;
        L6NativeReturn.verifyGeometryInputs(r,reed,reedJob);
        denies(()->L6NativeReturn.verifyGeometryInputs(r,reed,kiln));
        denies(()->L6NativeReturn.verifyGeometryInputs(r,cinder,reedJob));
        L6NativeReturn.verifyGeometryInputs(m,moraine,rooms,back);
        L6NativeReturn.verifyGeometryInputs(c,cinder,kiln);
        denies(()->L6NativeReturn.verifyGeometryInputs(m,moraine,rooms));
        denies(()->L6NativeReturn.verifyGeometryInputs(m,moraine,back,rooms));
        denies(()->L6NativeReturn.verifyGeometryInputs(m,moraine,rooms,kiln));
        denies(()->L6NativeReturn.verifyGeometryInputs(c,moraine,kiln));
        denies(()->L6NativeReturn.verifyGeometryInputs(c,cinder,kiln,back));
        System.out.println("Three exact L3 source contracts and seven fail-closed file mutations passed");
    }
    public static void main(String[] args)throws Exception{
        for(var s:L6ReturnEvidence.Site.values())for(int r=1;r<=(s==L6ReturnEvidence.Site.REEDGLASS?1:2);r++)run(s,r);
        try{
            victory(L6ReturnEvidence.Site.REEDGLASS,2);
            throw new AssertionError("Reedglass canonical solo path cannot be widened");
        }catch(IllegalArgumentException expected){}
        eq(L6NativeReturn.reviewedCandidateOnly(false,null,null,null,null)==null,"No implicit observer");
        if(args.length==1)checkStarterPins(Path.of(args[0]));
    }
}
