package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativePiplupTideSlideWriter.*;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;

public final class NativePiplupTideSlideWriterTest {
    static void require(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativePiplupTideSlideWriter.candidateOnly(false,null,null,null,null,null,null,null);
        require(off.begin(new Object(),0,Input.LEFT)==Result.OFF);
        require(off.finish(new Object(),7)==Result.OFF&&!off.recovering(7));
        var session=new Object();var life=new Object();var profile=new Object();var bond=new Object();
        var room=new Object();var id=UUID.randomUUID();var box=new Box(-12,60,-12,12,72,12);
        var scope=new Scope(session,life,profile,bond,id,Affinity.WATER,room,box,true,true);
        require(scope.same(new Scope(session,life,profile,bond,id,Affinity.WATER,room,box,true,true)));
        require(!scope.same(new Scope(new Object(),life,profile,bond,id,Affinity.WATER,room,box,true,true)));
        require(!scope.same(new Scope(session,life,new Object(),bond,id,Affinity.WATER,room,box,true,true)));
        require(!scope.same(new Scope(session,life,profile,new Object(),id,Affinity.WATER,room,box,true,true)));
        require(!scope.same(new Scope(session,life,profile,bond,id,Affinity.OTHER,room,box,true,true)));
        require(!scope.same(new Scope(session,life,profile,bond,id,Affinity.WATER,room,box,false,true)));
        require(!scope.same(new Scope(session,life,profile,bond,id,Affinity.WATER,room,box,true,false)));
        require(!scope.same(new Scope(session,life,profile,bond,id,Affinity.WATER,new Object(),box,true,true)));
        require(!scope.same(new Scope(session,life,profile,bond,id,Affinity.WATER,room,new Box(-11,60,-12,12,72,12),true,true)));
        require(arrived(new V(4,65,0),new V(4,65,0)));
        require(!arrived(new V(4,65,0),new V(4,65.0001,0)));
        require(!arrived(new V(4,65,0),new V(Double.NaN,65,0)));
        require(!arrived(null,new V(4,65,0)));
        require(CAST==7&&DISTANCE==4&&COOLDOWN==260&&RECOVERY==9);
        System.out.println("PASS typed private Tide Slide scope, stale profile/affinity/room, native readback and OFF writer boundaries");
    }
}
