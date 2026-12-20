package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.CherubiFruitMend.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class CherubiFruitMendTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var a=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var victim=new Object();var ts=new Object();
        class H implements Host{
            boolean fight,day,consent=true,permit=true;Object currentLife=life,enemy=new Object();Plan latest;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,ses,party,pk,t,u,u,u,pid,"cobblemon:cherubi",
                true,true,true,true),PlayerClass.PRIEST,true,bond,currentLife,room,new V(0,64,0),100);}
            public Ally exactRecipient(Scope s,UUID target,int t){return new Ally(a,victim,room,ts,new V(11,64,0),true,consent,1,201);}
            public Fight currentFight(Scope s,int t){return new Fight(p,room,t,enemy,fight,day);}
            public boolean settleOnce(Plan x){if(permit)latest=x;return permit;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var x=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).tick(0).state()==State.OFF);
        check(x.tick(0).value()==0);check(x.tick(200).value()==0);
        h.fight=true;for(int t=201;t<321;t++){h.day=t>202;check(x.tick(t).value()==0);}
        check(x.tick(321).value()==1);
        check(x.begin(322,0,a).value()==326);
        for(int t=323;t<326;t++)check(x.tick(t).value()==1);
        h.consent=false;check(x.finish(326,0).state()==State.REFUSED);
        h.consent=true;check(x.begin(326,1,a).value()==330);
        for(int t=327;t<330;t++)check(x.tick(t).value()==1);
        h.permit=false;check(x.finish(330,1).state()==State.REFUSED);check(x.tick(330).value()==1);
        h.permit=true;check(x.begin(330,2,a).value()==334);check(x.finish(334,2).value()==105&&h.latest.consumesReserve());
        check(x.tick(334).value()==0);check(x.tick(600).value()==0);
        for(int t=601;t<680;t++)check(x.tick(t).value()==0);
        check(x.tick(680).value()==1);h.fight=false;check(x.tick(839).value()==1);check(x.tick(840).value()==0);
        h.currentLife=new Object();check(x.begin(841,3,a).value()==845);check(x.finish(845,3).value()==78&&!h.latest.consumesReserve());
        System.out.println("PASS Cherubi exact encounter clock, daylight snapshot and capped Fruit Mend");
    }
}
