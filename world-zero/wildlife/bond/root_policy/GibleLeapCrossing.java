package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
/** Detached finite crossing proof; no game class load. */
final class GibleLeapCrossing{
 private GibleLeapCrossing(){}
 static boolean crosses(V start,V end,GibleFissureLine.Pair pair){if(start==null||end==null||pair==null||pair.a()==null||pair.b()==null||!start.valid()||!end.valid()||!pair.a().valid()||!pair.b().valid()||Math.abs(start.y()-pair.a().y())>.75||Math.abs(end.y()-pair.a().y())>.75)return false;
    var a=pair.a();var b=pair.b();double x=end.x()-start.x(),z=end.z()-start.z(),u=b.x()-a.x(),v=b.z()-a.z(),cross=x*v-z*u;if(Math.abs(cross)<1e-9)return false;double px=a.x()-start.x(),pz=a.z()-start.z(),t=(px*v-pz*u)/cross,q=(px*z-pz*x)/cross;return t>0&&t<=1&&q>=0&&q<=1;}
}
