package origins.hushstone.abra;

import java.util.List;

/** One hurried approach may start a very short avoidance, never a hostile action. */
final class AbraSpaceDecision {
    static final int Y=88;
    static final List<Cell> ROUTE=List.of(new Cell(-1956,-611,"minecraft:calcite"),
        new Cell(-1956,-610,"minecraft:calcite"),new Cell(-1957,-610,"minecraft:calcite"),
        new Cell(-1957,-609,"minecraft:andesite"));
    record Cell(int x,int z,String material){}
    record Point(double x,double y,double z){
        boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}
        double horizontal(Point p){return Math.hypot(x-p.x,z-p.z);}
    }
    record Frame(int tick,Point visitor,Point abra,boolean sprinting,boolean crouched,boolean contact){}
    enum Action { WAIT, WITHDRAW, RETIRE }
    private static final int MAX_ACTIVE=41;
    private Frame last;
    private int quick,began=-1;
    private boolean retired;
    Action sample(Frame f){
        if(retired||f==null||f.tick()<0||f.tick()>Integer.MAX_VALUE-MAX_ACTIVE
                ||f.visitor()==null||f.abra()==null||!f.visitor().finite()||!f.abra().finite()
                ||(last!=null&&f.tick()<last.tick()))return retire();
        if(last!=null&&f.tick()==last.tick())return Action.WAIT;
        var before=last;last=f;
        if(began>=0){
            if(before==null||f.tick()!=before.tick()+1||!f.contact()||f.tick()>=began+MAX_ACTIVE)return retire();
            return Action.WITHDRAW;
        }
        boolean first=before!=null&&before.tick()+1==f.tick()&&before.contact()&&before.sprinting()&&!before.crouched()
            &&index(before.abra())==0&&index(f.abra())==0;
        if(!first||!f.contact()||!f.sprinting()||f.crouched()){quick=0;return Action.WAIT;}
        double shift=f.visitor().horizontal(before.visitor());
        double closed=before.visitor().horizontal(f.abra())-f.visitor().horizontal(f.abra());
        quick=shift>=.08&&shift<=.43&&closed>=.055?quick+1:0;
        if(quick<4)return Action.WAIT;
        began=f.tick();return Action.WITHDRAW;
    }
    private Action retire(){retired=true;return Action.RETIRE;}
    static int index(Point p){
        if(p==null||!p.finite()||Math.abs(p.y()-Y)>.12)return -1;
        for(int i=0;i<ROUTE.size();i++){
            var c=ROUTE.get(i);
            if((int)Math.floor(p.x())==c.x()&&(int)Math.floor(p.z())==c.z())return i;
        }
        return -1;
    }
    static boolean contact(Point visitor,Point p){
        if(visitor==null||!visitor.finite()||index(p)<0||visitor.x()< -1957||visitor.x()>=-1950
                ||visitor.z() < -619||visitor.z()>=-613||visitor.y()<87.8||visitor.y()>91.1)return false;
        double distance=visitor.horizontal(p);
        return distance>=3.5&&distance<=10;
    }
    static boolean away(Point visitor,Point p,Cell to,boolean starting){
        if(!contact(visitor,p)||to==null||!ROUTE.contains(to))return false;
        double dx=to.x()+.5-p.x(),dz=to.z()+.5-p.z(),ax=p.x()-visitor.x(),az=p.z()-visitor.z();
        return ax*dx+az*dz>=0&&(!starting||(ax+dx)*(ax+dx)+(az+dz)*(az+dz)>=ax*ax+az*az+.35);
    }
}
