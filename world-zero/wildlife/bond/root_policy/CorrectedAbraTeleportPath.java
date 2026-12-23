package origins.partybond.root;
import static origins.partybond.root.TideSlidePolicy.*;
/** Root-specific 6-block forward dry corridor. Exact continuous overlap with
 * swept native body columns, conservative sub-sweeps for native collisions.
 * No item, target, actor or position authority. */
final class CorrectedAbraTeleportPath{
 static final double MIN=2,MAX=6,STEP=.25;
 private static double[] axis(double origin,double delta,double lo,double hi,double enter,double exit){
  // Strict interior overlap; touching a face alone does not occupy a cell.
  lo+=EPS;hi-=EPS;if(lo>=hi)return null;
  if(Math.abs(delta)<1e-12)return origin>lo&&origin<hi?new double[]{enter,exit}:null;
  double a=(lo-origin)/delta,b=(hi-origin)/delta;if(a>b){double q=a;a=b;b=q;}enter=Math.max(enter,a);exit=Math.min(exit,b);return enter<exit||enter==exit&&enter>=0&&enter<=1?new double[]{enter,exit}:null;
 }
 static boolean intersects(V origin,Box body,double dx,double dz,double minX,double minZ,double maxX,double maxZ){
  var x=axis(origin.x(),dx,minX-(body.x1()-origin.x()),maxX+(origin.x()-body.x0()),0,1);if(x==null)return false;
  return axis(origin.z(),dz,minZ-(body.z1()-origin.z()),maxZ+(origin.z()-body.z0()),x[0],x[1])!=null;
 }
 static Path plan(V start,Box body,Box leash,double lookX,double lookZ,Ground g){
  if(start==null||!start.valid()||body==null||!body.valid()||leash==null||!leash.valid()||!body.inside(leash)||g==null||Math.abs(start.y()-Math.rint(start.y()))>EPS||Math.abs(start.x()-(body.x0()+body.x1())/2)>EPS||Math.abs(start.y()-body.y0())>EPS||Math.abs(start.z()-(body.z0()+body.z1())/2)>EPS||body.x1()-body.x0()>.75||body.z1()-body.z0()>.75||body.y1()-body.y0()<1.7||body.y1()-body.y0()>2.1)return null;
  double n=Math.hypot(lookX,lookZ);if(!Double.isFinite(n)||n<1e-6)return null;double ux=lookX/n,uz=lookZ/n;
  Path best=null;
  for(int i=1;i<=(int)(MAX/STEP);i++){double dist=i*STEP,dx=ux*dist,dz=uz*dist;var end=new V(start.x()+dx,start.y(),start.z()+dz);var union=body.union(body.offset(dx,dz));
   double prior=(i-1)*STEP;var segmentStart=new V(start.x()+ux*prior,start.y(),start.z()+uz*prior);var segmentBody=body.offset(ux*prior,uz*prior);var segmentUnion=segmentBody.union(body.offset(dx,dz));
   if(!end.valid()||!union.inside(leash)||!safe(segmentStart,segmentBody,segmentUnion,ux*STEP,uz*STEP,g))break;
   if(dist>=MIN)best=new Path(end,union);
  }return best;
 }
 private static boolean safe(V start,Box body,Box union,double dx,double dz,Ground g){
  int x0=(int)Math.floor(union.x0()),x1=(int)Math.floor(Math.nextDown(union.x1())),z0=(int)Math.floor(union.z0()),z1=(int)Math.floor(Math.nextDown(union.z1())),y0=(int)Math.rint(body.y0()),y1=(int)Math.floor(Math.nextDown(body.y1()));
  if(x1-x0>7||z1-z0>7||y1-y0>2||y0<=-64)return false;
  for(int x=x0-1;x<=x1+1;x++)for(int z=z0-1;z<=z1+1;z++)if(!g.loaded(x,z))return false;
  for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++)if(intersects(start,body,dx,dz,x,z,x+1,z+1)){
   if(!g.drySupport(x,y0-1,z))return false;for(int y=y0;y<=y1;y++)if(!g.dryAir(x,y,z))return false;
  }
  int n=Math.max(1,(int)Math.ceil(Math.hypot(dx,dz)/.125));for(int i=0;i<n;i++){
   var a=body.offset(dx*i/n,dz*i/n);var b=body.offset(dx*(i+1)/n,dz*(i+1)/n);if(!g.collisionFree(a.union(b)))return false;
  }return true;
 }
 private CorrectedAbraTeleportPath(){}
}
