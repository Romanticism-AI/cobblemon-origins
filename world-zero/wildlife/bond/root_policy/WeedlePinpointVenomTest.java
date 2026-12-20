package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.WeedlePinpointVenom.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class WeedlePinpointVenomTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var server=new Object();var w=new Object();
        var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var body=new Object();
        class H implements Host{
            UUID hit=UUID.randomUUID();boolean hostile=true,seen=true;double range=2.5;Object victim=body;Impact decision=Impact.ACTUAL_DIRECT_HIT;
            public Scope scope(UUID u0,int t){return new Scope(new Read(server,w,p,ses,party,pk,t,u,u,u,pid,"cobblemon:weedle",
                true,true,true,true),PlayerClass.ROGUE,true,bond,life,room,new V(0,64,0));}
            public Enemy first(Scope s,int t){return new Enemy(id,victim,room,new V(range,64,0),true,true,seen);}
            public Impact executeOnce(Shot a,Skill k){if(k==Skill.STING)check(a.percentB()==92);return decision;}
            public Wound exactPostDamage(Scope s,int t){return new Wound(hit,new Object(),first(s,t),p,t,hostile);}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,server,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).retaliate(0).state()==State.OFF);
        h.hostile=false;check(a.retaliate(0).state()==State.REFUSED);h.hostile=true;
        h.range=2.51;check(a.retaliate(0).state()==State.REFUSED);h.range=2.5;
        h.seen=false;check(a.retaliate(0).value()==1);check(a.begin(0,0,Skill.STING).state()==State.REFUSED);
        h.seen=true;check(a.begin(0,0,Skill.STING).value()==3);check(a.finish(3,0).value()==2);
        check(a.begin(83,1,Skill.STING).value()==86);check(a.finish(86,1).value()==3);
        check(a.begin(86,2,Skill.PINPOINT).value()==93);h.decision=Impact.REFUSED;check(a.finish(93,2).state()==State.REFUSED);
        h.decision=Impact.ACTUAL_DIRECT_HIT;check(a.begin(93,3,Skill.PINPOINT).value()==100);check(a.finish(100,3).value()==185);
        check(a.finish(100,3).state()==State.REFUSED);check(a.retaliate(200).state()==State.REFUSED);
        h.hit=UUID.randomUUID();check(a.retaliate(200).value()==1);
        check(a.begin(400,4,Skill.PINPOINT).value()==407);check(a.finish(407,4).value()==110);
        var b=candidateOnly(true,roots,server,u,h,cat);
        check(b.retaliate(0).value()==1);h.victim=new Object();
        check(b.begin(0,0,Skill.PINPOINT).value()==7);check(b.finish(7,0).value()==110);
        System.out.println("PASS Weedle exact passive and own per-target capped Venom");
    }
}
