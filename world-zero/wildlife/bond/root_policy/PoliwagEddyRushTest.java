package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PoliwagEddyRush.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class PoliwagEddyRushTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();var r=new Object();
        var session=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();var fighter=new Object();
        class H implements Host{
            UUID cast=UUID.randomUUID(),id=UUID.randomUUID();double range=2.8;Band band=Band.POUND;
            Object actor=fighter;boolean water=true,permit=true,damage=true;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pid,"cobblemon:poliwag",
                true,true,true,true),PlayerClass.WARRIOR,true,bond,life,r,new V(0,64,0),new V(1,0,0));}
            public Hit exactSettledCast(Scope a,int t){return new Hit(cast,p,r,t,range,band,damage);}
            public Incoming exactIncomingWater(Scope a,int t){return new Incoming(id,actor,p,r,t,water,100);}
            public boolean mitigateWaterOnce(Scope a,Incoming x,int amount){check(amount==20);return permit;}
            public boolean rushOnce(Rush x){check(x.length()==4.5&&x.width()==1.7);return permit;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).hit(0).state()==State.OFF);
        check(a.hit(0).state()==State.REFUSED);h.band=Band.WATER_GUN;h.range=4.5;
        check(a.hit(1).state()==State.REFUSED);
        h.cast=UUID.randomUUID();h.range=4.49;check(a.hit(1).state()==State.REFUSED);
        h.range=4.5;check(a.hit(1).value()==1);
        check(a.protect(160).state()==State.REFUSED);
        h.water=false;check(a.protect(161).state()==State.REFUSED);h.water=true;
        h.actor=p;check(a.protect(161).state()==State.REFUSED);h.actor=fighter;
        check(a.protect(161).value()==2);
        check(a.begin(161,0).value()==172);h.permit=false;check(a.finish(172,0).state()==State.REFUSED);
        h.permit=true;check(a.begin(172,1).value()==183);check(a.finish(183,1).value()==201);
        check(a.finish(183,1).state()==State.REFUSED);
        check(a.protect(321).state()==State.REFUSED);h.id=UUID.randomUUID();check(a.protect(321).value()==1);
        check(a.begin(523,2).value()==534);check(a.finish(534,2).value()==145);
        System.out.println("PASS Poliwag alternate exact range and shared Water mitigation Eddy cooldown");
    }
}
