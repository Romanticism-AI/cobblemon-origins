package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.FuecocoFurnaceChorus.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class FuecocoFurnaceChorusTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();var r=new Object();
        var session=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        class H implements Host{
            UUID cast=UUID.randomUUID();Move move=Move.SYLLABLE;boolean actual=true,echo,permit=true;Object actor=p,live=life;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pid,"cobblemon:fuecoco",
                true,true,true,true),PlayerClass.MAGE,true,bond,live,r,new V(0,64,0),new V(1,0,0));}
            public Hit exactSettledCast(Scope a,int t){return new Hit(cast,actor,r,move,t,actual,echo);}
            public boolean chorusOnce(Chorus x){check(x.length()==8&&x.width()==2.5);return permit;}
            void fresh(Move m){cast=UUID.randomUUID();move=m;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).hit(0).state()==State.OFF);
        h.actor=new Object();check(a.hit(0).state()==State.REFUSED);h.actor=p;check(a.hit(0).value()==1);
        h.move=Move.ARC;check(a.hit(1).state()==State.REFUSED);
        h.fresh(Move.SYLLABLE);check(a.hit(1).state()==State.REFUSED);
        h.fresh(Move.ARC);h.echo=true;check(a.hit(1).state()==State.REFUSED);h.echo=false;check(a.hit(1).value()==2);
        h.fresh(Move.REST);check(a.hit(2).state()==State.REFUSED);
        check(a.begin(2,0).value()==15);h.permit=false;check(a.finish(15,0).state()==State.REFUSED);
        h.permit=true;check(a.begin(15,1).value()==28);check(a.finish(28,1).value()==165);
        check(a.finish(28,1).state()==State.REFUSED);
        h.fresh(Move.CHORUS);check(a.hit(29).state()==State.REFUSED);
        h.fresh(Move.SYLLABLE);check(a.hit(30).value()==1);
        check(a.begin(367,2).state()==State.REFUSED);check(a.begin(368,2).value()==381);check(a.finish(381,2).value()==125);
        var b=candidateOnly(true,roots,s,u,h,cat);
        h.fresh(Move.ARC);check(b.hit(0).value()==1);check(b.begin(1,0).value()==14);
        h.live=new Object();check(b.finish(14,0).state()==State.REFUSED);
        System.out.println("PASS Fuecoco distinct successful fire ability rhythm and exact Chorus");
    }
}
