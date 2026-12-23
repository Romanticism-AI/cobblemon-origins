package origins.partybond.root;
import static origins.partybond.root.TideSlidePolicy.*;
/** Exact proposed F004 horizontal forward motion envelope. Ground is a native
 * reader in production, never an input-packet declaration. No position write. */
final class CorrectedPidgeyQuickPath{
 static double travel(double horizontalContact){return Double.isFinite(horizontalContact)&&horizontalContact>=1.25?Math.min(3.5,horizontalContact-.75):0;}
 static Path plan(V start,Box body,Box leash,double lookX,double lookZ,double horizontalContact,Ground ground){
  if(start==null||!start.valid()||body==null||!body.valid()||leash==null||!leash.valid()||ground==null||!body.inside(leash)||Math.abs(start.y()-Math.rint(start.y()))>EPS
   ||Math.abs(start.x()-(body.x0()+body.x1())/2)>EPS||Math.abs(start.y()-body.y0())>EPS||Math.abs(start.z()-(body.z0()+body.z1())/2)>EPS||body.x1()-body.x0()>.75||body.z1()-body.z0()>.75||body.y1()-body.y0()<1.7||body.y1()-body.y0()>2.1)return null;
  double length=Math.hypot(lookX,lookZ),dist=travel(horizontalContact);if(!Double.isFinite(length)||length<=1e-6||dist<=0)return null;
  double dx=dist*lookX/length,dz=dist*lookZ/length;var to=new V(start.x()+dx,start.y(),start.z()+dz);var sweep=body.union(body.offset(dx,dz));
  if(!to.valid()||!sweep.inside(leash))return null;
  int x0=(int)Math.floor(sweep.x0()),x1=(int)Math.floor(Math.nextDown(sweep.x1())),z0=(int)Math.floor(sweep.z0()),z1=(int)Math.floor(Math.nextDown(sweep.z1())),y0=(int)Math.rint(sweep.y0()),y1=(int)Math.floor(Math.nextDown(sweep.y1()));
  if(x1-x0>5||z1-z0>5||y1-y0>2||y0<=-64)return null;
  for(int x=x0-1;x<=x1+1;x++)for(int z=z0-1;z<=z1+1;z++)if(!ground.loaded(x,z))return null;
  for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){if(!ground.drySupport(x,y0-1,z))return null;for(int y=y0;y<=y1;y++)if(!ground.dryAir(x,y,z))return null;}
  return ground.collisionFree(sweep)?new Path(to,sweep):null;
 }
 private CorrectedPidgeyQuickPath(){}
}
