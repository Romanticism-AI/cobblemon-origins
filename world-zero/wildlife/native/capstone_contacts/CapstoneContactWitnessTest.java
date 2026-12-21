package origins.nativeproof.capstonecontacts;
import java.util.*;

final class CapstoneContactWitnessTest {
    static UUID u(long n){return new UUID(0,n);}
    static void need(boolean p,String s){if(!p)throw new AssertionError(s);}
    static CapstoneContactWitness.Victory lease(CapstoneContactWitness.Site s,UUID faction){
        return new CapstoneContactWitness.Victory(s,u(4),"a".repeat(32),u(5),u(6),faction,List.of(u(1),u(2)),8,9,
            1L<<33,(1L<<33)+200);
    }
    static CapstoneContactWitness.Seen contact(CapstoneContactWitness.Victory v,int role,long tick,int fault){
        var s=v.site();
        return new CapstoneContactWitness.Seen(v,fault==1?u(3):u(role),tick,
            s.pads.get(fault==2?2-role:role-1),fault==3?s.base:s.contact,
            fault==4?s.base:s.contact,fault!=5,fault!=6,fault!=7,fault!=8,fault!=9,fault!=10,fault!=11);
    }
    public static void main(String[] args)throws Exception{
        for(var site:CapstoneContactWitness.Site.values()){
            var v=lease(site,u(7));
            var model=new CapstoneContactWitness(v);
            for(int bad=1;bad<=11;bad++)need(model.observe(contact(v,1,v.start()+1,bad)).isEmpty(),"fault "+bad);
            need(model.observe(contact(lease(site,u(99)),1,v.start()+1,0)).isEmpty(),"same-faction original lease");
            var other=site==CapstoneContactWitness.Site.WHITEOUT?CapstoneContactWitness.Site.THUNDERHEAD:CapstoneContactWitness.Site.WHITEOUT;
            need(model.observe(contact(lease(other,u(7)),1,v.start()+1,0)).isEmpty(),"foreign capstone");
            need(model.observe(contact(v,1,v.start()-1,0)).isEmpty(),"pre-victory");
            need(model.observe(contact(v,1,v.expires(),0)).isEmpty(),"expired");
            var one=model.observe(contact(v,1,v.start()+2,0)).orElseThrow();
            need(model.observe(contact(v,1,v.start()+3,0)).isEmpty(),"same owner replay");
            need(model.observe(contact(v,2,v.start()+1,0)).isEmpty(),"reversed clock");
            var two=model.observe(contact(v,2,v.start()+4,0)).orElseThrow();
            need(!one.owner().equals(two.owner())&&one.role()==1&&two.role()==2,"two original roles");
            need(model.observations().equals(List.of(one,two)),"exact samples retained");
            model.retire();need(model.observations().isEmpty(),"retired proposal");
            need(CapstoneContactAction.reviewedCandidateOnly(false,null,null,null,null)==null,"unregistered default off");
            System.out.println(site+" exact two role/faction contact proposal and 16 refusals PASS");
        }
    }
}
