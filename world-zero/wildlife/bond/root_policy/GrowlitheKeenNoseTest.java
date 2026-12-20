package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.GrowlitheKeenNose.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class GrowlitheKeenNoseTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();
        var server=new Object();var w=new Object();var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();
        var bond=new Object();var life=new Object();var room=new Object();var body=new Object();var visible=new V(13,64,0);
        class H implements Host{
            UUID event=UUID.randomUUID();Object visibleBody=body;Sight sight=Sight.VISIBLE;
            V pos=visible;double range=14;boolean real=true,concealed;
            public Scope scope(UUID a,int t){return new Scope(new Read(server,w,p,ses,party,pk,t,u,u,u,pid,"cobblemon:growlithe",
                true,true,true,true),PlayerClass.HUNTER,true,bond,life,room,new V(0,64,0));}
            public Hit exactDirectHit(Scope s,int t){return new Hit(event,p,new Enemy(id,body,room,new V(range,64,0),true,true,!concealed),t,real,true);}
            public Observation sightWithoutHiddenCoordinates(Scope s,UUID target,int t){return new Observation(id,visibleBody,room,t,sight,pos);}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,server,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).observe(0).state()==State.OFF);
        check(a.observe(0).state()==State.NONE);
        h.range=14.01;check(a.hit(0).state()==State.REFUSED);h.range=14;
        h.concealed=true;check(a.hit(0).state()==State.REFUSED);h.concealed=false;check(a.hit(0).state()==State.ARMED);
        check(a.observe(1).state()==State.VISIBLE&&a.observe(1).position()==null);
        h.sight=Sight.OCCLUDED;h.pos=null;
        var shown=a.observe(2);check(visible.equals(shown.position())&&shown.expires()==52);
        check(visible.equals(a.observe(51).position()));check(a.observe(52).state()==State.NONE);
        h.event=UUID.randomUUID();check(a.hit(139).state()==State.REFUSED);check(a.hit(140).state()==State.ARMED);
        h.pos=new V(40,64,0);check(a.observe(140).state()==State.REFUSED);check(a.observe(141).state()==State.NONE);
        h.event=UUID.randomUUID();check(a.hit(280).state()==State.ARMED);
        h.pos=null;h.visibleBody=new Object();check(a.observe(281).state()==State.REFUSED);
        h.event=UUID.randomUUID();h.visibleBody=body;check(a.hit(420).state()==State.ARMED);
        check(a.observe(421).state()==State.LAST_BEARING);
        h.sight=Sight.VISIBLE;h.pos=visible;check(a.observe(422).state()==State.VISIBLE);
        h.sight=Sight.OCCLUDED;h.pos=null;check(a.observe(423).state()==State.NONE);
        System.out.println("PASS Growlithe immutable last sight, no hidden coordinate and exact cooldown");
    }
}
