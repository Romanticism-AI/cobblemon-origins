package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.LotadLeafRill.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class LotadLeafRillTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pkid=UUID.randomUUID();var a=UUID.randomUUID();var b=UUID.randomUUID();var c=UUID.randomUUID();
        var s=new Object();var w=new Object();var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();
        var life=new Object();var bond=new Object();var room=new Object();var aa=new Object();var bb=new Object();var cc=new Object();
        var eye=new V(0,64,0);var center=new V(9,64,0);
        class H implements Host {
            boolean consent=true,others=true,dupe;Object active=life;Transfer last;
            Recipient r(UUID x,Object body,int missing,boolean accepted){return new Recipient(x,body,room,center,true,true,true,accepted,missing);}
            public Scope scope(UUID owner,int t){return new Scope(new Read(s,w,p,ses,party,pk,t,u,u,u,pkid,"cobblemon:lotad",
                true,true,true,true),PlayerClass.PRIEST,true,bond,active,room,eye,100);}
            public boolean validPoint(Scope o,V p,int t){return true;}
            public Recipient aimed(Scope o,UUID x,int t){return r(a,aa,90,consent);}
            public List<Recipient> lilyAllies(Scope o,V pos,int t){
                var e=r(b,bb,100,true);var f=r(c,cc,300,true);
                return dupe?List.of(e,e):others?List.of(f,r(a,aa,90,consent),e):List.of(r(b,bb,0,true),r(c,cc,300,false));
            }
            public boolean settleExactOnce(Transfer x){last=x;return true;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var l=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).finish(0,1).state()==State.OFF);
        check(l.begin(0,1,Skill.LILY,center,null).amount()==7);check(l.finish(7,1).amount()==207);
        check(l.begin(8,2,Skill.RILL,null,b).state()==State.REFUSED);
        check(l.begin(8,2,Skill.RILL,null,a).amount()==14);
        h.consent=false;check(l.finish(14,2).state()==State.REFUSED&&h.last==null);
        h.consent=true;check(l.begin(14,3,Skill.RILL,null,a).amount()==20);
        check(l.finish(20,3).amount()==85&&!h.last.permitEcho());
        check(h.last.exactShares().getFirst().effective()==65&&h.last.exactShares().stream().anyMatch(x->x.target().id().equals(b)&&x.effective()==5)
            &&h.last.exactShares().stream().anyMatch(x->x.target().id().equals(c)&&x.effective()==15));
        check(l.finish(20,3).state()==State.REFUSED);check(l.begin(139,4,Skill.RILL,null,a).state()==State.REFUSED);
        check(l.begin(140,4,Skill.RILL,null,a).amount()==146);
        h.dupe=true;check(l.finish(146,4).state()==State.REFUSED);
        h.dupe=false;h.others=false;check(l.begin(146,5,Skill.RILL,null,a).amount()==152);
        check(l.finish(152,5).amount()==85&&h.last.exactShares().size()==1);
        check(l.begin(272,6,Skill.RILL,null,a).amount()==278);h.active=new Object();
        check(l.finish(278,6).state()==State.REFUSED);
        System.out.println("PASS Lotad exact proportional and bounded atomic Leaf Rill");
    }
}
