package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PsyduckHeadacheProposal.*;
public final class PsyduckHeadacheProposalTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var foe=new Object();var role=new Object();
        class H implements Host{
            Object attacker=foe;UUID event=UUID.randomUUID();boolean guardian=true,visible=true,ordinary=true,permit=true;
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:psyduck",
                true,true,true,true),role,life,bond,room,true);}
            public boolean currentReservedGuardian(Scope s,int t){return guardian;}
            public Damage exactIncoming(Scope s,int t,boolean prior){return new Damage(event,new Object(),
                new Enemy(id,attacker,room,visible),p,t,100,ordinary,prior);}
            public boolean preventExactOnce(Plan p){return p.reduction()==18&&permit;}
            void fresh(){event=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=proposalOnly(true,roots,s,u,h,cat);
        check(proposalOnly(false,null,null,null,null,null).damage(0).state()==State.OFF);
        h.guardian=false;check(a.damage(0).state()==State.REFUSED);h.guardian=true;
        h.ordinary=false;check(a.damage(0).state()==State.REFUSED);h.ordinary=true;
        check(a.damage(0).state()==State.FIRST);check(a.damage(1).state()==State.REFUSED);
        h.fresh();h.attacker=new Object();check(a.damage(1).state()==State.FIRST);
        h.fresh();h.attacker=foe;check(a.damage(2).state()==State.FIRST);h.fresh();check(a.damage(3).value()==103);
        check(a.begin(3,0).value()==7);check(a.finish(7,0).value()==67);
        h.fresh();h.attacker=new Object();check(a.defend(8).state()==State.BASE);h.attacker=foe;
        h.fresh();h.permit=false;check(a.defend(9).state()==State.REFUSED);
        h.permit=true;check(a.defend(9).state()==State.REFUSED);h.fresh();check(a.defend(10).value()==18);
        h.fresh();check(a.defend(11).state()==State.BASE);check(a.damage(246).state()==State.REFUSED);check(a.damage(247).state()==State.FIRST);
        h.fresh();check(a.damage(327).state()==State.FIRST);
        System.out.println("PASS separate unapproved Psyduck exact reactive tank feasibility");
    }
}
