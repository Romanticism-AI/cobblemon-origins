package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.VulpixFoxfireSequence.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class VulpixFoxfireSequenceTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var eid=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var victim=new Object();var a=new V(2,64,0);var b=new V(3.4,64,0);var c=new V(4.8,64,0);
        class H implements Host {
            V blocked;boolean conflict,permit=true;Fire settled;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:vulpix",
                true,true,true,true),PlayerClass.MAGE,true,bond,life,room,new V(0,64,0),new V(0,64,0));}
            public boolean validVisibleGround(Scope z,V p,int t){return !p.equals(blocked);}
            public List<Enemy> exactArea(Scope z,List<V> points,double radius,int t){
                var e=new Enemy(eid,victim,room,b,true,true);
                var copy=conflict?new Enemy(eid,new Object(),room,b,true,true):e;
                return List.of(e,copy,new Enemy(UUID.randomUUID(),new Object(),room,new V(20,64,0),true,true));
            }
            public boolean resolveOnce(Fire x){if(permit)settled=x;return permit;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var v=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).finish(0,0).state()==State.OFF);
        check(v.begin(0,0,Skill.BRUSHFIRE,List.of(a,b,new V(4.81,64,0))).state()==State.REFUSED);
        check(v.begin(0,0,Skill.BRUSHFIRE,List.of(a,b,c)).value()==7);
        h.blocked=b;check(v.finish(7,0).state()==State.REFUSED);
        h.blocked=null;check(v.begin(7,1,Skill.BRUSHFIRE,List.of(a,b,c)).value()==14);check(v.finish(14,1).value()==134);
        check(v.begin(14,2,Skill.FOXFIRE,null).value()==26);h.conflict=true;check(v.finish(26,2).state()==State.REFUSED);
        h.conflict=false;h.permit=false;check(v.begin(26,3,Skill.FOXFIRE,null).value()==38);check(v.finish(38,3).state()==State.REFUSED);
        h.permit=true;h.blocked=b;check(v.begin(38,4,Skill.FOXFIRE,null).value()==50);check(v.finish(50,4).value()==1);
        check(h.settled.origins().equals(List.of(a,c))&&h.settled.radius()==2.2&&h.settled.percentB()==125&&h.settled.presentationTicks()==9);
        check(v.finish(50,4).state()==State.REFUSED);
        check(v.begin(390,5,Skill.FOXFIRE,null).value()==402);check(v.finish(402,5).value()==0&&h.settled.radius()==2);
        System.out.println("PASS Vulpix reviewed three-point geometry, exact overlap and once-only Foxfire plan");
    }
}
