package origins.nativeproof;
import com.google.gson.*;
import com.cobblemon.mod.common.entity.PoseType;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
/** Exact stock movement primitive for one reviewed grounded flight circuit.
 * Uses actual native Entity.move, never teleport, collision bypass, forced
 * damage or capture. Only explicit independent custody may provide authority.
 * Translated routes are detached GameTest only; production rejects them. */
public final class CorrectedNativeFlightMotion {
 static final String PIN="5dd1a5520ba17fb51498bfdbd978ddc6f0b987c04f27343dae261a0f5ee0c5ad";
 static final String HOVER_PIN="cd104eb92d7522512715c1e1942830d8f8d5bbd5d194e37c462d23b6dff962f1";
 static final String DREEPY_PIN="ec5c4e262e45c731f8e01b898f5d593b659faa836336643b4090e53c89bb50cc";
 static final String MISDREAVUS_PIN="6438fe1b97e4cce7756353259a9d0c117cdebba5bf5737a6693ce8f12efe52e4";
 private static final String GEOMETRY="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",POLICY="bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74";
 static final String MARKER="origins_corrected_controlled_flight_v1";
 static final String PENDING_MARKER="origins_corrected_pending_flight_v1";
 static final double STEP=.35,EPS=1e-5;
 public interface MovementMounted{} public interface PositionMounted{} public interface BattleMounted{} public interface DamageMounted{}
 private static final Map<PokemonEntity,CorrectedNativeFlightMotion> ACTIVE=new IdentityHashMap<>();
 public static boolean guardMounted(){return MovementMounted.class.isAssignableFrom(PokemonEntity.class)&&PositionMounted.class.isAssignableFrom(class_1297.class)&&BattleMounted.class.isAssignableFrom(com.cobblemon.mod.common.net.serverhandling.ChallengeHandler.class)&&DamageMounted.class.isAssignableFrom(PokemonEntity.class);}
 public static boolean marked(PokemonEntity e){return e!=null&&e.method_5752()!=null&&e.method_5752().contains(MARKER);}
 public static boolean pending(PokemonEntity e){return e!=null&&e.method_5752()!=null&&e.method_5752().contains(PENDING_MARKER);}
 private static boolean fenced(PokemonEntity e){return marked(e)||pending(e);}
 public static boolean blockDamage(PokemonEntity e){return fenced(e);}
 public static synchronized boolean blockMove(PokemonEntity e,class_1313 kind,class_243 delta){if(!fenced(e))return false;var m=ACTIVE.get(e);return delta==null||!new Point(delta.field_1352,delta.field_1351,delta.field_1350).finite()||(delta.field_1352!=0||delta.field_1351!=0||delta.field_1350!=0)&&(m==null||!m.permitsMove(e,kind,delta));}
 public static synchronized boolean blockPosition(class_1297 e,double x,double y,double z){if(!(e instanceof PokemonEntity p)||!fenced(p))return false;var target=new Point(x,y,z);var m=ACTIVE.get(p);return !target.finite()||!target.equals(pos(p))&&(m==null||!m.permitsPosition(p,x,y,z));}
 public static boolean blockBattle(BattleChallengePacket p,MinecraftServer s,class_3222 a){return p!=null&&s!=null&&a!=null&&s.method_18854()&&a.method_37908().method_8469(p.getTargetedEntityId()) instanceof PokemonEntity e&&fenced(e);}

 public record Cell(int x,int y,int z){}
 public record Point(double x,double y,double z){
  Point add(Point q){return new Point(x+q.x,y+q.y,z+q.z);}
  Point sub(Point q){return new Point(x-q.x,y-q.y,z-q.z);}
  Point mul(double k){return new Point(x*k,y*k,z*k);}
  double distance(Point q){var d=sub(q);return Math.sqrt(d.x*d.x+d.y*d.y+d.z*d.z);}
  boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Math.abs(x)<=30_000_000&&Math.abs(z)<=30_000_000&&y>=-64&&y<=320;}
  class_243 vector(){return new class_243(x,y,z);}
 }
 public static final class Route{
  private final String slot,family,species,support;private final int level;private final double width,height;private final List<Point> points;private final Set<Cell> air,clearance;private final Map<Cell,String> roof;private final boolean fixture,hover;
  private Route(String slot,String family,String species,int level,double width,double height,List<Point> points,Set<Cell> air,String support,boolean fixture){this(slot,family,species,level,width,height,points,air,Set.of(),Map.of(),support,fixture,false);}
  private Route(String slot,String family,String species,int level,double width,double height,List<Point> points,Set<Cell> air,Set<Cell> clearance,Map<Cell,String> roof,String support,boolean fixture,boolean hover){this.slot=slot;this.family=family;this.species=species;this.level=level;this.width=width;this.height=height;this.points=List.copyOf(points);this.air=Set.copyOf(air);this.clearance=Set.copyOf(clearance);this.roof=Map.copyOf(roof);this.support=support;this.fixture=fixture;this.hover=hover;}
  public String slot(){return slot;}public String family(){return family;}public String species(){return species;}public int level(){return level;}public double width(){return width;}public double height(){return height;}public List<Point> points(){return points;}public Set<Cell> air(){return air;}public String support(){return support;}public boolean fixture(){return fixture;}public boolean hover(){return hover;}public Set<Cell> clearance(){return clearance;}public Map<Cell,String> roof(){return roof;}public int supportOffset(){return hover?2:1;}
  public Route translateForGameTest(int dx,int dy,int dz){if(fixture)throw new IllegalStateException("one translated isolated route only");return new Route(slot,family,species,level,width,height,points.stream().map(p->p.add(new Point(dx,dy,dz))).toList(),air.stream().map(c->new Cell(c.x()+dx,c.y()+dy,c.z()+dz)).collect(java.util.stream.Collectors.toSet()),clearance.stream().map(c->new Cell(c.x()+dx,c.y()+dy,c.z()+dz)).collect(java.util.stream.Collectors.toSet()),roof.entrySet().stream().collect(java.util.stream.Collectors.toMap(e->new Cell(e.getKey().x()+dx,e.getKey().y()+dy,e.getKey().z()+dz),Map.Entry::getValue)),support,true,hover);}
 }
 static String sha(byte[] raw){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}catch(GeneralSecurityException e){throw new IllegalStateException(e);}}
 public static Route readExact(byte[] raw,String slot){
  if(raw==null||!PIN.equals(sha(raw))||slot==null)throw new IllegalArgumentException("exact corrected flight corpus");
  var j=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();if(!GEOMETRY.equals(j.get("geometry").getAsString())||!POLICY.equals(j.get("policy").getAsString())||j.get("nativeActive").getAsInt()!=0||j.get("reviewedHeldFlightBeds").getAsInt()!=13)throw new IllegalArgumentException("flight corpus scope");
  Route found=null;for(var v:j.getAsJsonArray("rows")){var r=v.getAsJsonObject();if(!slot.equals(r.get("slot").getAsString()))continue;if(found!=null||!r.get("geometryCandidate").getAsBoolean()||r.get("nativeContainmentApproved").getAsBoolean())throw new IllegalArgumentException("flight candidate must remain OFF");
   var ps=new ArrayList<Point>();ps.add(point(r.getAsJsonArray("start")));for(var q:r.getAsJsonArray("waypoints"))ps.add(point(q.getAsJsonArray()));var cells=new HashSet<Cell>();for(var q:r.getAsJsonArray("airWitnessCells")){var a=q.getAsJsonArray();if(!cells.add(new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt())))throw new IllegalArgumentException("duplicate exact air cell");}
   found=new Route(slot,r.get("family").getAsString(),r.get("species").getAsString(),r.get("level").getAsInt(),r.get("width").getAsDouble(),r.get("height").getAsDouble(),ps,cells,r.getAsJsonObject("landingSupport").get("Name").getAsString(),false);
   if(ps.size()!=6||!ps.get(0).equals(ps.get(5))||!ps.get(1).equals(ps.get(4))||cells.size()!=r.get("sweptAirVoxelCount").getAsInt()||ps.stream().anyMatch(x->!x.finite())||found.width<=0||found.height<=0)throw new IllegalArgumentException("invalid native flight circuit");
   for(int i=0;i<5;i++)if(!cells.containsAll(sweep(found,ps.get(i),ps.get(i+1))))throw new IllegalArgumentException("missing swept native air");
  }if(found==null)throw new IllegalArgumentException("missing exact flight slot");return found;
 }
 public static Route readExactHover(byte[] raw){
  if(raw==null||!HOVER_PIN.equals(sha(raw)))throw new IllegalArgumentException("exact nonwalking hover corpus");
  var j=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
  if(j.get("nativeActive").getAsInt()!=0||j.get("nativePopulationApproved").getAsBoolean()||j.get("nativeHoverContainmentApproved").getAsBoolean()||!j.get("geometry").getAsString().equals("e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c"))throw new IllegalArgumentException("hover scope");
  var r=j.getAsJsonArray("rows").get(0).getAsJsonObject();if(!"F034".equals(r.get("family").getAsString())||!"cobblemon:beldum".equals(r.get("species").getAsString())||r.get("level").getAsInt()!=10||!r.get("geometryCandidate").getAsBoolean()||!r.get("alwaysAirborne").getAsBoolean()||r.get("landingAllowed").getAsBoolean()||r.get("stockWalk").getAsBoolean()||!r.get("stockFly").getAsBoolean())throw new IllegalArgumentException("never land non-walking original");
  var ps=new ArrayList<Point>();ps.add(point(r.getAsJsonArray("start")));for(var a:r.getAsJsonArray("waypoints"))ps.add(point(a.getAsJsonArray()));
  Set<Cell> air=readCells(r.getAsJsonArray("airWitnessCells")),below=readCells(r.getAsJsonArray("minimumBelowAirWitnessCells"));
  var route=new Route("thunderfault-stones/f034-hover","F034","cobblemon:beldum",10,r.get("width").getAsDouble(),r.get("height").getAsDouble(),ps,air,below,Map.of(),"minecraft:polished_tuff",false,true);
  if(ps.size()!=6||!ps.getFirst().equals(ps.getLast())||!ps.get(1).equals(ps.get(4))||ps.stream().anyMatch(p->!p.finite())||air.size()!=163||below.size()!=81||!Collections.disjoint(air,below))throw new IllegalArgumentException("exact hovering circuit");
  for(int i=0;i+1<ps.size();i++){var cells=sweep(route,ps.get(i),ps.get(i+1));if(!air.containsAll(cells))throw new IllegalArgumentException("hover swept body missing");for(var c:cells){var lower=new Cell(c.x(),c.y()-1,c.z());if(!air.contains(lower)&&!below.contains(lower))throw new IllegalArgumentException("hover clearance missing");}}
  return route;
 }
 public static Route readExactDreepy(byte[] raw){
  if(raw==null||!DREEPY_PIN.equals(sha(raw)))throw new IllegalArgumentException("exact sheltered hover corpus");
  var j=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();var r=j.getAsJsonObject("row");
  if(j.get("nativeActive").getAsInt()!=0||j.get("nativePopulationApproved").getAsBoolean()||j.get("nativeHoverContainmentApproved").getAsBoolean()||!j.get("geometry").getAsString().equals("e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c")||!"F040".equals(r.get("family").getAsString())||!"cobblemon:dreepy".equals(r.get("species").getAsString())||r.get("level").getAsInt()!=10||!r.get("geometryCandidate").getAsBoolean()||!r.get("alwaysAirborne").getAsBoolean()||r.get("landingAllowed").getAsBoolean()||r.get("stockWalk").getAsBoolean()||!r.get("stockFly").getAsBoolean())throw new IllegalArgumentException("sheltered nonwalking hover scope");
  var ps=new ArrayList<Point>();ps.add(point(r.getAsJsonArray("start")));for(var a:r.getAsJsonArray("waypoints"))ps.add(point(a.getAsJsonArray()));
  Set<Cell> air=readCells(r.getAsJsonArray("airWitnessCells")),below=readCells(r.getAsJsonArray("minimumBelowAirWitnessCells"));var roof=new HashMap<Cell,String>();
  for(var a:r.getAsJsonArray("actualRoofRaw")){var v=a.getAsJsonArray();var b=v.get(0).getAsJsonArray();var block=v.get(1).getAsJsonObject().get("Name").getAsString();if(!Set.of("minecraft:polished_tuff","minecraft:stone_bricks","minecraft:tuff_bricks").contains(block)||roof.put(new Cell(b.get(0).getAsInt(),b.get(1).getAsInt(),b.get(2).getAsInt()),block)!=null)throw new IllegalArgumentException("native shelter roof");}
  var route=new Route("thunderhead-weatherhouse/f040-hover","F040","cobblemon:dreepy",10,r.get("width").getAsDouble(),r.get("height").getAsDouble(),ps,air,below,roof,"minecraft:andesite",false,true);
  if(ps.size()!=6||!ps.getFirst().equals(ps.getLast())||!ps.get(1).equals(ps.get(4))||ps.stream().anyMatch(p->!p.finite())||air.size()!=83||below.size()!=37||roof.size()!=14||!Collections.disjoint(air,below)||!Collections.disjoint(roof.keySet(),air)||!Collections.disjoint(roof.keySet(),below))throw new IllegalArgumentException("exact sheltered hover circuit");
  for(int i=0;i+1<ps.size();i++){var cells=sweep(route,ps.get(i),ps.get(i+1));if(!air.containsAll(cells))throw new IllegalArgumentException("hover swept body missing");for(var c:cells){var lower=new Cell(c.x(),c.y()-1,c.z());if(!air.contains(lower)&&!below.contains(lower))throw new IllegalArgumentException("hover clearance missing");}}
  return route;
 }
 public static Route readExactMisdreavus(byte[] raw){
  if(raw==null||!MISDREAVUS_PIN.equals(sha(raw)))throw new IllegalArgumentException("exact sheltered hover corpus");
  var j=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();var r=j.getAsJsonObject("row");
  if(j.get("nativeActive").getAsInt()!=0||j.get("nativePopulationApproved").getAsBoolean()||j.get("nativeHoverContainmentApproved").getAsBoolean()||!j.get("geometry").getAsString().equals("e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c")||!"F015".equals(r.get("family").getAsString())||!"cobblemon:misdreavus".equals(r.get("species").getAsString())||r.get("level").getAsInt()!=9||!r.get("geometryCandidate").getAsBoolean()||!r.get("alwaysAirborne").getAsBoolean()||r.get("landingAllowed").getAsBoolean()||r.get("stockWalk").getAsBoolean()||!r.get("stockFly").getAsBoolean()||j.get("nativeAggressionApproved").getAsBoolean()||!r.get("singleNormalEntrance").getAsBoolean()||r.get("secondIndependentExit").getAsBoolean())throw new IllegalArgumentException("sheltered nonwalking hover scope");
  var ps=new ArrayList<Point>();ps.add(point(r.getAsJsonArray("start")));for(var a:r.getAsJsonArray("waypoints"))ps.add(point(a.getAsJsonArray()));
  Set<Cell> air=readCells(r.getAsJsonArray("airWitnessCells")),below=readCells(r.getAsJsonArray("minimumBelowAirWitnessCells"));var roof=new HashMap<Cell,String>();
  for(var a:r.getAsJsonArray("actualRoofRaw")){var v=a.getAsJsonArray();var b=v.get(0).getAsJsonArray();var block=v.get(1).getAsJsonObject().get("Name").getAsString();if(!Set.of("minecraft:packed_ice","minecraft:andesite").contains(block)||roof.put(new Cell(b.get(0).getAsInt(),b.get(1).getAsInt(),b.get(2).getAsInt()),block)!=null)throw new IllegalArgumentException("native shelter roof");}
  var route=new Route("rimeveil-grotto/f015-hover","F015","cobblemon:misdreavus",9,r.get("width").getAsDouble(),r.get("height").getAsDouble(),ps,air,below,roof,"minecraft:tuff",false,true);
  if(ps.size()!=6||!ps.getFirst().equals(ps.getLast())||!ps.get(1).equals(ps.get(4))||ps.stream().anyMatch(p->!p.finite())||air.size()!=40||below.size()!=20||roof.size()!=6||!Collections.disjoint(air,below)||!Collections.disjoint(roof.keySet(),air)||!Collections.disjoint(roof.keySet(),below))throw new IllegalArgumentException("exact sheltered hover circuit");
  for(int i=0;i+1<ps.size();i++){var cells=sweep(route,ps.get(i),ps.get(i+1));if(!air.containsAll(cells))throw new IllegalArgumentException("hover swept body missing");for(var c:cells){var lower=new Cell(c.x(),c.y()-1,c.z());if(!air.contains(lower)&&!below.contains(lower))throw new IllegalArgumentException("hover clearance missing");}}
  return route;
 }
 private static Set<Cell> readCells(JsonArray a){var cells=new HashSet<Cell>();for(var q:a){var v=q.getAsJsonArray();if(!cells.add(new Cell(v.get(0).getAsInt(),v.get(1).getAsInt(),v.get(2).getAsInt())))throw new IllegalArgumentException("duplicate native hover cell");}return cells;}
 private static Point point(JsonArray a){return new Point(a.get(0).getAsDouble(),a.get(1).getAsDouble(),a.get(2).getAsDouble());}
 public static Set<Cell> sweep(Route r,Point a,Point b){var out=new HashSet<Cell>();double m=r.width()/2+.12;int x0=(int)Math.floor(Math.min(a.x,b.x)-m),x1=(int)Math.floor(Math.max(a.x,b.x)+m),y0=(int)Math.floor(Math.min(a.y,b.y)),y1=(int)Math.floor(Math.max(a.y,b.y)+r.height()+.12),z0=(int)Math.floor(Math.min(a.z,b.z)-m),z1=(int)Math.floor(Math.max(a.z,b.z)+m);if(x1-x0>20||y1-y0>20||z1-z0>20)return Set.of(new Cell(Integer.MAX_VALUE,Integer.MAX_VALUE,Integer.MAX_VALUE));for(int x=x0;x<=x1;x++)for(int y=y0;y<=y1;y++)for(int z=z0;z<=z1;z++)out.add(new Cell(x,y,z));return out;}
 public interface Authority{
  boolean current(class_3218 w,PokemonEntity e,Route r,long tick);
  /** Actual native readback, no new encounter or reward. */
  boolean moved(class_3218 w,PokemonEntity e,Route r,Point from,Point to,long tick);
  void held(class_3218 w,PokemonEntity e,Route r,String reason,long tick);
 }
 public enum Result{OFF,ADVANCED,LANDED,HOVER_COMPLETE,HELD}
 private final class_3218 world;private final PokemonEntity entity;private final Route route;private final Authority authority;private final UUID nativeEntity,nativePokemon;private Point last;private long lastTick;private int next=1,steps;private boolean held,landed,hoverComplete,closed,writing;
 private Point approvedEnd;
 private CorrectedNativeFlightMotion(class_3218 w,PokemonEntity e,Route r,Authority a,long tick){world=w;entity=e;route=r;authority=a;nativeEntity=e.method_5667();nativePokemon=e.getPokemon().getUuid();last=pos(e);lastTick=tick;}
 public static CorrectedNativeFlightMotion candidate(boolean explicit,class_3218 w,PokemonEntity e,Route r,Authority a,long tick){return arm(explicit,w,e,r,a,tick,false);}
 public static CorrectedNativeFlightMotion detachedFixture(boolean explicit,class_3218 w,PokemonEntity e,Route r,Authority a,long tick){return arm(explicit,w,e,r,a,tick,true);}
 /** A pending marker is never automatically adopted. Only the private
  * native owner of a newly inserted retained object may call this after the
  * independently verified one-use future due. On failure it remains fenced. */
 static CorrectedNativeFlightMotion handoffPending(boolean exactDue,class_3218 w,PokemonEntity e,Route r,Authority a,long tick,boolean fixture){
  if(!exactDue||w==null||e==null||!w.method_8503().method_18854()||!guardMounted()||!pending(e)||marked(e)||!e.method_5738(PENDING_MARKER))return null;
  var m=arm(true,w,e,r,a,tick,fixture);if(m==null&&!marked(e))e.method_5780(PENDING_MARKER);return m;
 }
 private static CorrectedNativeFlightMotion arm(boolean explicit,class_3218 w,PokemonEntity e,Route r,Authority a,long tick,boolean fixture){
  try{
   if(!explicit||!fixture&&!guardMounted()||w==null||e==null||r==null||a==null||r.fixture()!=fixture||!w.method_8503().method_18854()||w.method_8510()!=tick)return null;
   if(!original(w,e,r,e.method_5667(),e.getPokemon().getUuid())||pos(e).distance(r.points().getFirst())>EPS||!support(w,r)||!realAir(w,r.air())||!a.current(w,e,r,tick))return null;
   // Only ground-capable flyer circuit here, not a non-walking hover forced onto a floor.
   if(r.hover()?e.getBehaviour().getMoving().getWalk().getCanWalk():!e.getBehaviour().getMoving().getWalk().getCanWalk()||e.getBehaviour().getMoving().getWalk().getAvoidsLand())return null;
   var m=new CorrectedNativeFlightMotion(w,e,r,a,tick);
   if(guardMounted()){synchronized(CorrectedNativeFlightMotion.class){if(ACTIVE.containsKey(e)||fenced(e)||!e.method_5780(MARKER)||!marked(e))return null;ACTIVE.put(e,m);}}
   e.method_5977(true);e.getNavigation().method_6340();e.method_18799(class_243.field_1353);e.setEnablePoseTypeRecalculation(false);e.setFlying(true);e.method_5841().method_12778(PokemonEntity.getPOSE_TYPE(),PoseType.FLY);e.method_5875(true);
   if(!m.exact(tick)||!m.configured()||!a.current(w,e,r,tick)){m.hold("native fly/no-gravity configuration readback refused",tick);m.close();return null;}return m;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 private static Point pos(PokemonEntity e){return new Point(e.method_23317(),e.method_23318(),e.method_23321());}
 static boolean original(class_3218 w,PokemonEntity e,Route r,UUID eid,UUID pid){
  if(w==null||e==null||r==null||eid==null||pid==null||eid.equals(pid)||eid.equals(new UUID(0,0))||pid.equals(new UUID(0,0))||!eid.equals(e.method_5667())||e.method_37908()!=w||w.method_14190(eid)!=e||!e.method_5805()||e.method_31481()||e.field_5960||!e.isUncatchable()||!e.canFly()||e.hasRider()||!e.method_5685().isEmpty()||e.isBattleClone()||e.isBattling()||e.getBattleId()!=null)return false;
  var p=e.getPokemon();if(p==null||!pid.equals(p.getUuid())||p.getEntity()!=e||p.isPlayerOwned()||p.isNPCOwned()||p.getOwnerUUID()!=null||p.getOriginalTrainer()!=null||p.getOriginalTrainerType()!=OriginalTrainerType.NONE||p.getStoreCoordinates().get()!=null||!p.isUncatchable()||p.isAlpha()||p.getShiny()||Float.compare(p.getScaleModifier(),1f)!=0||p.isBattleClone()||p.getSpecies()==null||PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())!=p.getSpecies()||p.getForm()!=p.getSpecies().getStandardForm()||!r.species().equals(p.getSpecies().getResourceIdentifier().toString())||r.level()!=p.getLevel()||p.getCurrentHealth()<=0)return false;
  var b=e.method_5829();return b.field_1320-b.field_1323<=r.width()+.001&&b.field_1324-b.field_1321<=r.width()+.001&&b.field_1325-b.field_1322<=r.height()+.001;
 }
 private boolean exact(long t){return world.method_8503().method_18854()&&world.method_8510()==t&&original(world,entity,route,nativeEntity,nativePokemon)&&authority.current(world,entity,route,t);}
 private boolean configured(){return entity.method_5987()&&entity.method_5740()&&!entity.field_5960&&entity.isFlying()&&entity.getCurrentPoseType()==PoseType.FLY&&!entity.getEnablePoseTypeRecalculation();}
 private static boolean loaded(class_3218 w,Cell c){return w.method_8398().method_12123(c.x()>>4,c.z()>>4);}
 private static String block(class_3218 w,Cell c){return class_7923.field_41175.method_10221(w.method_8320(new class_2338(c.x,c.y,c.z)).method_26204()).toString();}
 static boolean realAir(class_3218 w,Set<Cell> cells){for(var c:cells)if(!loaded(w,c)||!"minecraft:air".equals(block(w,c)))return false;return true;}
 private static boolean support(class_3218 w,Route r){Point p=r.points().getFirst();var c=new Cell((int)Math.floor(p.x),(int)Math.floor(p.y)-r.supportOffset(),(int)Math.floor(p.z));return loaded(w,c)&&r.support().equals(block(w,c))&&w.method_8320(new class_2338(c.x,c.y,c.z)).method_26227().method_15769()&&(!r.hover()||realAir(w,r.clearance()))&&roof(w,r);}
 private static boolean roof(class_3218 w,Route r){return r.roof().entrySet().stream().allMatch(e->loaded(w,e.getKey())&&e.getValue().equals(block(w,e.getKey())));}
 private boolean collision(Point a,Point b){double m=route.width()/2+.12;var box=new class_238(Math.min(a.x,b.x)-m,Math.min(a.y,b.y),Math.min(a.z,b.z)-m,Math.max(a.x,b.x)+m,Math.max(a.y,b.y)+route.height()+.12,Math.max(a.z,b.z)+m);return world.method_8587(entity,box)&&world.method_8333(entity,box,x->x instanceof class_1309&&x.method_5805()).isEmpty();}
 private Result hold(String reason,long tick){if(!held){held=true;writing=false;approvedEnd=null;entity.method_18799(class_243.field_1353);entity.getNavigation().method_6340();try{authority.held(world,entity,route,reason,tick);}catch(RuntimeException|LinkageError ignored){}}return Result.HELD;}
 public Result advance(long tick){
  if(closed)return Result.OFF;if(held)return Result.HELD;if(landed)return Result.LANDED;if(hoverComplete)return Result.HOVER_COMPLETE;
  try{
   if(tick!=lastTick+1||!exact(tick)||!configured()||pos(entity).distance(last)>EPS||next<1||next>=route.points().size()||steps>=400)return hold("native clock, custody, pose or prior position changed",tick);
   Point aim=route.points().get(next),d=aim.sub(last);double length=last.distance(aim);if(length<=EPS)return hold("invalid duplicate native waypoint",tick);
   Point end=length<=STEP?aim:last.add(d.mul(STEP/length));var sweep=sweep(route,last,end);
   if(!roof(world,route))return hold("actual loaded native shelter roof changed",tick);
   if(!end.finite()||!route.air().containsAll(sweep)||!realAir(world,sweep)||!collision(last,end)||!support(world,route)||!exact(tick))return hold("actual loaded native flight corridor or landing support changed",tick);
   writing=true;approvedEnd=end;Point from=last;entity.method_18799(class_243.field_1353);
   try{entity.method_5784(class_1313.field_6308,end.sub(from).vector());}finally{writing=false;approvedEnd=null;}
   Point got=pos(entity);entity.method_18799(class_243.field_1353);
   if(got.distance(end)>EPS||!exact(tick)||!configured()||!authority.moved(world,entity,route,from,got,tick))return hold("actual native flight displacement was clipped or not independently retained",tick);
   last=got;lastTick=tick;steps++;
   if(got.distance(aim)<=EPS){next++;if(next==route.points().size()){
     if(!support(world,route)||!exact(tick))return hold("native landing or hover support unavailable",tick);
     if(route.hover()){if(!configured()||pos(entity).distance(route.points().getFirst())>EPS)return hold("native hovering pose not confirmed",tick);hoverComplete=true;return Result.HOVER_COMPLETE;}
     entity.setFlying(false);entity.method_5841().method_12778(PokemonEntity.getPOSE_TYPE(),PoseType.STAND);entity.method_5875(false);entity.setEnablePoseTypeRecalculation(true);entity.method_18799(class_243.field_1353);
     if(entity.isFlying()||entity.method_5740()||entity.getCurrentPoseType()!=PoseType.STAND||pos(entity).distance(route.points().getFirst())>EPS)return hold("native landing pose not confirmed",tick);
     landed=true;return Result.LANDED;
   }}
   return Result.ADVANCED;
  }catch(RuntimeException|LinkageError denied){return hold("native flight operation uncertain",tick);}
 }
 public boolean permitsMove(PokemonEntity e,class_1313 type,class_243 velocity){return e==entity&&writing&&!held&&!landed&&!hoverComplete&&!closed&&type==class_1313.field_6308&&approvedEnd!=null&&pos(entity).add(new Point(velocity.field_1352,velocity.field_1351,velocity.field_1350)).distance(approvedEnd)<=EPS;}
 public boolean permitsPosition(PokemonEntity e,double x,double y,double z){return e==entity&&((writing&&!held&&!closed&&approvedEnd!=null&&new Point(x,y,z).distance(approvedEnd)<=EPS)||new Point(x,y,z).equals(pos(entity)));}
 public boolean landed(){return landed;}public boolean hoverComplete(){return hoverComplete;}public boolean held(){return held;}public int steps(){return steps;}public Point position(){return last;}public UUID entityId(){return nativeEntity;}public UUID pokemonId(){return nativePokemon;}
 public void close(){closed=true;writing=false;approvedEnd=null;synchronized(CorrectedNativeFlightMotion.class){ACTIVE.remove(entity,this);}}
}
