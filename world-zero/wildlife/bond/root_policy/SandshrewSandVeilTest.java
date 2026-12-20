package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SandshrewSandVeil.*;
public final class SandshrewSandVeilTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();var se=new Object();
        var party=new Object();var pk=new Object();var role=new Object();var room=new Object();var life=new Object();var bond=new Object();
        var foe=new Object();
        class H implements Host{
            UUID curl=UUID.randomUUID(),hit=UUID.randomUUID(),block=UUID.randomUUID();
            boolean guard=true,auth=true,ordinary=true,other,permit=true;int prevented=3;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,
                "cobblemon:sandshrew",true,true,true,true),role,room,life,bond,true);}
            public boolean currentlyReservedGuardian(Scope s,int t){return guard;}
            public Block exactSettledCurlBlock(Scope s,int t){return new Block(curl,block,p,foe,room,t,prevented,auth);}
            public Hit pendingIncoming(Scope s,int t){return new Hit(hit,new Object(),foe,p,room,t,true,ordinary,other,100);}
            public boolean reduceOnce(Reduction r){check(r.percent()==18);return permit;}
            void fresh(){hit=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).blocked(0).state()==State.OFF);
        h.guard=false;check(a.blocked(0).state()==State.REFUSED);h.guard=true;
        h.auth=false;check(a.blocked(0).state()==State.REFUSED);h.auth=true;
        h.prevented=0;check(a.blocked(0).state()==State.REFUSED);h.prevented=3;
        check(a.blocked(0).value()==100);h.hit=h.block;check(a.protect(0).state()==State.REFUSED);
        h.fresh();h.ordinary=false;check(a.protect(1).state()==State.BASE);h.ordinary=true;
        h.fresh();h.other=true;check(a.protect(2).state()==State.BASE);h.other=false;
        h.fresh();h.permit=false;check(a.protect(3).state()==State.REFUSED);
        h.permit=true;check(a.protect(3).state()==State.REFUSED);h.fresh();
        check(a.protect(4).value()==18);h.fresh();check(a.protect(5).state()==State.BASE);
        check(a.blocked(179).state()==State.REFUSED);check(a.blocked(180).state()==State.REFUSED);
        h.curl=UUID.randomUUID();h.block=UUID.randomUUID();check(a.blocked(180).value()==280);
        h.fresh();check(a.protect(280).state()==State.BASE);
        System.out.println("PASS Sandshrew exact settled Curl and one subsequent scoped Plating");
    }
}
