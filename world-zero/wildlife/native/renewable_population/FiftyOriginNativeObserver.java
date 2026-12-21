package origins.nativeproof;
import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Actual canonical native command-function tick observation, not score-only
 * enrollment. No commands, native profile changes, save or mount. */
public final class FiftyOriginNativeObserver implements AutoCloseable{
 private static final IdentityHashMap<MinecraftServer,FiftyOriginNativeObserver> ACTIVE=new IdentityHashMap<>();
 record Frame(Class<?> owner,String method,String descriptor){}
 private static final Frame ROOT=new Frame(class_2991.class,"method_12904","(Lnet/minecraft/class_2158;Lnet/minecraft/class_2168;)V");
 private static final Frame LIST=new Frame(class_2991.class,"method_29460","(Ljava/util/Collection;Lnet/minecraft/class_2960;)V");
 private static final Frame TICK=new Frame(class_2991.class,"method_18699","()V");
 private static final Frame SERVER=new Frame(MinecraftServer.class,"method_3813","(Ljava/util/function/BooleanSupplier;)V");
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 static boolean path(List<Frame> f){for(int i=0;i<f.size();i++)if(f.get(i).owner()==ROOT.owner()&&f.get(i).method().equals(ROOT.method()))return f.get(i).equals(ROOT)&&i+3<f.size()&&f.get(i+1).equals(LIST)&&f.get(i+2).equals(TICK)&&f.get(i+3).equals(SERVER);return false;}
 private static boolean nativePath(){return WALK.walk(s->path(s.limit(48).map(x->new Frame(x.getDeclaringClass(),x.getMethodName(),x.getDescriptor())).toList()));}
 public interface Host{
   default FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
   default FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return null;}
   default byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return null;}
   /** Only an independently proved same-file durable origin marker may advance. */
   default FiftyOriginMarker durablePrevious(MinecraftServer s,class_3218 w,class_3222 actor){return null;}
   default boolean independentFreshOrigin(MinecraftServer s,class_3218 w,class_3222 actor){return false;}
   default void observed(Observation exact){}
   default boolean exactPaidFileCurrent(MinecraftServer s,class_3218 w,class_3222 actor,origins.workshop.FinalStarterServiceProof proof){return false;}
 }
 public static final class Observation{
   private final FiftyOriginMarker before,after;private final class_3222 actor;private final class_7822 session;private final class_1799[] inventory;
   private Observation(FiftyOriginMarker b,FiftyOriginMarker a,class_3222 actor,class_7822 session,class_1799[] inv){before=b;after=a;this.actor=actor;this.session=session;inventory=copy(inv);}
   public FiftyOriginMarker before(){return before;}public FiftyOriginMarker after(){return after;}
   class_3222 actor(){return actor;}class_7822 session(){return session;}class_1799[] inventory(){return copy(inventory);}
 }
 private record Point(int x,int y,int z,String floor){}
 private static final List<Point> HOME=List.of(new Point(-1176,116,-502,"minecraft:polished_andesite"),new Point(672,79,290,"minecraft:andesite"),new Point(-896,104,673,"minecraft:polished_tuff"));
 private static final List<Point> MOUTH=List.of(new Point(-1285,108,-473,"minecraft:tuff"),new Point(919,69,615,"minecraft:clay"),new Point(-991,90,598,"minecraft:smooth_basalt"));
 private static final List<Point> FIELD=List.of(new Point(-1285,105,-436,"minecraft:andesite"),new Point(959,67,612,"minecraft:polished_tuff"),new Point(-1017,86,627,"minecraft:tuff"));
 private static final String ARRIVAL="origins_canonical_arrival:tick",CLASS="origins_canonical_class:tick",SERVICE="origins_canonical_contract:tick";
 private record Scores(int realm,int home,int role,int xp,int level,int points,List<Integer> talents,int route,int step,int input,int request,int protection,int slot1){}
 private record Pending(String phase,int realm,int role,String function, class_3222 actor,class_7822 session,class_2535 channel,FiftyOriginMarker before,Scores scores,class_1799[] inventory,long tick){}
 private final MinecraftServer server;private final class_3218 world;private final Host host;private final FiftyRegionalAdmission.Scope scope;private final SecretKey stageKey;private final FiftyStage33NativeInventory.Witness files;private final Field connection;
 private String top;private long topTick;private final Map<UUID,Pending> pending=new LinkedHashMap<>();private final Set<UUID> poisoned=new HashSet<>();private boolean closed;
 private FiftyOriginNativeObserver(MinecraftServer s,class_3218 w,Host h,FiftyRegionalAdmission.Scope scope,SecretKey key,FiftyStage33NativeInventory.Witness files,Field f){server=s;world=w;host=h;this.scope=scope;stageKey=key;this.files=files;connection=f;}
 private static synchronized FiftyOriginNativeObserver active(MinecraftServer s){return ACTIVE.get(s);}
 public static synchronized FiftyOriginNativeObserver arm(boolean requested,MinecraftServer s,class_3218 w,Host h,SecretKey key,FiftyStage33NativeInventory.Witness files){
   if(!requested||h==null||key==null||files==null||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||ACTIVE.containsKey(s))return null;
   try{var scope=h.independentlyReviewedScope(s,w);if(scope==null||!scope.exact())return null;var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
     var out=new FiftyOriginNativeObserver(s,w,h,scope,key,files,f);if(!out.current(w.method_8510()))return null;ACTIVE.put(s,out);return out;
   }catch(Exception|LinkageError denied){return null;}
 }
 private boolean current(long t){try{var r=host.currentStageReview(server,world,t);return !closed&&FiftyRegionalAdmission.runtime(server,world)&&scope.equals(host.independentlyReviewedScope(server,world))&&r!=null&&FiftyRegionalAdmission.trustedStage(server,world,scope,r,host.stageReviewTag(r),stageKey,files,t)&&r.equals(host.currentStageReview(server,world,t));}catch(Exception|LinkageError denied){return false;}}
 static boolean allowedTop(String id){return ARRIVAL.equals(id)||CLASS.equals(id)||SERVICE.equals(id);}
 public static void beginTop(class_2158<?> f,class_2168 source){
   if(f==null||source==null||!nativePath())return;var x=active(source.method_9211());if(x==null)return;
   String id=f.comp_1994().toString();if(!allowedTop(id))return;
   long t=x.world.method_8510();if(x.top!=null||!x.current(t)){x.pending.clear();x.poisoned.clear();x.top=null;return;}x.top=id;x.topTick=t;x.pending.clear();x.poisoned.clear();
 }
 public static void scheduled(class_8868<?> f,class_8839<?> source){
   if(f==null||!(source instanceof class_2168 cmd)||!nativePath())return;var x=active(cmd.method_9211());if(x==null||x.top==null||cmd.method_9225()!=x.world||!(cmd.method_9228() instanceof class_3222 a))return;
   x.schedule(f.comp_1994().toString(),a);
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
 private void schedule(String id,class_3222 a){
   try{
     if(!current(topTick)||a.field_13987==null||poisoned.contains(a.method_5667())||pending.size()>=50)return;
     var session=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);if(!FiftyRegionalAdmission.actor(server,world,a,session,channel))return;
     String phase;int realm,role=0;var prior=host.durablePrevious(server,world,a);
     if(top.equals(ARRIVAL)&&id.startsWith("origins_canonical_arrival:choose/")){
       phase="HOME";realm=realm(id.substring(id.lastIndexOf('/')+1));if(realm==0||prior!=null||!host.independentFreshOrigin(server,world,a)||Math.hypot(a.method_23317()+89.5,a.method_23321()+100.5)>6||Math.abs(a.method_23318()-76)>1)return;
     }else if(top.equals(CLASS)&&id.startsWith("origins_canonical_class:adopt/")){
       phase="CLASS";role=Integer.parseInt(id.substring(id.lastIndexOf('/')+1));if(role<1||role>5||prior==null||!prior.phase().equals("HOME"))return;realm=prior.realm();
       if(!at(a,HOME.get(realm-1),2))return;
     }else if(top.equals(SERVICE)&&(id.startsWith("origins_canonical_contract:mouth/")||id.startsWith("origins_canonical_contract:field/"))){
       phase=id.contains(":mouth/")?"MOUTH":"FIELD";realm=realm(id.substring(id.lastIndexOf('/')+1));if(prior==null||!prior.phase().equals(phase.equals("MOUTH")?"CLASS":"MOUTH")||prior.realm()!=realm||realm==0)return;role=prior.role();
       if(!at(a,(phase.equals("MOUTH")?MOUTH:FIELD).get(realm-1),.9))return;
     }else return;
     var before=scores(a,realm);
     if(phase.equals("HOME")&&(!none(before.realm)||before.input!=realm*10||!none(before.role)))return;
     if(phase.equals("CLASS")&&(before.realm!=realm||!none(before.home)||!none(before.role)||before.request!=role||!none(before.xp)||!none(before.level)||!none(before.points)||before.protection>0))return;
     if(phase.equals("MOUTH")&&(before.realm!=realm||before.home!=realm||before.role!=role||before.xp!=0||before.level!=1||before.points!=0||before.route!=1||!none(before.step)||before.protection>0))return;
     if(phase.equals("FIELD")&&(before.realm!=realm||before.home!=realm||before.role!=role||before.xp!=1||before.level!=2||before.points!=prior.points()||!before.talents.equals(prior.talents())||before.route!=2||before.step!=1||before.protection>0))return;
     if(prior!=null&&(!prior.valid()||!prior.owner().equals(a.method_5667())||!prior.deployment().equals(scope.deployment())||!prior.world().equals(scope.world())))return;
     if(pending.containsKey(a.method_5667())){pending.remove(a.method_5667());poisoned.add(a.method_5667());return;}
     pending.put(a.method_5667(),new Pending(phase,realm,role,id,a,session,channel,prior,before,inventory(a),topTick));
   }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){/* no marker */}
 }
 /** Independent actual economy same-player-file paid receipt, never score-only.
  * Must follow exact actual FIELD marker and current authenticated actor/session. */
 public boolean consumePaid(class_3222 a,origins.workshop.FinalStarterServiceProof service){
   if(closed||a==null||service==null||!server.method_18854())return false;
   try{
     long t=world.method_8510();var prior=host.durablePrevious(server,world,a);
     if(!current(t)||prior==null||!prior.valid()||!prior.phase().equals("FIELD")||prior.revision()!=4||a.field_13987==null)return false;
     var session=a.method_45163();var channel=(class_2535)connection.get(a.field_13987);
     if(!FiftyRegionalAdmission.actor(server,world,a,session,channel)||!at(a,HOME.get(prior.realm()-1),.9)||!paidMatches(scope,prior,service,a.method_5667(),session.comp_1085(),t)||!host.exactPaidFileCurrent(server,world,a,service))return false;
     var after=scores(a,prior.realm());if(after.realm!=prior.realm()||after.home!=prior.realm()||after.role!=prior.role()||after.xp!=3||after.level!=3||after.points!=service.pointsAfter()||!after.talents.equals(service.talents())||after.route!=4||after.step!=3||after.protection>0)return false;
     var mark=new FiftyOriginMarker(prior.owner(),scope.deployment(),scope.world(),session.comp_1085(),scope.archive(),scope.policy(),scope.stage(),scope.packset(),"PAID",prior.realm(),prior.role(),3,3,service.pointsAfter(),service.talents(),5,service.savedTick(),prior.digest(),service.serviceReceiptDigest());
     var inv=inventory(a);if(!mark.follows(prior)||!host.exactPaidFileCurrent(server,world,a,service)||!Objects.equals(prior,host.durablePrevious(server,world,a))||!current(t))return false;
     host.observed(new Observation(prior,mark,a,session,inv));return true;
   }catch(Exception|LinkageError denied){return false;}
 }
 static boolean paidMatches(FiftyRegionalAdmission.Scope scope,FiftyOriginMarker p,origins.workshop.FinalStarterServiceProof service,UUID actor,UUID session,long now){
   if(service==null||p==null||!p.valid()||!p.phase().equals("FIELD")||scope==null||!scope.exact())return false;
   String realm=List.of("Articuno","Zapdos","Moltres").get(p.realm()-1);
   return scope.deployment().equals(service.deployment())&&scope.world().equals(service.world())&&scope.archive().equals(service.geometry())&&scope.policy().equals(service.policy())&&scope.stage().equals(service.stage())&&scope.packset().equals(service.packset())
     &&p.owner().equals(actor)&&actor.equals(service.actor())&&session.equals(service.session())&&realm.equals(service.realm())&&p.role()==service.role()&&p.revision()==service.priorRevision()&&p.digest().equals(service.priorEnrollmentDigest())
     &&p.xp()==service.xpBefore()&&p.level()==service.levelBefore()&&service.milestoneBefore()==2&&service.milestoneAfter()==3&&service.xpAfter()==3&&service.levelAfter()==3&&p.points()==service.pointsBefore()&&service.pointsAfter()==p.points()+1&&p.talents().equals(service.talents())
     &&service.savedTick()>=p.savedTick()&&service.savedTick()<=now&&FiftyRegionalAdmission.digest(service.serviceReceiptDigest())&&FiftyRegionalAdmission.digest(service.nativeFileSha());
 }
 public static void endTop(class_2158<?> f,class_2168 source){
   if(f==null||source==null||!nativePath())return;var x=active(source.method_9211());if(x==null||x.top==null||!x.top.equals(f.comp_1994().toString()))return;x.finish();
 }
 private void finish(){
   try{
     long t=world.method_8510();if(!current(t)||t!=topTick)return;
     for(var p:pending.values()){
       var a=p.actor;if(a.field_13987==null||connection.get(a.field_13987)!=p.channel||!(p.phase.equals("HOME")?FiftyRegionalAdmission.actorIdentity(server,world,a,p.session,p.channel):FiftyRegionalAdmission.actor(server,world,a,p.session,p.channel))||!Objects.equals(p.before,host.durablePrevious(server,world,a)))continue;
       var after=scores(a,p.realm);var inv=inventory(a);if(!sameInventory(p.inventory,inv))continue;
       int xp,level,points;List<Integer> talents;boolean ok;
       switch(p.phase){
       case "HOME"->{xp=0;level=1;points=0;talents=List.of(0,0,0,0);ok=after.realm==p.realm&&after.protection>0&&at(a,HOME.get(p.realm-1),.9);}
       case "CLASS"->{xp=0;level=1;points=0;talents=List.of(0,0,0,0);ok=after.realm==p.realm&&after.home==p.realm&&after.role==p.role&&after.xp==0&&after.level==1&&after.points==0&&after.talents.equals(talents)&&after.slot1==1&&at(a,HOME.get(p.realm-1),2);}
       case "MOUTH"->{xp=1;level=2;points=1;talents=p.before.talents();ok=after.realm==p.realm&&after.home==p.realm&&after.role==p.role&&after.xp==1&&after.level==2&&after.points==1&&after.talents.equals(talents)&&after.route==2&&after.step==1&&at(a,MOUTH.get(p.realm-1),.9);}
       case "FIELD"->{xp=2;level=2;points=p.before.points();talents=p.before.talents();ok=after.realm==p.realm&&after.home==p.realm&&after.role==p.role&&after.xp==2&&after.level==2&&after.points==points&&after.talents.equals(talents)&&after.route==3&&after.step==2&&at(a,FIELD.get(p.realm-1),.9);}
       default->{continue;}
       }
       if(!ok)continue;
       String prior=p.before==null?"none":p.before.digest();String proof=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-ACTUAL-ORIGIN-FUNCTION-V1",scope.fields(),p.function,FiftyRegionalAdmission.hex(a.method_5667()),FiftyRegionalAdmission.hex(p.session.comp_1085()),t,prior,p.realm,p.role,xp,level,points,talents)));
       var mark=new FiftyOriginMarker(a.method_5667(),scope.deployment(),scope.world(),p.session.comp_1085(),scope.archive(),scope.policy(),scope.stage(),scope.packset(),p.phase,p.realm,p.role,xp,level,points,talents,p.before==null?1:p.before.revision()+1,t,prior,proof);
       if(mark.follows(p.before))host.observed(new Observation(p.before,mark,a,p.session,inv));
     }
   }catch(Exception|LinkageError unavailable){/* no origin marker */}finally{top=null;pending.clear();poisoned.clear();}
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native server thread required");closed=true;synchronized(FiftyOriginNativeObserver.class){if(ACTIVE.get(server)==this)ACTIVE.remove(server);}pending.clear();poisoned.clear();top=null;}
}
