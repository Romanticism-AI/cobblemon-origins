package origins.equipment;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
final class CorrectedNativeWaypointLabelsTest {
 static int n;
 static void need(boolean x){n++;if(!x)throw new AssertionError("native waypoint "+n);}
 public static void main(String[] args)throws Exception{
  var raw=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();
  need(raw.get("geometry").getAsString().equals(CorrectedNativeWaypointLabels.GEOMETRY));
  var rows=raw.getAsJsonArray("waypoints");var sites=CorrectedNativeWaypointLabels.SITES;
  need(rows.size()==21&&sites.size()==21);var realms=new HashMap<String,Integer>();
  for(int i=0;i<sites.size();i++){
   var s=sites.get(i);var row=rows.get(i).getAsJsonObject();var xyz=row.getAsJsonArray("feet");
   need(row.get("name").getAsString().equals(s.name())&&row.get("realm").getAsString().equals(s.realm())&&row.get("category").getAsString().equals(s.category())&&s.x()==xyz.get(0).getAsInt()&&s.y()==xyz.get(1).getAsInt()&&s.z()==xyz.get(2).getAsInt());
   var cells=row.getAsJsonArray("raw");
   need(cells.size()==3&&cells.get(0).getAsJsonObject().get("Name").getAsString().equals(s.floor())&&cells.get(1).getAsJsonObject().get("Name").getAsString().equals("minecraft:air")&&cells.get(2).getAsJsonObject().get("Name").getAsString().equals("minecraft:air"));
   need(CorrectedNativeWaypointLabels.resolve(s.x()+.5,s.y(),s.z()+.5,q->true)==s);
   need(CorrectedNativeWaypointLabels.resolve(s.x()+2.75,s.y(),s.z()+.5,q->true)==s);
   need(CorrectedNativeWaypointLabels.resolve(s.x()+2.76,s.y(),s.z()+.5,q->true)==null);
   need(CorrectedNativeWaypointLabels.resolve(s.x()+.5,s.y()+1,s.z()+.5,q->true)==null);
   need(CorrectedNativeWaypointLabels.resolve(s.x()+.5,s.y(),s.z()+.5,q->false)==null);
   realms.merge(s.realm(),1,Integer::sum);
  }
  need(realms.equals(Map.of("articuno",7,"zapdos",7,"moltres",7)));
  need(CorrectedNativeWaypointLabels.resolve(Double.NaN,0,0,q->true)==null);
  need(CorrectedNativeWaypointLabels.current(null,null,null,CorrectedNativeWaypointLabels.GEOMETRY)==null);
  System.out.println("PASS "+n+" exact physical native waypoint label detached checks; no mounted presentation");
 }
}
