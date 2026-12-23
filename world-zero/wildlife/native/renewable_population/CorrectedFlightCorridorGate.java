package origins.nativeproof;
import com.google.gson.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.function.Supplier;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Exact stock flight-wander target review, not a new Pokémon insertion or
 * movement writer. Flight enrollment remains independently OFF. */
public final class CorrectedFlightCorridorGate{
 static final String PIN="5dd1a5520ba17fb51498bfdbd978ddc6f0b987c04f27343dae261a0f5ee0c5ad";
 record Cell(int x,int y,int z){}
 record Point(double x,double y,double z){class_243 nativeVector(){return new class_243(x,y,z);}}
 record Corridor(String slot,String species,int level,double width,double height,List<Point> waypoints,Set<Cell> air){Corridor{waypoints=List.copyOf(waypoints);air=Set.copyOf(air);}}
 static String digest(byte[] raw){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}catch(GeneralSecurityException e){throw new IllegalStateException(e);}}
 static final class Book{
  private final Map<String,Corridor> routes;
  Book(byte[] raw){
   if(raw==null||!PIN.equals(digest(raw)))throw new IllegalArgumentException("exact corrected flight geometry");
   var root=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
   if(root.get("reviewedHeldFlightBeds").getAsInt()!=13||root.get("candidates").getAsInt()!=13||root.get("nativeActive").getAsInt()!=0||!Woodland43NativeRoster.PINS.get("geometry").equals(root.get("geometry").getAsString()))throw new IllegalArgumentException("flight source scope");
   var m=new TreeMap<String,Corridor>();for(var item:root.getAsJsonArray("rows")){
    var r=item.getAsJsonObject();if(r.get("nativeContainmentApproved").getAsBoolean()||!r.get("geometryCandidate").getAsBoolean())throw new IllegalArgumentException("independent containment still held");
    var points=new ArrayList<Point>();points.add(point(r.getAsJsonArray("start")));for(var x:r.getAsJsonArray("waypoints"))points.add(point(x.getAsJsonArray()));
    var cells=new HashSet<Cell>();for(var x:r.getAsJsonArray("airWitnessCells")){var a=x.getAsJsonArray();if(!cells.add(new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt())))throw new IllegalArgumentException("duplicate native air voxel");}
    var c=new Corridor(r.get("slot").getAsString(),r.get("species").getAsString(),r.get("level").getAsInt(),r.get("width").getAsDouble(),r.get("height").getAsDouble(),points,cells);
    if(points.size()!=6||!points.get(0).equals(points.get(5))||!points.get(1).equals(points.get(4))||cells.size()!=r.get("sweptAirVoxelCount").getAsInt()||m.put(c.slot(),c)!=null)throw new IllegalArgumentException("exact flight circuit");
    for(int i=0;i+1<points.size();i++)if(!cells.containsAll(sweep(c,points.get(i),points.get(i+1))))throw new IllegalArgumentException("missing inflated flight edge");
   }if(m.size()!=13)throw new IllegalArgumentException("flight roster");routes=Map.copyOf(m);
  }
  private static Point point(JsonArray a){return new Point(a.get(0).getAsDouble(),a.get(1).getAsDouble(),a.get(2).getAsDouble());}
  Corridor route(String slot){return routes.get(slot);}Collection<Corridor> all(){return routes.values();}
 }
 static Set<Cell> sweep(Corridor c,Point a,Point b){
  var out=new HashSet<Cell>();double r=c.width()/2+.12;int x0=(int)Math.floor(Math.min(a.x(),b.x())-r),x1=(int)Math.floor(Math.max(a.x(),b.x())+r),y0=(int)Math.floor(Math.min(a.y(),b.y())),y1=(int)Math.floor(Math.max(a.y(),b.y())+c.height()+.12),z0=(int)Math.floor(Math.min(a.z(),b.z())-r),z1=(int)Math.floor(Math.max(a.z(),b.z())+r);
  if(x1-x0>20||y1-y0>20||z1-z0>20)return Set.of(new Cell(Integer.MAX_VALUE,Integer.MAX_VALUE,Integer.MAX_VALUE));
  for(int x=x0;x<=x1;x++)for(int y=y0;y<=y1;y++)for(int z=z0;z<=z1;z++)out.add(new Cell(x,y,z));return out;
 }
 public enum Classification{UNMANAGED,HELD,APPROVED}
 public record Enrollment(String slot,UUID entity,UUID pokemon,long generation,long validThrough){}
 public interface Host{
  Classification classify(class_3218 w,PokemonEntity e);
  Enrollment exactCurrent(class_3218 w,PokemonEntity e,long savedTick);
  void geometryHeld(class_3218 w,PokemonEntity e,String reason);
 }
 private record Progress(Enrollment original,int next){}
 private static final Map<MinecraftServer,CorrectedFlightCorridorGate> ACTIVE=new IdentityHashMap<>();
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Host host;private final Book book;private final Map<UUID,Progress> progress=new HashMap<>();
 private CorrectedWoodlandRuntimeComposition.Token token;
 private CorrectedFlightCorridorGate(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Host h,Book b){server=s;world=w;fence=f;host=h;book=b;}
 public static CorrectedFlightCorridorGate candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Host h,Full43RuntimeCodeWitness.Witness code,byte[] book){
  if(!requested||s==null||w==null||w.method_8503()!=s||f==null||h==null||code==null||!code.matchesActualClassOrigin(CorrectedFlightCorridorGate.class)||!f.accepts(s,f.scope())||!Woodland43NativeRoster.REVIEW_STAGE.equals(f.scope().stage()))return null;
  return new CorrectedFlightCorridorGate(s,w,f,h,new Book(book));
 }
 public interface Mounted{}
 public static synchronized boolean install(CorrectedFlightCorridorGate g,CorrectedWoodlandRuntimeComposition.Token token){
  if(g==null||token==null||!token.current(g.server,g.fence.scope())||!Mounted.class.isAssignableFrom(com.cobblemon.mod.common.entity.pokemon.ai.tasks.ChooseFlightWanderTargetTask.class)||ACTIVE.containsKey(g.server))return false;g.token=token;ACTIVE.put(g.server,g);return true;
 }
 public static synchronized void retire(CorrectedFlightCorridorGate g){if(g!=null&&ACTIVE.get(g.server)==g)ACTIVE.remove(g.server);}
 private static boolean actual(class_3218 w,PokemonEntity e,Enrollment p,Corridor r){
  if(p==null||r==null||p.generation()<1||p.validThrough()<w.method_8510()||!p.entity().equals(e.method_5667())||e.method_37908()!=w||w.method_14190(e.method_5667())!=e||!e.method_5805()||e.method_31481()||!e.canFly()||e.isBattling()||e.getBattleId()!=null)return false;
  var q=e.getPokemon();if(q==null||!p.pokemon().equals(q.getUuid())||q.getOwnerUUID()!=null||q.getStoreCoordinates().get()!=null||q.isAlpha()||q.isBattleClone()||q.getSpecies()==null||!r.species().equals(q.getSpecies().getResourceIdentifier().toString())||q.getLevel()!=r.level())return false;
  var b=e.method_5829();return b.field_1320-b.field_1323<=r.width()+.001&&b.field_1324-b.field_1321<=r.width()+.001&&b.field_1325-b.field_1322<=r.height()+.001;
 }
 private boolean realAir(Set<Cell> cells){for(var c:cells){if(!world.method_8398().method_12123(c.x()>>4,c.z()>>4)||!world.method_8320(new class_2338(c.x(),c.y(),c.z())).method_26215())return false;}return true;}
 private static boolean same(Enrollment a,Enrollment b){return a!=null&&b!=null&&a.slot().equals(b.slot())&&a.entity().equals(b.entity())&&a.pokemon().equals(b.pokemon())&&a.generation()==b.generation();}
 private static double distance(Point a,Point b){return Math.sqrt(Math.pow(a.x()-b.x(),2)+Math.pow(a.y()-b.y(),2)+Math.pow(a.z()-b.z(),2));}
 private class_243 target(PokemonEntity e,Supplier<class_243> fallback){
  var classification=host.classify(world,e);if(classification==Classification.UNMANAGED)return fallback.get();
  if(classification!=Classification.APPROVED||!server.method_18854()||token==null||!token.current(server,fence.scope())||!Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence))return null;
  long t=world.method_8510();var claim=host.exactCurrent(world,e,t);if(claim==null)return null;var r=book.route(claim.slot());
  if(!actual(world,e,claim,r)){host.geometryHeld(world,e,"native flight enrollment or dimensions changed");return null;}
  var p=progress.get(claim.entity());var here=new Point(e.method_23317(),e.method_23318(),e.method_23321());
  if(p==null||!same(p.original(),claim)){if(distance(here,r.waypoints().get(0))>.6){host.geometryHeld(world,e,"new flight generation not at exact seat");return null;}p=new Progress(claim,1);}
  int ix=p.next();if(distance(here,r.waypoints().get(ix))<=.45)ix=ix==r.waypoints().size()-1?1:ix+1;
  var aim=r.waypoints().get(ix);var cells=sweep(r,here,aim);
  if(!r.air().containsAll(cells)||!realAir(cells)||!same(claim,host.exactCurrent(world,e,t))||world.method_8510()!=t){host.geometryHeld(world,e,"actual flight air corridor changed");return null;}
  progress.put(claim.entity(),new Progress(claim,ix));return aim.nativeVector();
 }
 public static class_243 choose(class_1314 e,Supplier<class_243> original){
  if(!(e instanceof PokemonEntity p)||!(p.method_37908() instanceof class_3218 w))return original.get();
  // Persistent controlled-flight originals never regain stock wander on restart.
  if((p.method_5752().contains("origins_corrected_controlled_flight_v1")||p.method_5752().contains("origins_corrected_pending_flight_v1")))return null;CorrectedFlightCorridorGate g;
  synchronized(CorrectedFlightCorridorGate.class){g=ACTIVE.get(w.method_8503());}
  if(g==null||g.world!=w)return original.get();try{return g.target(p,original);}catch(RuntimeException|LinkageError denied){return null;}
 }
}
