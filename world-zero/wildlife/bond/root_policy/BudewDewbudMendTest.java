package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.BudewDewbudMend.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class BudewDewbudMendTest{
    static final UUID OWNER=UUID.randomUUID(),PET=UUID.randomUUID(),ALLY=UUID.randomUUID();
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),PET_OBJ=new Object(),
        ROOM=new Object(),LIFE=new Object(),PROFILE=new Object(),BOND=new Object(),REV=new Object(),FRIEND=new Object(),FRIEND_SESSION=new Object(),
        FRIEND_LIFE=new Object(),CONSENT=new Object(),RAY=new Object(),HP=new Object();
    static void ok(boolean b){if(!b)throw new AssertionError();}
    static Frame frame(int t,boolean self,boolean willing,Object revision,double range){
        var p=new Priest(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET_OBJ,t,OWNER,OWNER,OWNER,PET,"cobblemon:budew",true,true,true,true),
            PlayerClass.PRIEST,Affinity.GRASS,PET,BOND,LIFE,PROFILE,PARTY,revision,ROOM,new V(0,1,0),true);
        return new Frame(p,new Recipient(self?OWNER:ALLY,self?ACTOR:FRIEND,self?SESSION:FRIEND_SESSION,self?LIFE:FRIEND_LIFE,PARTY,revision,ROOM,
            self?null:CONSENT,new V(range,1,0),true,true,willing));
    }
    static final class Fixture implements Host{
        Frame f;int hp=8000,max=10000,h=1000,grants,actual;boolean blocked,uncertain;
        public Frame current(UUID owner,int t,Step step){return f;}
        public Ray ray(Frame x,int t){return new Ray(RAY,WORLD,ROOM,ACTOR,x.target().actor(),x.priest().eye(),x.target().contact(),t,!blocked,true);}
        public Health health(Frame x,int t){return new Health(HP,x.target().actor(),x.target().life(),t,hp,max,h);}
        public Commit healOnce(Plan p){grants++;actual=p.heal();if(uncertain)throw new IllegalStateException();return Commit.APPLIED;}
    }
    public static void main(String[] args)throws Exception{
        var root=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);var h=new Fixture();
        var p=BudewDewbudMend.candidateOnly(true,root,SERVER,OWNER,h,catalog);
        h.f=frame(0,false,false,REV,10);ok(p.cast(0,0,Step.AIM).state()==State.STALE);
        h.f=frame(1,false,true,REV,10.01);ok(p.cast(1,1,Step.AIM).state()==State.STALE);
        h.f=frame(2,false,true,REV,10);ok(p.cast(2,2,Step.AIM).state()==State.WINDUP);
        h.f=frame(7,false,true,new Object(),10);ok(p.cast(3,7,Step.FINISH).state()==State.STALE&&h.grants==0);
        h.f=frame(8,false,true,REV,10);ok(p.cast(4,8,Step.AIM).state()==State.WINDUP);
        h.f=frame(13,false,true,REV,10);ok(p.cast(5,13,Step.FINISH).healed()==820&&h.grants==1);
        h.f=frame(172,true,false,REV,0);ok(p.cast(6,172,Step.AIM).state()==State.NOT_READY);
        h.f=frame(173,true,false,REV,0);ok(p.cast(7,173,Step.AIM).state()==State.WINDUP);
        h.hp=9500;h.f=frame(178,true,false,REV,0);ok(p.cast(8,178,Step.FINISH).healed()==500&&h.grants==2);
        h.hp=10000;h.f=frame(338,true,false,REV,0);ok(p.cast(9,338,Step.AIM).state()==State.WINDUP);
        h.f=frame(343,true,false,REV,0);ok(p.cast(10,343,Step.FINISH).state()==State.EMPTY&&h.grants==2);
        ok(amount(1000,true,10000)==580&&amount(1000,false,10000)==820);
        System.out.println("PASS F035 Dewbud Mend exact direct party/self 5t cast, 160t cooldown, consent/revision/LOS, .82/.58H and missing-HP cap");
    }
}
