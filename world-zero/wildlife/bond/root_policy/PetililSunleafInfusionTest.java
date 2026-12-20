package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PetililSunleafInfusion.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class PetililSunleafInfusionTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var ally=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var target=new Object();var ts=new Object();
        class H implements Host{
            boolean combat=true,effective=true,noEcho=true,consent=true,permit=true;UUID id=UUID.randomUUID();Plan result;Object live=life;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:petilil",
                true,true,true,true),PlayerClass.PRIEST,true,bond,live,room,new V(0,64,0),100,combat);}
            public Action completedAction(Scope a,int t){return new Action(id,p,room,t,true,effective,noEcho);}
            public Ally exactRecipient(Scope a,UUID u,int t){return new Ally(ally,target,room,ts,new V(10,64,0),true,consent,1,100);}
            public boolean settleOnce(Plan x){if(permit)result=x;return permit;}
            void fresh(){id=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).action(0).state()==State.OFF);
        h.combat=false;check(a.action(0).state()==State.REFUSED);
        h.combat=true;h.effective=false;check(a.action(0).state()==State.REFUSED);
        h.effective=true;h.noEcho=false;check(a.action(0).state()==State.REFUSED);
        h.noEcho=true;check(a.action(0).value()==1);check(a.action(60).state()==State.REFUSED);
        h.fresh();check(a.action(60).value()==2);h.fresh();check(a.action(120).value()==3);
        h.fresh();check(a.action(180).value()==3);
        check(a.begin(180,0,ally).value()==192);h.consent=false;check(a.finish(192,0).state()==State.REFUSED);
        h.consent=true;h.permit=false;check(a.begin(192,1,ally).value()==204);check(a.finish(204,1).state()==State.REFUSED);
        h.permit=true;check(a.begin(204,2,ally).value()==216);check(a.finish(216,2).value()==180);
        check(h.result.grains()==3&&h.result.expires()==316);check(a.finish(216,2).state()==State.REFUSED);
        h.fresh();check(a.action(217).state()==State.REFUSED);check(a.action(240).value()==1);
        check(a.begin(588,3,ally).value()==600);check(a.finish(600,3).value()==75&&h.result.grains()==0);
        System.out.println("PASS Petilil real effective allied-combat Grain and exact capped Infusion");
    }
}
