package origins.partybond.root;
import java.util.concurrent.atomic.AtomicBoolean;
import static origins.partybond.root.RogueSidestepPractice.*;
public final class RogueSidestepPracticeTest{
    private static void require(boolean o){if(!o)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var p=new V(X,Y,Z);
        Ground open=new Ground(){
            public boolean column(int x,int z){return x>=-1177&&x<=-1175&&z>=-503&&z<=-501;}
            public boolean open(Box b){return b.x0()>=-1177&&b.x1()<=-1174&&b.z0()>=-503&&b.z1()<=-500;}
        };
        require(!PrivateRogueSidestepTrigger.mounted());
        PrivateRogueSidestepTrigger.observedVanillaSet(null,null,null,1,1);
        require(PrivateRogueSidestepTrigger.arm(true,null,null,null,null)==null);
        require(Variant.pick(0)==null&&Variant.pick(1).cooldown==55&&Variant.pick(2).cooldown==90);
        require(path(p,0,1,Variant.SHORT,open).to().equals(new V(X+.625,Y,Z)));
        require(path(p,0,2,Variant.LONG,open).to().equals(new V(X-1,Y,Z)));
        require(path(p,90,1,Variant.LONG,open).to().equals(new V(X,Y,Z+1)));
        require(path(p,90,2,Variant.SHORT,open).to().equals(new V(X,Y,Z-.625)));
        require(path(new V(X+.121,Y,Z),0,1,Variant.SHORT,open)==null);
        require(path(p,Float.NaN,1,Variant.SHORT,open)==null&&path(p,0,3,Variant.SHORT,open)==null);
        Ground longEnd=new Ground(){
            public boolean column(int x,int z){return open.column(x,z);}
            public boolean open(Box b){return open.open(b)&&b.x1()<X+.875+SKIN;}
        };
        require(path(p,0,1,Variant.SHORT,longEnd)!=null&&path(p,0,1,Variant.LONG,longEnd)==null);
        Ground missingSupport=new Ground(){
            public boolean column(int x,int z){return open.column(x,z)&&x!=-1177;}
            public boolean open(Box b){return true;}
        };
        require(path(p,0,1,Variant.SHORT,missingSupport)!=null&&path(p,0,2,Variant.SHORT,missingSupport)==null);
        for(int yaw=-720;yaw<=720;yaw++)for(int dir=1;dir<=2;dir++)require(path(p,yaw,dir,Variant.LONG,open)!=null);
        var w=new Window(10);var cross=new AtomicBoolean(true);
        var other=Thread.ofPlatform().start(()->cross.set(w.take(10,1,1,true,0)));other.join();require(!cross.get());
        require(!w.take(9,1,1,true,0)&&!w.take(10,1,2,true,0)&&!w.take(10,1,1,false,0)&&!w.take(10,1,1,true,1));
        require(w.take(10,1,1,true,0)&&!w.take(10,2,2,true,0)&&w.tick(10,55)==55&&w.tick(11,55)==54&&w.tick(11,54)==54);
        int cd=54;for(int i=12;i<=65;i++)cd=w.tick(i,cd);require(cd==0&&w.take(66,2,2,true,0)&&w.tick(66,90)==90);
        w.close();require(!w.take(166,2,2,true,0)&&w.tick(167,90)==90);
        System.out.println("Rogue: OFF closure + A/B both directions, 2882 yaw paths, swept obstruction, support, stale/reentrant and cooldown controls passed");
    }
}
