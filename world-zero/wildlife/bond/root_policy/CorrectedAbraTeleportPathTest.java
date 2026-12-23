package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.TideSlidePolicy.*;
final class CorrectedAbraTeleportPathTest{
 private static int checks;private static void ok(boolean a){checks++;if(!a)throw new AssertionError("F007 path "+checks);}
 private record Cell(int x,int y,int z){}
 private static final class GroundFixture implements Ground{
  final Set<Cell> holes=new HashSet<>(),walls=new HashSet<>();boolean loaded=true;double collisionX=Double.POSITIVE_INFINITY;
  public boolean loaded(int x,int z){return loaded;}public boolean drySupport(int x,int y,int z){return !holes.contains(new Cell(x,y,z));}
  public boolean dryAir(int x,int y,int z){return !walls.contains(new Cell(x,y,z));}
  public boolean collisionFree(Box s){return s.x1()<=collisionX;}
 }
 public static void main(String[] args){
  var start=new V(.5,2,.5);var body=new Box(.2,2,.2,.8,3.8,.8);var leash=new Box(-8,1,-8,8,5,8);var g=new GroundFixture();
  var p=CorrectedAbraTeleportPath.plan(start,body,leash,1,0,g);ok(p!=null&&p.arrival().equals(new V(6.5,2,.5)));
  g.walls.add(new Cell(4,2,0));p=CorrectedAbraTeleportPath.plan(start,body,leash,1,0,g);ok(p!=null&&p.arrival().equals(new V(3.5,2,.5)));
  g.walls.clear();g.holes.add(new Cell(2,1,0));ok(CorrectedAbraTeleportPath.plan(start,body,leash,1,0,g)==null);
  g.holes.clear();g.walls.add(new Cell(1,2,4));p=CorrectedAbraTeleportPath.plan(start,body,leash,1,1,g);ok(p!=null&&Math.abs(Math.hypot(p.arrival().x()-.5,p.arrival().z()-.5)-6)<1e-8);
  g.walls.add(new Cell(2,2,2));p=CorrectedAbraTeleportPath.plan(start,body,leash,1,1,g);ok(p==null||p.arrival().x()<2);
  g.walls.clear();g.loaded=false;ok(CorrectedAbraTeleportPath.plan(start,body,leash,1,0,g)==null);g.loaded=true;
  var restricted=new Box(-8,1,-8,3,5,8);p=CorrectedAbraTeleportPath.plan(start,body,restricted,1,0,g);ok(p!=null&&p.arrival().equals(new V(2.5,2,.5)));
  g.collisionX=3.25;p=CorrectedAbraTeleportPath.plan(start,body,leash,1,0,g);ok(p!=null&&p.arrival().x()==2.75);
  ok(CorrectedAbraTeleportPath.plan(start,body,leash,0,0,g)==null);ok(CorrectedAbraTeleportPath.plan(start,body,leash,Double.NaN,1,g)==null);
  ok(CorrectedAbraTeleportPath.plan(new V(.5,2.25,.5),body,leash,1,0,g)==null);
  ok(CorrectedAbraTeleportPath.intersects(start,body,4,4,2,2,3,3)&&!CorrectedAbraTeleportPath.intersects(start,body,4,4,1,4,2,5));
  System.out.println("Corrected Abra Teleport path checks="+checks+"; actual dry corridor candidate only");
 }
}
