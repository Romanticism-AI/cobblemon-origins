package origins.workshop;
import java.util.*;
final class NativeCaptureNurserySiteTest{
 static void need(boolean b){if(!b)throw new AssertionError("native nursery site shape");}
 static NativeCaptureNurserySite.Cell cell(int x,int y,int z,NativeCaptureNurseryPalette.State state){return new NativeCaptureNurserySite.Cell(x,y,z,state);}
 static NativeCaptureNurserySite.Candidate plan(String id,List<NativeCaptureNurserySite.Cell> cells){return new NativeCaptureNurserySite.Candidate(id,"a".repeat(64),"b".repeat(64),id.endsWith("copper_wash")?null:"minecraft:tuff",cells);}
 public static void main(String[] args){
  need(NativeCaptureNurserySite.SURVEY.size()==15&&NativeCaptureNurserySite.SURVEY.stream().map(NativeCaptureNurserySite.Survey::id).distinct().count()==15);
  for(String realm:List.of("Articuno","Moltres","Zapdos")){
   var r=NativeCaptureNurserySite.SURVEY.stream().filter(s->s.realm().equals(realm)).toList();
   need(r.size()==5&&r.stream().filter(s->s.output().equals(NativeCaptureBallStock.APR)).count()==4);
  }
  int cases=0;
  for(var s:NativeCaptureNurserySite.SURVEY){
   int x=s.hx(),y=s.hy(),z=s.hz();
   if(s.output().equals(NativeCaptureBallStock.RAW)){
    var candidate=plan(s.id(),List.of(cell(x,y,z,NativeCaptureNurseryPalette.ore())));
    need(NativeCaptureNurserySite.shape(candidate)&&NativeCaptureNurserySite.physical(null,candidate)==null);cases++;
   }else{
    for(String face:List.of("north","south","east","west")){
     int dx=face.equals("east")?1:face.equals("west")?-1:0,dz=face.equals("south")?1:face.equals("north")?-1:0;
     var cells=new ArrayList<>(List.of(cell(x,y+1,z,NativeCaptureNurseryPalette.fruit(3,face)),cell(x+dx,y+1,z+dz,NativeCaptureNurseryPalette.leaf(1)),cell(x+dx,y,z+dz,NativeCaptureNurseryPalette.trunk()),cell(x+dx,y+2,z+dz,NativeCaptureNurseryPalette.leaf(2))));
     var candidate=plan(s.id(),cells);
     boolean wrong=x+dx==s.sx()&&z+dz==s.sz();need(NativeCaptureNurserySite.shape(candidate)!=wrong);
     if(!wrong){
      cells.add(cell(x+30,y,z,NativeCaptureNurseryPalette.leaf(3)));need(!NativeCaptureNurserySite.shape(plan(s.id(),cells)));cells.removeLast();
      need(!NativeCaptureNurserySite.shape(new NativeCaptureNurserySite.Candidate(s.id(),FinalPhysicalStageScope.GEOMETRY,"b".repeat(64),"minecraft:tuff",cells)));
      need(NativeCaptureNurserySite.physical(null,candidate)==null);
     }
     cases++;
     var raised=cells.stream().map(c->cell(c.x(),c.y()+1,c.z(),c.state())).toList();
     need(NativeCaptureNurserySite.shape(plan(s.id(),raised))!=wrong);
     cases++;
    }
   }
  }
  System.out.println("PASS "+cases+" exact three-realm native nursery face/ore shape controls; old 33 geometry cannot masquerade as authored successor");
 }
}
