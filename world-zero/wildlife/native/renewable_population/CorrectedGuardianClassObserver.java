package origins.nativeproof;
import java.lang.reflect.Field;
import java.util.*;
import com.mojang.brigadier.context.CommandContext;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF new corrected Guardian class admission on the unchanged selected packset.
 * No old reserved class command, no role6 from score-only fixture, no Bond/gear/XP write.
 * Native original plain executor + actual Brigadier callback + independently durable HOME required. */
public final class CorrectedGuardianClassObserver implements AutoCloseable{
 public static final String COMMAND="origins_guardian", SELECTED_PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
 private static volatile CorrectedGuardianClassObserver active;private static boolean mountedOnce;
 private static final Set<String> SCOPE=Set.of("deployment","world","archive","stage","packset","policy","geometryBasis","pairSelection","soloSelection");
 private static final String POLICY="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296",GEOMETRY_BASIS="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e",PAIR="ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1",SOLO="cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09";
 private static final int MISSING=Integer.MIN_VALUE;
 record Court(int x,int y,int z,String floor){}
 private static final List<Court> COURTS=List.of(new Court(-1176,116,-502,"minecraft:polished_andesite"),new Court(672,79,290,"minecraft:andesite"),new Court(-896,104,673,"minecraft:polished_tuff"));
 public record Home(Map<String,String> scope,UUID owner,UUID session,int realm,String priorHomeDigest,Object durableHome,Object admittedSession,Object life,Object profile,Object room){
    public Home{scope=scope==null?null:Map.copyOf(scope);}
    boolean valid(){return exactScope(scope)&&real(owner)&&real(session)&&realm>=1&&realm<=3&&priorHomeDigest!=null&&priorHomeDigest.matches("[0-9a-f]{64}")&&durableHome!=null&&admittedSession!=null&&life!=null&&profile!=null&&room!=null;}
    boolean same(Home h){return h!=null&&valid()&&h.valid()&&scope.equals(h.scope)&&owner.equals(h.owner)&&session.equals(h.session)&&realm==h.realm&&priorHomeDigest.equals(h.priorHomeDigest)&&durableHome==h.durableHome&&admittedSession==h.admittedSession&&life==h.life&&profile==h.profile&&room==h.room;}}
 public interface Host{
    /** Real corrected selected HOME durable proof, actual session/life and current private actor admission. */
    Home currentHome(MinecraftServer server,class_3218 world,class_3222 actor,int tick);
    boolean exactSelectedRuntime(MinecraftServer server,class_3218 world,Map<String,String> scope,long savedTick);
    /** Reserve exclusive one-attempt native CLASS write and freeze acknowledgement. Not scoreboard authorization. */
    Object reserve(MinecraftServer server,class_3218 world,class_3222 actor,Home home,class_7472 packet,CommandContext<class_2168> exactCommand,int tick);
    boolean retains(MinecraftServer server,class_3218 world,class_3222 actor,Home home,Object operation,int tick);
    void observed(Observation exact);
    void uncertain(UUID owner,Object operation);
    default boolean plannedMode(){return false;}
    default boolean submitPlanned(Planned exact){return false;}
    default Object plannedOperation(Planned exact){return null;}
 }
 public static final class Planned{
    private final CorrectedGuardianClassObserver issuer;private final Pending original;private final long due;private final String digest;
    private Planned(CorrectedGuardianClassObserver i,Pending p,long due,String digest){issuer=i;original=p;this.due=due;this.digest=digest;}
    public class_3222 actor(){return original.actor;}public Home home(){return original.home;}public long observed(){return original.savedTick;}public long due(){return due;}public String digest(){return digest;}
    public boolean originalCurrent(){return issuer.planCurrent(this);}
    boolean unchangedAfterDue(){return issuer.missedCurrent(this);}
    class_1799[] originalInventory(){return copy(original.inventory);}int originalSelected(){return original.selected;}class_7822 originalSession(){return original.session;}
    boolean expireUnchanged(){return issuer.expire(this);}
 }
 public static final class Observation{
    private final CorrectedGuardianClassObserver issuer;private final Home home;private final class_3222 actor;private final class_3244 connection;private final class_2535 channel;
    private final class_7822 session;private final class_1799[] inventory;private final Scores after;private final Object operation;private final long savedTick;private final String digest;
    private Observation(CorrectedGuardianClassObserver i,Home h,class_3222 actor,class_3244 conn,class_2535 channel,class_7822 session,class_1799[] inv,Scores after,Object op,long tick,String digest){
        issuer=i;home=h;this.actor=actor;connection=conn;this.channel=channel;this.session=session;inventory=copy(inv);this.after=after;operation=op;savedTick=tick;this.digest=digest;}
    public UUID owner(){return home.owner;}public UUID session(){return home.session;}public int realm(){return home.realm;}public int role(){return 6;}
    public long savedTick(){return savedTick;}public Map<String,String> scope(){return home.scope;}public String priorHomeDigest(){return home.priorHomeDigest;}public String digest(){return digest;}
    public class_3222 actor(){return actor;}public class_3244 connection(){return connection;}
    public boolean current(MinecraftServer s,class_3218 w,class_3222 p){
       try{return issuer.server==s&&issuer.world==w&&p==actor&&issuer.issued.get(owner())==this&&issuer.live()&&p.field_13987==connection&&issuer.channel(connection)==channel&&p.method_45163()==session&&FiftyRegionalAdmission.actor(s,w,p,session,channel)&&home.session.equals(session.comp_1085())&&issuer.at(p,realm())&&w.method_8510()>=savedTick&&issuer.host.exactSelectedRuntime(s,w,home.scope,w.method_8510())&&issuer.host.retains(s,w,p,home,operation,s.method_3780())&&after.equals(issuer.scores(p))&&sameInventory(inventory,inventory(p));}
       catch(Exception|LinkageError ex){return false;}}
 }
 record Scores(int realm,int home,int role,int xp,int level,int points,List<Integer> talents,int protection,int death,int slot1,int training,int oldRequest,int oldPick,int classGate,int arrivalGate){}
 private record Pending(Home home,class_3222 actor,class_3244 handler,class_2535 channel,class_7822 session,class_7472 packet,Scores before,class_1799[] inventory,int selected,long savedTick,int tick){}
 private final MinecraftServer server;private final class_3218 world;private final Host host;private final Field nativeConnection;private final IdentityHashMap<class_7472,Boolean> packets=new IdentityHashMap<>();private final Map<UUID,Observation> issued=new HashMap<>();private final Set<UUID> burned=new HashSet<>(),offered=new HashSet<>();
 private final Map<UUID,Planned> plans=new HashMap<>();private Pending pending;private boolean closed,busy;
 private CorrectedGuardianClassObserver(MinecraftServer s,class_3218 w,Host h,Field f){server=s;world=w;host=h;nativeConnection=f;}
 static boolean exactScope(Map<String,String> s){try{return s!=null&&s.keySet().equals(SCOPE)&&s.get("deployment").matches("[0-9a-f]{32}")&&!s.get("deployment").equals("0".repeat(32))&&s.get("world").matches("[0-9a-f]{32}")&&!s.get("world").equals("0".repeat(32))&&!s.get("deployment").equals(s.get("world"))&&"60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba".equals(s.get("archive"))&&"cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65".equals(s.get("stage"))&&SELECTED_PACKSET.equals(s.get("packset"))&&POLICY.equals(s.get("policy"))&&GEOMETRY_BASIS.equals(s.get("geometryBasis"))&&PAIR.equals(s.get("pairSelection"))&&SOLO.equals(s.get("soloSelection"));}catch(RuntimeException ex){return false;}}
 static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
 static synchronized CorrectedGuardianClassObserver armWoodland(boolean requested,MinecraftServer s,class_3218 w,Host h,Full43RuntimeCodeWitness.Witness code){
    if(!requested||mountedOnce||active!=null||h==null||!h.plannedMode()||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||s.method_3788()!=0||code==null||!code.matchesActualClassOrigin(CorrectedGuardianClassObserver.class)||!CorrectedCaptureRequestObserver.Mounted.class.isAssignableFrom(class_3244.class))return null;
    return mount(s,w,h);
 }
 /** Explicit optional private server mount; command is not installed by an initializer. */
 public static synchronized CorrectedGuardianClassObserver arm(boolean requested,MinecraftServer s,class_3218 w,Host h){
    if(!requested||mountedOnce||active!=null||h==null||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!FabricLoader.getInstance().isModLoaded("origins_corrected_guardian_class_review"))return null;return mount(s,w,h);
 }
 private static CorrectedGuardianClassObserver mount(MinecraftServer s,class_3218 w,Host h){
    try{var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
       var out=new CorrectedGuardianClassObserver(s,w,h,f);var dispatcher=s.method_3734().method_9235();if(dispatcher.getRoot().getChild(COMMAND)!=null)return null;
       dispatcher.register(class_2170.method_9247(COMMAND).requires(out::available).executes(out::execute));mountedOnce=true;active=out;return out;
    }catch(RuntimeException|ReflectiveOperationException|LinkageError ex){return null;}
 }
 private boolean live(){return !closed&&active==this&&FiftyRegionalAdmission.runtime(server,world);}
 private class_2535 channel(class_3244 handler)throws IllegalAccessException{return (class_2535)nativeConnection.get(handler);}
 private boolean available(class_2168 source){try{
    if(!live()||source==null||source.method_9211()!=server||source.method_9225()!=world||!(source.method_9228() instanceof class_3222 a)||burned.contains(a.method_5667())||plans.containsKey(a.method_5667())||a.field_13987==null)return false;
    var session=a.method_45163();if(!FiftyRegionalAdmission.actor(server,world,a,session,channel(a.field_13987)))return false;
    var h=host.currentHome(server,world,a,server.method_3780());return h!=null&&h.valid()&&h.owner.equals(a.method_5667())&&h.session.equals(session.comp_1085())&&host.exactSelectedRuntime(server,world,h.scope,world.method_8510())&&at(a,h.realm)&&fresh(scores(a),h.realm);
 }catch(Exception|LinkageError ex){return false;}}
 /** Optional owner-only sixth choice prompt beside the unchanged five-class canonical menu. */
 public boolean offer(class_3222 player){try{if(!live()||player==null||!available(player.method_5671())||!offered.add(player.method_5667()))return false;
    server.method_3734().method_9241(player);
    player.method_7353(class_2561.method_43470("Guardian is also available at this sanctuary. Choose it permanently with /origins_guardian."),false);return true;
 }catch(RuntimeException|LinkageError ex){return false;}}
 private static int score(class_269 b,class_9015 who,String n){var o=b.method_1170(n);if(o==null)return MISSING;var v=b.method_55430(who,o);return v==null?MISSING:v.method_55397();}
 private Scores scores(class_3222 p){var b=world.method_8428();var global=class_9015.method_55422("#armed");return new Scores(score(b,p,"owz_realm"),score(b,p,"owpa_home"),score(b,p,"owzp_class"),score(b,p,"owzp_xp"),score(b,p,"owzp_lv"),score(b,p,"owzp_pt"),List.of(score(b,p,"owzp_t2"),score(b,p,"owzp_t4"),score(b,p,"owzp_t7"),score(b,p,"owzp_t10")),score(b,p,"owz_entry_safe"),score(b,p,"owca_death"),score(b,p,"owpa_slot1"),score(b,p,"owzc_class"),score(b,p,"owpa_request"),score(b,p,"owpa_pick"),score(b,global,"owpa_gate"),score(b,global,"owca_gate"));}
 private static boolean none(int n){return n==0||n==MISSING;}
 static boolean fresh(Scores x,int realm){return x!=null&&x.realm==realm&&none(x.home)&&none(x.role)&&none(x.xp)&&none(x.level)&&none(x.points)&&x.talents.stream().allMatch(CorrectedGuardianClassObserver::none)&&x.protection==0&&x.death==0&&none(x.slot1)&&none(x.training)&&none(x.oldRequest)&&none(x.oldPick)&&x.classGate==1&&x.arrivalGate==1;}
 static boolean adopted(Scores x,int realm){return x!=null&&x.realm==realm&&x.home==realm&&x.role==6&&x.xp==0&&x.level==1&&x.points==0&&x.talents.equals(List.of(0,0,0,0))&&x.protection==0&&x.death==0&&x.slot1==1&&none(x.training)&&none(x.oldRequest)&&none(x.oldPick)&&x.classGate==1&&x.arrivalGate==1;}
 private boolean at(class_3222 p,int realm){var q=COURTS.get(realm-1);
    if(!world.method_8398().method_12123(q.x>>4,q.z>>4)||Math.hypot(p.method_23317()-q.x-.5,p.method_23321()-q.z-.5)>2||Math.abs(p.method_23318()-q.y)>.12)return false;
    return q.floor.equals(class_7923.field_41175.method_10221(world.method_8320(new class_2338(q.x,q.y-1,q.z)).method_26204()).toString())&&world.method_8320(new class_2338(q.x,q.y,q.z)).method_26215()&&world.method_8320(new class_2338(q.x,q.y+1,q.z)).method_26215();}
 private static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i).method_7972();return a;}
 private static class_1799[] copy(class_1799[] a){return Arrays.stream(a).map(class_1799::method_7972).toArray(class_1799[]::new);}
 private static boolean sameInventory(class_1799[] a,class_1799[] b){if(a==null||b==null||a.length!=41||b.length!=41)return false;for(int i=0;i<41;i++)if(a[i].method_7947()!=b[i].method_7947()||!class_1799.method_31577(a[i],b[i]))return false;return true;}
 static boolean exactCaller(List<StackWalker.StackFrame> f,String mergedName){
    if(f==null||f.size()<3)return false;var merged=f.get(0);var executor=f.get(1);var queued=f.get(2);var lambda=queued.getDeclaringClass();return merged.getDeclaringClass()==class_3244.class&&merged.getMethodName().contains(mergedName)&&merged.getDescriptor().equals("(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")&&executor.getDeclaringClass()==class_3244.class&&executor.getMethodName().equals("method_44356")&&executor.getDescriptor().equals("(Lnet/minecraft/class_7472;)V")&&lambda.isHidden()&&lambda.getNestHost()==class_3244.class.getNestHost()&&lambda.getName().startsWith(class_3244.class.getName()+"$$Lambda")&&queued.getMethodName().equals("run")&&queued.getDescriptor().equals("()V");}
 private static boolean exactStack(String merged){return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->exactCaller(f.skip(2).limit(3).toList(),merged));}
 public static void head(class_3244 handler,class_7472 packet){var h=active;if(h==null||packet==null||handler==null||!COMMAND.equals(packet.comp_808())||!h.server.method_18854())return;
    if(!exactStack("origins$guardianPlainHead")){h.close();return;}h.capture(handler,packet);}
 public static void tail(class_3244 handler,class_7472 packet){var h=active;if(h==null||packet==null||handler==null||!COMMAND.equals(packet.comp_808())||!h.server.method_18854())return;
    if(!exactStack("origins$guardianPlainTail")){h.close();return;}if(h.pending!=null&&h.pending.packet==packet&&h.pending.handler==handler)h.pending=null;}
 private void capture(class_3244 handler,class_7472 packet){if(!live()||busy||pending!=null){close();return;}try{var a=handler.method_32311();if(a==null||a.field_13987!=handler||packets.size()>=65536||packets.put(packet,Boolean.TRUE)!=null||!available(a.method_5671()))return;
    var h=host.currentHome(server,world,a,server.method_3780());var sess=a.method_45163();var ch=channel(handler);var before=scores(a);if(h==null||!h.valid()||!h.session.equals(sess.comp_1085())||!FiftyRegionalAdmission.actor(server,world,a,sess,ch)||!fresh(before,h.realm)||!at(a,h.realm))return;
    pending=new Pending(h,a,handler,ch,sess,packet,before,inventory(a),a.method_31548().field_7545,world.method_8510(),server.method_3780());
 }catch(Exception|LinkageError ex){close();}}
 private int execute(CommandContext<class_2168> cmd){
    if(!live()||busy||pending==null||cmd==null)return 0;var p=pending;pending=null;busy=true;Object operation=null;
    try{var src=cmd.getSource();var a=p.actor;int t=server.method_3780();long now=world.method_8510();var home=host.currentHome(server,world,a,t);
       if(src==null||src.method_9211()!=server||src.method_9225()!=world||src.method_9228()!=a||!COMMAND.equals(cmd.getInput())||!COMMAND.equals(p.packet.comp_808())||t!=p.tick||now!=p.savedTick||!p.home.same(home)||!host.exactSelectedRuntime(server,world,p.home.scope,now)||a.field_13987!=p.handler||channel(p.handler)!=p.channel||!FiftyRegionalAdmission.actor(server,world,a,p.session,p.channel)||!at(a,p.home.realm)||!fresh(scores(a),p.home.realm)||!p.before.equals(scores(a))||!sameInventory(p.inventory,inventory(a))||p.selected!=a.method_31548().field_7545||burned.contains(a.method_5667())||burned.size()>=65536)return 0;
       if(host.plannedMode()){
          if(plans.size()>=50||plans.containsKey(a.method_5667()))return 0;long due=Math.addExact(now,8);String digest=guardianDigest(p.home,due);var plan=new Planned(this,p,due,digest);
          plans.put(a.method_5667(),plan);if(!host.submitPlanned(plan)){plans.remove(a.method_5667(),plan);return 0;}a.method_7353(class_2561.method_43470("Hold position briefly while Guardian is recorded."),true);return 1;
       }
       var board=world.method_8428();var changes=new LinkedHashMap<String,Integer>();changes.put("owzp_lv",1);for(String n:List.of("owzp_xp","owzp_pt","owzp_t2","owzp_t4","owzp_t7","owzp_t10"))changes.put(n,0);changes.put("owpa_home",p.home.realm);changes.put("owzp_class",6);changes.put("owpa_slot1",1);
       var objectives=new LinkedHashMap<class_266,Integer>();for(var e:changes.entrySet()){var obj=board.method_1170(e.getKey());if(obj==null)return 0;objectives.put(obj,e.getValue());}
       operation=host.reserve(server,world,a,p.home,p.packet,cmd,t);if(operation==null||operation==p.packet||operation==cmd||!host.retains(server,world,a,p.home,operation,t)||!p.before.equals(scores(a))||!sameInventory(p.inventory,inventory(a))||!host.exactSelectedRuntime(server,world,p.home.scope,now))return 0;
       burned.add(a.method_5667());for(var e:objectives.entrySet())board.method_1180(a,e.getKey()).method_55410(e.getValue());
       var after=scores(a);if(!adopted(after,p.home.realm)||!sameInventory(p.inventory,inventory(a))||!FiftyRegionalAdmission.actor(server,world,a,p.session,p.channel)||!at(a,p.home.realm)||!host.retains(server,world,a,p.home,operation,t)||world.method_8510()!=now){host.uncertain(a.method_5667(),operation);return 0;}
       var digest=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-CORRECTED-NATIVE-GUARDIAN-CLASS-V1",p.home.scope,COMMAND,FiftyRegionalAdmission.hex(p.home.owner),FiftyRegionalAdmission.hex(p.home.session),p.home.realm,p.home.priorHomeDigest,now,6,1,0,List.of(0,0,0,0),1)));
       var proof=new Observation(this,p.home,a,p.handler,p.channel,p.session,p.inventory,after,operation,now,digest);issued.put(a.method_5667(),proof);if(!proof.current(server,world,a)){host.uncertain(a.method_5667(),operation);return 0;}
       host.observed(proof);return 1;
    }catch(Exception|LinkageError ex){if(operation!=null){burned.add(p.actor.method_5667());try{host.uncertain(p.actor.method_5667(),operation);}catch(RuntimeException ignored){}}return 0;}finally{busy=false;}
 }
 static String guardianDigest(Home h,long tick)throws java.security.GeneralSecurityException{return FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-CORRECTED-NATIVE-GUARDIAN-CLASS-V1",h.scope,COMMAND,FiftyRegionalAdmission.hex(h.owner),FiftyRegionalAdmission.hex(h.session),h.realm,h.priorHomeDigest,tick,6,1,0,List.of(0,0,0,0),1)));}
 private boolean planCurrent(Planned plan){
    if(plan==null||plan.issuer!=this||!live()||plans.get(plan.home().owner())!=plan||burned.contains(plan.home().owner()))return false;
    try{var p=plan.original;var a=p.actor;var h=host.currentHome(server,world,a,server.method_3780());return p.home.same(h)&&a.field_13987==p.handler&&channel(p.handler)==p.channel&&FiftyRegionalAdmission.actor(server,world,a,p.session,p.channel)&&at(a,p.home.realm)&&fresh(scores(a),p.home.realm)&&p.before.equals(scores(a))&&sameInventory(p.inventory,inventory(a))&&p.selected==a.method_31548().field_7545&&host.exactSelectedRuntime(server,world,h.scope,world.method_8510());}catch(Exception|LinkageError denied){return false;}
 }
 private boolean missedCurrent(Planned plan){
    if(plan==null||plan.issuer!=this||!live()||world.method_8510()<=plan.due()||plans.get(plan.home().owner())!=plan||burned.contains(plan.home().owner()))return false;
    try{var p=plan.original;var a=p.actor;var h=host.currentHome(server,world,a,server.method_3780());return h!=null&&p.home.owner.equals(h.owner)&&p.home.session.equals(h.session)&&p.home.realm==h.realm&&p.home.priorHomeDigest.equals(h.priorHomeDigest)&&p.home.durableHome==h.durableHome&&a.field_13987==p.handler&&channel(p.handler)==p.channel&&FiftyRegionalAdmission.actorIdentity(server,world,a,p.session,p.channel)&&fresh(scores(a),p.home.realm)&&p.before.equals(scores(a))&&sameInventory(p.inventory,inventory(a))&&p.selected==a.method_31548().field_7545&&host.exactSelectedRuntime(server,world,h.scope,world.method_8510());}catch(Exception|LinkageError denied){return false;}
 }
 /** Actual main-thread tick exactly at originally planned native due; original
  * packet was already authenticated and immutable. No new synthetic command. */
 public void pump(){
    if(!live()||!host.plannedMode())return;long now=world.method_8510();
    for(var plan:List.copyOf(plans.values())){if(now!=plan.due()||!planCurrent(plan))continue;var p=plan.original;var a=p.actor;Object op=host.plannedOperation(plan);if(op==null)continue;
       try{int tick=server.method_3780();if(!host.retains(server,world,a,p.home,op,tick)||!planCurrent(plan))continue;
          var board=world.method_8428();var changes=new LinkedHashMap<String,Integer>();changes.put("owzp_lv",1);for(String n:List.of("owzp_xp","owzp_pt","owzp_t2","owzp_t4","owzp_t7","owzp_t10"))changes.put(n,0);changes.put("owpa_home",p.home.realm);changes.put("owzp_class",6);changes.put("owpa_slot1",1);var objectives=new LinkedHashMap<class_266,Integer>();for(var e:changes.entrySet()){var obj=board.method_1170(e.getKey());if(obj==null)throw new IllegalStateException("missing Guardian exact objective");objectives.put(obj,e.getValue());}
          if(!planCurrent(plan)||!host.retains(server,world,a,p.home,op,tick))continue;
          burned.add(a.method_5667());for(var e:objectives.entrySet())board.method_1180(a,e.getKey()).method_55410(e.getValue());var after=scores(a);
          if(!adopted(after,p.home.realm)||!sameInventory(p.inventory,inventory(a))||!FiftyRegionalAdmission.actor(server,world,a,p.session,p.channel)||!at(a,p.home.realm)||!host.retains(server,world,a,p.home,op,tick)||world.method_8510()!=now){host.uncertain(a.method_5667(),op);continue;}
          var proof=new Observation(this,p.home,a,p.handler,p.channel,p.session,p.inventory,after,op,now,plan.digest());issued.put(a.method_5667(),proof);
          if(!proof.current(server,world,a)){host.uncertain(a.method_5667(),op);continue;}host.observed(proof);plans.remove(a.method_5667(),plan);
       }catch(Exception|LinkageError denied){burned.add(a.method_5667());host.uncertain(a.method_5667(),op);}
    }
 }
 boolean expire(Planned p){return p!=null&&p.issuer==this&&!burned.contains(p.home().owner())&&plans.remove(p.home().owner(),p);}
 @Override public synchronized void close(){if(server.method_18854()){closed=true;pending=null;plans.clear();if(active==this)active=null;}}
}
