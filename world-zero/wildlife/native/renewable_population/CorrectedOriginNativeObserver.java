package origins.nativeproof;
import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Actual fresh corrected canonical function boundary. Separate selected scope/marker,
 * no old history adoption, command writes or automatic native host registration. */
public final class CorrectedOriginNativeObserver implements AutoCloseable{
 private static final IdentityHashMap<MinecraftServer,CorrectedOriginNativeObserver> ACTIVE=new IdentityHashMap<>();
 record Frame(Class<?> owner,String method,String descriptor){}
 private static final Frame ROOT=new Frame(class_2991.class,"method_12904","(Lnet/minecraft/class_2158;Lnet/minecraft/class_2168;)V");
 private static final Frame LIST=new Frame(class_2991.class,"method_29460","(Ljava/util/Collection;Lnet/minecraft/class_2960;)V");
 private static final Frame TICK=new Frame(class_2991.class,"method_18699","()V");
 private static final Frame SERVER=new Frame(MinecraftServer.class,"method_3813","(Ljava/util/function/BooleanSupplier;)V");
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 static boolean path(List<Frame> f){for(int i=0;i<f.size();i++)if(f.get(i).owner()==ROOT.owner()&&f.get(i).method().equals(ROOT.method()))return f.get(i).equals(ROOT)&&i+3<f.size()&&f.get(i+1).equals(LIST)&&f.get(i+2).equals(TICK)&&f.get(i+3).equals(SERVER);return false;}
 private static boolean nativePath(){return WALK.walk(s->path(s.limit(48).map(x->new Frame(x.getDeclaringClass(),x.getMethodName(),x.getDescriptor())).toList()));}
 public interface TopMounted{} public interface NestedMounted{}
 public interface Host{
   default boolean currentCorrectedRuntime(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,long tick){return false;}
   default boolean noLegacyOrEarned(MinecraftServer s,class_3218 w,class_3222 actor){return false;}
   /** Only an independently proved same-file durable origin marker may advance. */
   default CorrectedOriginNativeSave.DurableProof durablePrevious(MinecraftServer s,class_3218 w,class_3222 actor){return null;}
   default boolean exactCurrentDurable(MinecraftServer s,class_3218 w,class_3222 actor,CorrectedOriginNativeSave.DurableProof proof,long tick){return false;}
   default boolean independentFreshOrigin(MinecraftServer s,class_3218 w,class_3222 actor){return false;}
   default boolean reserveBefore(Preflight exact){return false;}
   default boolean submitPlannedClass(Preflight exact){return false;}
   default boolean submitPlannedRoute(Preflight exact){return false;}
   default boolean retainsBefore(Preflight exact){return false;}
   default boolean retainsMissed(Preflight exact){return false;}
   default boolean retainsGuardianMissed(CorrectedGuardianClassObserver.Planned p,CorrectedOriginMarker expected){return false;}
   default void observed(Observation exact){}
   default boolean exactPaidFileCurrent(MinecraftServer s,class_3218 w,class_3222 actor,CorrectedPaidStarterProof proof){return false;}
   default boolean exactPaidResumeCurrent(MinecraftServer s,class_3218 w,class_3222 actor,CorrectedStarterServiceWriter.ResumeProof proof){return false;}
   default boolean exactRespawnRealm(MinecraftServer s,class_3218 w,class_3222 actor,int realm){return false;}
   default boolean submitStarterInput(ServiceInput exact){return false;}
 }
 /** Opaque actual stock menu Apply materials input; old function payment
  * remains blocked, a separately reviewed native starter preview may queue. */
 public static final class ServiceInput{
  private final class_3222 actor;private final class_7822 session;private final int realm;private final long tick;
  private ServiceInput(class_3222 a,class_7822 s,int r,long t){actor=a;session=s;realm=r;tick=t;}
  public class_3222 actor(){return actor;}public UUID session(){return session.comp_1085();}public int realm(){return realm;}public long tick(){return tick;}
 }
 public static final class Preflight{
  private final CorrectedOriginMarker before,expected;private final class_3222 actor;private final class_7822 session;private final long observed;
  private Preflight(CorrectedOriginMarker before,CorrectedOriginMarker expected,class_3222 actor,class_7822 session,long observed){this.before=before;this.expected=expected;this.actor=actor;this.session=session;this.observed=observed;}
  public long observed(){return observed;}
  public CorrectedOriginMarker before(){return before;}public CorrectedOriginMarker expected(){return expected;}public String intentSha(){return expected.digest();}
  public class_3222 actor(){return actor;}
 }
 public static final class Observation{
   private final CorrectedOriginMarker before,after;private final class_3222 actor;private final class_7822 session;private final class_1799[] inventory;private final int selected;private final CorrectedStarterServiceWriter.ResumeProof resume;
   private Observation(CorrectedOriginMarker b,CorrectedOriginMarker a,class_3222 actor,class_7822 session,class_1799[] inv){this(b,a,actor,session,inv,null);}
   private Observation(CorrectedOriginMarker b,CorrectedOriginMarker a,class_3222 actor,class_7822 session,class_1799[] inv,CorrectedStarterServiceWriter.ResumeProof resume){before=b;after=a;this.actor=actor;this.session=session;inventory=copy(inv);selected=actor.method_31548().field_7545;this.resume=resume;}
   public CorrectedOriginMarker before(){return before;}public CorrectedOriginMarker after(){return after;}
   public String intentSha(){return after.digest();}
   class_3222 actor(){return actor;}class_7822 session(){return session;}class_1799[] inventory(){return copy(inventory);}int selected(){return selected;}CorrectedStarterServiceWriter.ResumeProof resume(){return resume;}
 }
 private record Point(int x,int y,int z,String floor){}
 private static final List<Point> HOME=List.of(new Point(-1176,116,-502,"minecraft:polished_andesite"),new Point(672,79,290,"minecraft:andesite"),new Point(-896,104,673,"minecraft:polished_tuff"));
 private static final List<Point> MOUTH=List.of(new Point(-1285,108,-473,"minecraft:tuff"),new Point(919,69,615,"minecraft:clay"),new Point(-991,90,598,"minecraft:smooth_basalt"));
 private static final List<Point> FIELD=List.of(new Point(-1285,105,-436,"minecraft:andesite"),new Point(959,67,612,"minecraft:polished_tuff"),new Point(-1017,86,627,"minecraft:tuff"));
 private static final String ARRIVAL="origins_canonical_arrival:tick",CLASS="origins_canonical_class:tick",SERVICE="origins_canonical_contract:tick";
 private record Scores(int realm,int home,int role,int xp,int level,int points,List<Integer> talents,int route,int step,int input,int request,int protection,int slot1){}
 private static final class RouteIngress{final Preflight pre;final String function;final Scores before;final class_1799[] inventory;final int selected;boolean released;RouteIngress(Preflight p,String f,Scores b,class_1799[] inv,int selected){pre=p;function=f;before=b;inventory=copy(inv);this.selected=selected;}}
 private static final class ClassIngress{final Preflight pre;final Scores before;final class_1799[] inventory;final int selected,pick;boolean released;ClassIngress(Preflight p,Scores b,class_1799[] inv,int selected,int pick){pre=p;before=b;inventory=copy(inv);this.selected=selected;this.pick=pick;}}
 private record Pending(String phase,int realm,int role,String function, class_3222 actor,class_7822 session,class_2535 channel,CorrectedOriginMarker before,Scores scores,class_1799[] inventory,int selected,long tick,Preflight preflight){}
 private final MinecraftServer server;private final class_3218 world;private final Host host;private final CorrectedOriginScope scope;private final CorrectedNativeOwnerFence fence;private final java.util.function.BooleanSupplier registryCurrent;private final Field connection;
 private String top;private long topTick;private final Map<UUID,Pending> pending=new LinkedHashMap<>();private final Map<UUID,ClassIngress> classIngress=new HashMap<>();private final Map<UUID,RouteIngress> routeIngress=new HashMap<>();private final Set<UUID> poisoned=new HashSet<>();private boolean closed;
 private CorrectedOriginNativeObserver(MinecraftServer s,class_3218 w,Host h,CorrectedOriginScope scope,CorrectedNativeOwnerFence fence,java.util.function.BooleanSupplier registry,Field f){server=s;world=w;host=h;this.scope=scope;this.fence=fence;registryCurrent=registry;connection=f;}
 private static synchronized CorrectedOriginNativeObserver active(MinecraftServer s){return ACTIVE.get(s);}
 public static boolean transformed(){return TopMounted.class.isAssignableFrom(class_2991.class)&&NestedMounted.class.isAssignableFrom(class_8862.class);}
 public static CorrectedOriginNativeObserver armWoodland(boolean requested,MinecraftServer s,class_3218 w,Host host,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
  if(!requested||permit==null||files==null||code==null||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedOriginNativeObserver.class)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  return arm(s,w,host,CorrectedOriginScope.from(permit.scope()),fence,()->Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit)&&code.matches(permit));
 }
 private static synchronized CorrectedOriginNativeObserver arm(MinecraftServer s,class_3218 w,Host h,CorrectedOriginScope scope,CorrectedNativeOwnerFence fence,java.util.function.BooleanSupplier registry){
  if(h==null||scope==null||!scope.exact()||!fenceMatches(s,scope,fence)||!transformed()||!FiftyRegionalAdmission.runtime(s,w)||ACTIVE.containsKey(s))return null;
  try{var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
   var out=new CorrectedOriginNativeObserver(s,w,h,scope,fence,registry,f);if(!out.current(w.method_8510()))return null;ACTIVE.put(s,out);return out;
  }catch(Exception|LinkageError denied){return null;}
 }
 private boolean current(long t){try{return !closed&&world.method_8510()==t&&registryCurrent.getAsBoolean()&&host.currentCorrectedRuntime(server,world,scope,t)&&fenceMatches(server,scope,fence)&&world.method_8510()==t;}catch(RuntimeException|LinkageError denied){return false;}}
 static boolean fenceMatches(MinecraftServer s,CorrectedOriginScope scope,CorrectedNativeOwnerFence fence){
  if(fence==null||scope==null||s==null||!s.method_18854()||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;
  var f=fence.scope();return scope.world().equals(f.world())&&scope.deployment().equals(f.deployment())&&scope.stage().equals(f.stage())&&scope.archive().equals(f.geometry())&&scope.packset().equals(f.packset());
 }
 private CorrectedOriginMarker durable(class_3222 actor){
  var p=host.durablePrevious(server,world,actor);long t=world.method_8510();
  return p!=null&&p.marker().scope().equals(scope)&&host.exactCurrentDurable(server,world,actor,p,t)?p.marker():null;
 }
 static boolean allowedTop(String id){return ARRIVAL.equals(id)||CLASS.equals(id)||SERVICE.equals(id);}
 public static void beginTop(class_2158<?> f,class_2168 source){
   if(f==null||source==null||!nativePath())return;var x=active(source.method_9211());if(x==null)return;
   String id=f.comp_1994().toString();if(!allowedTop(id))return;
   long t=x.world.method_8510();if(x.top!=null||!x.current(t)){x.pending.clear();x.poisoned.clear();x.top=null;return;}x.top=id;x.topTick=t;x.pending.clear();x.poisoned.clear();
 }
 static boolean protectedFunction(String id){
  return id!=null&&(id.matches("origins_canonical_arrival:(choose|respawn)/(articuno|zapdos|moltres)")||(id.equals("origins_canonical_class:input")||id.matches("origins_canonical_class:adopt/[1-5]"))||id.matches("origins_canonical_talents:choose/(2|4|7|10)/[ab]")||id.matches("origins_canonical_tool_issue:issue/(articuno|zapdos|moltres)")||id.matches("origins_canonical_contract:(start|mouth|field|finish|cancel)/(articuno|zapdos|moltres)")||id.matches("origins_canonical_contract:onboarding/(articuno|zapdos|moltres)/[1-3]"));
 }
 public static boolean withholdNested(class_8868<?> f,class_8839<?> source){
  if(f==null||!(source instanceof class_2168 cmd))return false;var x=active(cmd.method_9211());String id=f.comp_1994().toString();
  if(x==null||!protectedFunction(id))return false;
  // Stock talent points are not an authority over the corrected native profile.
  if(id.startsWith("origins_canonical_talents:choose/")||id.startsWith("origins_canonical_tool_issue:issue/"))return true;
  if(!nativePath()||x.top==null||cmd.method_9225()!=x.world||!(cmd.method_9228() instanceof class_3222 a))return true;
  // Old stock starter finish pays inventory and score directly. It cannot be
  // used in corrected scope until the distinct actual corrected paid writer
  // exists. Cancellation after durable MOUTH/FIELD would regress signed progress.
  if(id.startsWith("origins_canonical_contract:finish/")){
   try{int realm=realm(id.substring(id.lastIndexOf('/')+1));var prior=x.durable(a);var sess=a.method_45163();
    if(realm!=0&&SERVICE.equals(x.top)&&x.current(x.topTick)&&prior!=null&&"FIELD".equals(prior.phase())&&prior.realm()==realm&&score(x.world.method_8428(),a,"owxw_contract")==3&&x.at(a,HOME.get(realm-1),.9)&&FiftyRegionalAdmission.actor(x.server,x.world,a,sess,(class_2535)x.connection.get(a.field_13987))&&x.host.submitStarterInput(new ServiceInput(a,sess,realm,x.topTick)))a.method_7353(class_2561.method_43470("Hold position while the repair service is recorded."),true);
   }catch(Exception|LinkageError denied){/* stock payment remains denied */}
   return true;
  }
  if(id.startsWith("origins_canonical_contract:onboarding/")){
   var pieces=id.split("/");if(pieces.length!=3||pieces[2].equals("3")||!SERVICE.equals(x.top)||!x.current(x.topTick))return true;
   var p=x.pending.get(a.method_5667());return p==null||p.actor()!=a||p.realm()!=realm(pieces[1])||!(pieces[2].equals("1")?p.phase().equals("MOUTH"):p.phase().equals("FIELD"))||!x.host.retainsBefore(p.preflight());
  }
  if(id.startsWith("origins_canonical_contract:start/")){
   int realm=realm(id.substring(id.lastIndexOf('/')+1));var p=x.durable(a);
   return realm==0||p==null||!"CLASS".equals(p.phase())||p.realm()!=realm||!SERVICE.equals(x.top)||!x.current(x.topTick)||!x.at(a,HOME.get(realm-1),.9);
  }
  if(id.startsWith("origins_canonical_arrival:respawn/")){
   int realm=realm(id.substring(id.lastIndexOf('/')+1));return realm==0||!ARRIVAL.equals(x.top)||!x.current(x.topTick)||!x.host.exactRespawnRealm(x.server,x.world,a,realm);
  }
  if(id.startsWith("origins_canonical_contract:cancel/")){
   var p=x.durable(a);return x.routeIngress.containsKey(a.method_5667())||x.classIngress.containsKey(a.method_5667())||p==null||!p.phase().equals("CLASS")||!x.current(x.topTick)||!x.top.equals(SERVICE);
  }
  if(id.equals("origins_canonical_class:input"))return !x.classInput(a);
  return !x.schedule(id,a);
 }
 private static int score(class_269 b,class_9015 who,String name){var o=b.method_1170(name);if(o==null)return Integer.MIN_VALUE;var v=b.method_55430(who,o);return v==null?Integer.MIN_VALUE:v.method_55397();}
 private Scores scores(class_3222 a,int realm){var b=world.method_8428();return new Scores(score(b,a,"owz_realm"),score(b,a,"owpa_home"),score(b,a,"owzp_class"),score(b,a,"owzp_xp"),score(b,a,"owzp_lv"),score(b,a,"owzp_pt"),List.of(score(b,a,"owzp_t2"),score(b,a,"owzp_t4"),score(b,a,"owzp_t7"),score(b,a,"owzp_t10")),score(b,a,"owxw_r"+realm),score(b,a,"owxw_xp_step"),score(b,a,"owca_input"),score(b,a,"owpa_request"),score(b,a,"owz_entry_safe"),score(b,a,"owpa_slot1"));}
 private static class_1799[] inventory(class_3222 a){var out=new class_1799[41];for(int i=0;i<41;i++)out[i]=a.method_31548().method_5438(i).method_7972();return out;}
 private static class_1799[] copy(class_1799[] a){return Arrays.stream(a).map(class_1799::method_7972).toArray(class_1799[]::new);}
 static boolean sameInventory(class_1799[] a,class_1799[] b){if(a==null||b==null||a.length!=41||b.length!=41)return false;for(int i=0;i<41;i++)if(a[i].method_7947()!=b[i].method_7947()||!class_1799.method_31577(a[i],b[i]))return false;return true;}
 private boolean at(class_3222 a,Point p,double range){
   if(!world.method_8398().method_12123(p.x>>4,p.z>>4)||Math.abs(a.method_23317()-p.x-.5)>range||Math.abs(a.method_23318()-p.y)>.12||Math.abs(a.method_23321()-p.z-.5)>range)return false;
   return p.floor.equals(class_7923.field_41175.method_10221(world.method_8320(new class_2338(p.x,p.y-1,p.z)).method_26204()).toString())&&world.method_8320(new class_2338(p.x,p.y,p.z)).method_26215()&&world.method_8320(new class_2338(p.x,p.y+1,p.z)).method_26215();
 }
 private static int realm(String s){return switch(s){case "articuno"->1;case "zapdos"->2;case "moltres"->3;default->0;};}
 private static boolean none(int x){return x==0||x==Integer.MIN_VALUE;}
 /** Actual stock CLASS input clears owpa_pick BEFORE adopt. Holding here
  * preserves the original client click while the independent worker commits
  * RESERVED and STARTED for the exact planned native tick. */
 private boolean classInput(class_3222 a){
  try{
   if(!CLASS.equals(top)||!current(topTick)||a.field_13987==null)return false;int pick=score(world.method_8428(),a,"owpa_pick");
   var existing=classIngress.get(a.method_5667());if(pick<1||pick>5)return existing==null; // menu/legacy reserved notice only
   var prior=durable(a);var session=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);
   if(prior==null||!prior.phase().equals("HOME")||!FiftyRegionalAdmission.actor(server,world,a,session,channel)||!at(a,HOME.get(prior.realm()-1),2))return false;
   var before=scores(a,prior.realm());if(before.realm!=prior.realm()||!none(before.home)||!none(before.role)||!none(before.xp)||!none(before.level)||!none(before.points)||before.protection>0)return false;
   var inv=inventory(a);int selected=a.method_31548().field_7545;
   if(existing!=null){var pre=existing.pre;long due=pre.expected.savedTick();
    if(existing.released||topTick!=due||pre.actor!=a||pre.session!=session||!prior.equals(pre.before)||existing.pick!=pick||!before.equals(existing.before)||selected!=existing.selected||!sameInventory(existing.inventory,inv)||!host.retainsBefore(pre))return false;
    existing.released=true;return true;
   }
   if(classIngress.size()>=50)return false;long due=Math.addExact(topTick,8);var talents=List.of(0,0,0,0);String id="origins_canonical_class:adopt/"+pick;
   String proof=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-ACTUAL-ORIGIN-FUNCTION-V1",scope.fields(),id,FiftyRegionalAdmission.hex(a.method_5667()),FiftyRegionalAdmission.hex(session.comp_1085()),due,prior.digest(),prior.realm(),pick,0,1,0,talents)));
   var expected=new CorrectedOriginMarker(a.method_5667(),session.comp_1085(),scope,"CLASS",prior.realm(),pick,0,1,0,talents,2,due,prior.digest(),proof);var pre=new Preflight(prior,expected,a,session,topTick);
   if(expected.follows(prior)&&host.submitPlannedClass(pre)){classIngress.put(a.method_5667(),new ClassIngress(pre,before,inv,selected,pick));a.method_7353(class_2561.method_43470("Hold position briefly while your class is recorded."),true);}
   return false; // never let stock reset/consume the input before actual planned tick.
  }catch(Exception|LinkageError denied){return false;}
 }
 private static Scores afterClassInput(Scores b,int role){return new Scores(b.realm,b.home,b.role,b.xp,b.level,b.points,b.talents,b.route,b.step,b.input,role,b.protection,b.slot1);}
 private boolean schedule(String id,class_3222 a){
   try{
     if(!current(topTick)||a.field_13987==null||poisoned.contains(a.method_5667())||pending.size()>=50)return false;
     var session=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);if(!FiftyRegionalAdmission.actor(server,world,a,session,channel))return false;
     String phase;int realm,role=0;var prior=durable(a);
     if(top.equals(ARRIVAL)&&id.startsWith("origins_canonical_arrival:choose/")){
       phase="HOME";realm=realm(id.substring(id.lastIndexOf('/')+1));if(realm==0||prior!=null||host.durablePrevious(server,world,a)!=null||!host.noLegacyOrEarned(server,world,a)||!host.independentFreshOrigin(server,world,a)||Math.hypot(a.method_23317()+89.5,a.method_23321()+100.5)>6||Math.abs(a.method_23318()-76)>1)return false;
     }else if(top.equals(CLASS)&&id.startsWith("origins_canonical_class:adopt/")){
       phase="CLASS";role=Integer.parseInt(id.substring(id.lastIndexOf('/')+1));if(role<1||role>5||prior==null||!prior.phase().equals("HOME"))return false;realm=prior.realm();
       if(!at(a,HOME.get(realm-1),2))return false;
     }else if(top.equals(SERVICE)&&(id.startsWith("origins_canonical_contract:mouth/")||id.startsWith("origins_canonical_contract:field/"))){
       phase=id.contains(":mouth/")?"MOUTH":"FIELD";realm=realm(id.substring(id.lastIndexOf('/')+1));if(prior==null||!prior.phase().equals(phase.equals("MOUTH")?"CLASS":"MOUTH")||prior.realm()!=realm||realm==0)return false;role=prior.role();
       if(!at(a,(phase.equals("MOUTH")?MOUTH:FIELD).get(realm-1),.9))return false;
     }else return false;
     var before=scores(a,realm);
     if(phase.equals("HOME")&&(!none(before.realm)||before.input!=realm*10||!none(before.role)))return false;
     if(phase.equals("CLASS")&&(before.realm!=realm||!none(before.home)||!none(before.role)||before.request!=role||!none(before.xp)||!none(before.level)||!none(before.points)||before.protection>0))return false;
     if(phase.equals("MOUTH")&&(before.realm!=realm||before.home!=realm||before.role!=role||before.xp!=0||before.level!=1||before.points!=0||before.route!=1||!none(before.step)||before.protection>0))return false;
     if(phase.equals("FIELD")&&(before.realm!=realm||before.home!=realm||before.role!=role||before.xp!=1||before.level!=2||before.points!=prior.points()||!before.talents.equals(prior.talents())||before.route!=2||before.step!=1||before.protection>0))return false;
     if(prior!=null&&(!prior.valid()||!prior.owner().equals(a.method_5667())||!prior.scope().equals(scope)))return false;
     if(pending.containsKey(a.method_5667())){pending.remove(a.method_5667());poisoned.add(a.method_5667());return false;}
     int xp=phase.equals("HOME")||phase.equals("CLASS")?0:phase.equals("MOUTH")?1:2,level=xp==0?1:2,points=xp==0?0:phase.equals("MOUTH")?1:prior.points();var talents=xp==0?List.of(0,0,0,0):prior.talents();
     String priorSha=prior==null?"none":prior.digest();String markerProof=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-ACTUAL-ORIGIN-FUNCTION-V1",scope.fields(),id,FiftyRegionalAdmission.hex(a.method_5667()),FiftyRegionalAdmission.hex(session.comp_1085()),topTick,priorSha,realm,role,xp,level,points,talents)));
     var expected=new CorrectedOriginMarker(a.method_5667(),session.comp_1085(),scope,phase,realm,role,xp,level,points,talents,prior==null?1:prior.revision()+1,topTick,priorSha,markerProof);if(!expected.follows(prior))return false;
     var pre=new Preflight(prior,expected,a,session,topTick);var snapshot=inventory(a);int selected=a.method_31548().field_7545;
     if(phase.equals("CLASS")){
       var ingress=classIngress.get(a.method_5667());if(ingress==null||!ingress.released||ingress.pre.actor!=a||ingress.pre.session!=session||!ingress.pre.expected.equals(expected)||!afterClassInput(ingress.before,role).equals(before)||score(world.method_8428(),a,"owpa_pick")!=0||ingress.selected!=selected||!sameInventory(ingress.inventory,snapshot))return false;pre=ingress.pre;
     }else{
       var ingress=routeIngress.get(a.method_5667());
       if(ingress==null){
         if(routeIngress.size()>=50)return false;long due=Math.addExact(topTick,8);
         String plannedProof=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-ACTUAL-ORIGIN-FUNCTION-V1",scope.fields(),id,FiftyRegionalAdmission.hex(a.method_5667()),FiftyRegionalAdmission.hex(session.comp_1085()),due,priorSha,realm,role,xp,level,points,talents)));
         var planned=new CorrectedOriginMarker(a.method_5667(),session.comp_1085(),scope,phase,realm,role,xp,level,points,talents,prior==null?1:prior.revision()+1,due,priorSha,plannedProof);
         var request=new Preflight(prior,planned,a,session,topTick);
         if(planned.follows(prior)&&host.submitPlannedRoute(request)){routeIngress.put(a.method_5667(),new RouteIngress(request,id,before,snapshot,selected));a.method_7353(class_2561.method_43470("Hold position briefly while this milestone is recorded."),true);}
         return false; // stock HOME choice and MOUTH/FIELD proximity continually retry, no score write.
       }
       if(!id.equals(ingress.function)||ingress.pre.actor!=a||ingress.pre.session!=session||!Objects.equals(ingress.pre.before,prior)||!ingress.pre.expected.equals(expected)||!ingress.before.equals(before)||ingress.selected!=selected||!sameInventory(ingress.inventory,snapshot))return false;
       pre=ingress.pre;
     }
     if(!host.retainsBefore(pre)||!current(topTick)||!before.equals(scores(a,realm))||!sameInventory(snapshot,inventory(a))||selected!=a.method_31548().field_7545)return false;
     if(!phase.equals("CLASS"))routeIngress.get(a.method_5667()).released=true;
     pending.put(a.method_5667(),new Pending(phase,realm,role,id,a,session,channel,prior,before,snapshot,selected,topTick,pre));return true;
   }catch(ReflectiveOperationException|GeneralSecurityException|RuntimeException|LinkageError denied){return false;}
 }
 /** Distinct successor Guardian command must supply actual native opaque
  * observation, independently held HOME and exact acknowledged owner lease. */
 public boolean consumeGuardian(class_3222 a,CorrectedGuardianClassObserver.Observation proof){
  if(closed||a==null||proof==null||!server.method_18854())return false;
  try{
   long t=world.method_8510();var prior=durable(a);if(!current(t)||prior==null||!prior.phase().equals("HOME")||!scope.fields().equals(proof.scope())||!prior.digest().equals(proof.priorHomeDigest())||prior.realm()!=proof.realm()||proof.role()!=6||a!=proof.actor()||a.field_13987!=proof.connection()||!a.method_5667().equals(proof.owner())||!proof.current(server,world,a))return false;
   var sess=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);
   if(!sess.comp_1085().equals(proof.session())||!FiftyRegionalAdmission.actor(server,world,a,sess,channel)||!at(a,HOME.get(prior.realm()-1),2))return false;
   var x=scores(a,prior.realm());var zero=List.of(0,0,0,0);
   if(x.realm!=prior.realm()||x.home!=prior.realm()||x.role!=6||x.xp!=0||x.level!=1||x.points!=0||!x.talents.equals(zero)||x.slot1!=1)return false;
   var marker=new CorrectedOriginMarker(prior.owner(),proof.session(),scope,"CLASS",prior.realm(),6,0,1,0,zero,2,proof.savedTick(),prior.digest(),proof.digest());var inv=inventory(a);
   if(!marker.follows(prior)||!proof.current(server,world,a)||!Objects.equals(prior,durable(a))||!current(t))return false;
   host.observed(new Observation(prior,marker,a,sess,inv));return true;
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Independent actual corrected paid economy source; old historical
  * FinalStarterServiceProof cannot enter this method. */
 public boolean consumePaid(class_3222 a,CorrectedPaidStarterProof service){
  if(closed||a==null||service==null||!server.method_18854())return false;
  try{
   long t=world.method_8510();var prior=durable(a);if(!current(t)||prior==null||!prior.phase().equals("FIELD")||prior.revision()!=4||a.field_13987==null)return false;
   var session=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);
   if(!FiftyRegionalAdmission.actor(server,world,a,session,channel)||!at(a,HOME.get(prior.realm()-1),.9)||!service.matches(scope,prior,a.method_5667(),session.comp_1085(),t)||!host.exactPaidFileCurrent(server,world,a,service))return false;
   var after=scores(a,prior.realm());if(after.realm!=prior.realm()||after.home!=prior.realm()||after.role!=prior.role()||after.xp!=3||after.level!=3||after.points!=service.pointsAfter()||!after.talents.equals(service.talents())||after.route!=4||after.step!=3||after.protection>0)return false;
   var marker=new CorrectedOriginMarker(prior.owner(),session.comp_1085(),scope,"PAID",prior.realm(),prior.role(),3,3,service.pointsAfter(),service.talents(),5,service.savedTick(),prior.digest(),service.receiptSha());var inv=inventory(a);
   if(!marker.follows(prior)||!host.exactPaidFileCurrent(server,world,a,service)||!Objects.equals(prior,durable(a))||!current(t))return false;
   host.observed(new Observation(prior,marker,a,session,inv));return true;
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Distinct actual recovered paid source/current-session continuation,
  * original source session and digest remain immutable. No second debit. */
 public boolean consumePaidResume(class_3222 a,CorrectedStarterServiceWriter.ResumeProof service){
  if(closed||a==null||service==null||!server.method_18854())return false;
  try{long t=world.method_8510();var prior=durable(a);if(!current(t)||prior==null||!prior.phase().equals("FIELD")||a.field_13987==null||!scope.equals(service.scope())||!prior.digest().equals(service.priorDigest())||!a.method_5667().equals(service.owner())||prior.role()!=service.role()||prior.realm()!=service.realm()||!service.current(server,world,a)||!host.exactPaidResumeCurrent(server,world,a,service))return false;
   var session=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);if(!session.comp_1085().equals(service.currentSession())||!FiftyRegionalAdmission.actor(server,world,a,session,channel)||!at(a,HOME.get(prior.realm()-1),.9))return false;
   // Opaque native resume proof allows only exact old/new mirror values; actual already-durable paid attachment is authority. The ORIGIN one-use save repairs mirror under its own exclusive token.
   var marker=new CorrectedOriginMarker(prior.owner(),session.comp_1085(),scope,"PAID",prior.realm(),prior.role(),3,3,service.pointsAfter(),service.talents(),5,t,prior.digest(),service.receiptSha());var inv=inventory(a);
   if(!marker.follows(prior)||!service.current(server,world,a)||!host.exactPaidResumeCurrent(server,world,a,service)||!Objects.equals(prior,durable(a))||!current(t))return false;
   host.observed(new Observation(prior,marker,a,session,inv,service));return true;
  }catch(Exception|LinkageError denied){return false;}
 }
 public static void endTop(class_2158<?> f,class_2168 source){
   if(f==null||source==null||!nativePath())return;var x=active(source.method_9211());if(x==null||x.top==null||!x.top.equals(f.comp_1994().toString()))return;x.finish();
 }
 private void finish(){
   try{
     long t=world.method_8510();if(!current(t)||t!=topTick)return;
     for(var p:pending.values()){
       var a=p.actor;if(a.field_13987==null||connection.get(a.field_13987)!=p.channel||!(p.phase.equals("HOME")?FiftyRegionalAdmission.actorIdentity(server,world,a,p.session,p.channel):FiftyRegionalAdmission.actor(server,world,a,p.session,p.channel))||!Objects.equals(p.before,durable(a)))continue;
       if(p.phase.equals("HOME")&&(host.durablePrevious(server,world,a)!=null||!host.noLegacyOrEarned(server,world,a)||!host.independentFreshOrigin(server,world,a)))continue;
       var after=scores(a,p.realm);var inv=inventory(a);if(!sameInventory(p.inventory,inv)||a.method_31548().field_7545!=p.selected)continue;
       int xp,level,points;List<Integer> talents;boolean ok;
       switch(p.phase){
       case "HOME"->{xp=0;level=1;points=0;talents=List.of(0,0,0,0);ok=after.realm==p.realm&&after.protection>0&&at(a,HOME.get(p.realm-1),.9);}
       case "CLASS"->{xp=0;level=1;points=0;talents=List.of(0,0,0,0);ok=after.realm==p.realm&&after.home==p.realm&&after.role==p.role&&after.xp==0&&after.level==1&&after.points==0&&after.talents.equals(talents)&&after.slot1==1&&at(a,HOME.get(p.realm-1),2);}
       case "MOUTH"->{xp=1;level=2;points=1;talents=p.before.talents();ok=after.realm==p.realm&&after.home==p.realm&&after.role==p.role&&after.xp==1&&after.level==2&&after.points==1&&after.talents.equals(talents)&&after.route==2&&after.step==1&&at(a,MOUTH.get(p.realm-1),.9);}
       case "FIELD"->{xp=2;level=2;points=p.before.points();talents=p.before.talents();ok=after.realm==p.realm&&after.home==p.realm&&after.role==p.role&&after.xp==2&&after.level==2&&after.points==points&&after.talents.equals(talents)&&after.route==3&&after.step==2&&at(a,FIELD.get(p.realm-1),.9);}
       default->{continue;}
       }
       if(!ok||!host.retainsBefore(p.preflight))continue;
       String prior=p.before==null?"none":p.before.digest();String proof=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-ACTUAL-ORIGIN-FUNCTION-V1",scope.fields(),p.function,FiftyRegionalAdmission.hex(a.method_5667()),FiftyRegionalAdmission.hex(p.session.comp_1085()),t,prior,p.realm,p.role,xp,level,points,talents)));
       var mark=new CorrectedOriginMarker(a.method_5667(),p.session.comp_1085(),scope,p.phase,p.realm,p.role,xp,level,points,talents,p.before==null?1:p.before.revision()+1,t,prior,proof);
       if(mark.follows(p.before)&&mark.equals(p.preflight.expected)){host.observed(new Observation(p.before,mark,a,p.session,inv));if(p.phase.equals("CLASS"))classIngress.remove(a.method_5667());else routeIngress.remove(a.method_5667());}
     }
   }catch(Exception|LinkageError unavailable){/* no origin marker */}finally{top=null;pending.clear();poisoned.clear();}
 }
 public static final class NoEffect{
  private final CorrectedOriginNativeObserver issuer;private final Preflight pre;private final class_1799[] inventory;private final int selected;private final long observed;private final CorrectedGuardianClassObserver.Planned guardian;
  private NoEffect(CorrectedOriginNativeObserver issuer,Preflight p,class_1799[] inv,int slot,long t){this(issuer,p,inv,slot,t,null);}
  private NoEffect(CorrectedOriginNativeObserver issuer,Preflight p,class_1799[] inv,int slot,long t,CorrectedGuardianClassObserver.Planned guardian){this.issuer=issuer;pre=p;inventory=copy(inv);selected=slot;observed=t;this.guardian=guardian;}
  public CorrectedOriginMarker intended(){return pre.expected;}public CorrectedOriginMarker prior(){return pre.before;}public long observed(){return observed;}public class_3222 actor(){return pre.actor;}
  class_1799[] inventory(){return copy(inventory);}int selected(){return selected;}class_7822 session(){return pre.session;}
  boolean current(){return issuer.noEffectCurrent(this);}
 }
 NoEffect proveGuardianMissed(CorrectedGuardianClassObserver.Planned p,CorrectedOriginMarker expected){
  if(p==null||expected==null||!p.unchangedAfterDue()||!"CLASS".equals(expected.phase())||expected.role()!=6||!expected.proof().equals(p.digest())||!expected.owner().equals(p.actor().method_5667())||!host.retainsGuardianMissed(p,expected))return null;
  var prior=durable(p.actor());if(prior==null||!expected.follows(prior)||!prior.digest().equals(p.home().priorHomeDigest()))return null;
  var pre=new Preflight(prior,expected,p.actor(),p.originalSession(),p.observed());var no=new NoEffect(this,pre,p.originalInventory(),p.originalSelected(),world.method_8510(),p);return no.current()?no:null;
 }
 private static boolean sameProfileScores(Scores a,Scores b){return a.realm==b.realm&&a.home==b.home&&a.role==b.role&&a.xp==b.xp&&a.level==b.level&&a.points==b.points&&a.talents.equals(b.talents)&&a.route==b.route&&a.step==b.step&&a.protection==b.protection&&a.slot1==b.slot1;}
 private boolean noEffectCurrent(NoEffect e){
  if(e==null||e.issuer!=this||closed||!server.method_18854()||world.method_8510()!=e.observed||!current(e.observed)||e.observed<=e.intended().savedTick()||pending.containsKey(e.intended().owner())||!(e.guardian==null?host.retainsMissed(e.pre):host.retainsGuardianMissed(e.guardian,e.intended())))return false;
  try{var a=e.actor();if(a.method_45163()!=e.session()||a.field_13987==null||!FiftyRegionalAdmission.actorIdentity(server,world,a,e.session(),(class_2535)connection.get(a.field_13987))||!Objects.equals(e.prior(),durable(a))||!host.noLegacyOrEarned(server,world,a)||e.prior()==null&&(!host.independentFreshOrigin(server,world,a)||host.durablePrevious(server,world,a)!=null))return false;
   if(e.guardian!=null)return e.guardian.unchangedAfterDue()&&sameInventory(e.inventory,inventory(a))&&a.method_31548().field_7545==e.selected;
   var c=classIngress.get(e.intended().owner());var r=routeIngress.get(e.intended().owner());Scores b;if(c!=null&&r==null&&!c.released&&c.pre==e.pre)b=c.before;else if(r!=null&&c==null&&!r.released&&r.pre==e.pre)b=r.before;else return false;
   return sameProfileScores(b,scores(a,e.intended().realm()))&&sameInventory(e.inventory,inventory(a))&&a.method_31548().field_7545==e.selected;
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Actual callback never released; prior profile and native inventory still
  * exact. Separate no-effect write receipt can settle the STARTED lane. */
 NoEffect proveMissed(UUID owner,CorrectedOriginMarker intended){
  if(closed||owner==null||intended==null||!server.method_18854())return null;var c=classIngress.get(owner);var r=routeIngress.get(owner);NoEffect e=null;long t=world.method_8510();
  if(c!=null&&r==null&&!c.released&&c.pre.expected.equals(intended))e=new NoEffect(this,c.pre,c.inventory,c.selected,t);
  else if(r!=null&&c==null&&!r.released&&r.pre.expected.equals(intended))e=new NoEffect(this,r.pre,r.inventory,r.selected,t);
  return e!=null&&e.current()?e:null;
 }
 /** Native controller only: exact independently expired unstarted plan.
  * Never discard released class input or a callback already scheduled. */
 boolean expirePlanned(UUID owner,CorrectedOriginMarker expected){
  if(closed||!server.method_18854()||owner==null||expected==null||pending.containsKey(owner))return false;
  var c=classIngress.get(owner);var r=routeIngress.get(owner);if(c!=null){if(c.released||!c.pre.expected.equals(expected))return false;classIngress.remove(owner);return true;}if(r!=null){if(r.released||!r.pre.expected.equals(expected))return false;routeIngress.remove(owner);return true;}return false;
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native server thread required");closed=true;synchronized(CorrectedOriginNativeObserver.class){if(ACTIVE.get(server)==this)ACTIVE.remove(server);}pending.clear();poisoned.clear();classIngress.clear();routeIngress.clear();top=null;}
}
