package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.mojang.brigadier.builder.*;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.tree.CommandNode;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.Stage33ClassProfileView;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
/** Corrected actual per-owner combat admission, original native input and phase pump. OFF until whole composition token, actual transformed native plain command, independent controller roster. */
public final class CorrectedCombatBondCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit{
 public interface Mounted{}
 record Binding(Stage33ClassProfileView profile,Object session,Object life,Object combatProfile,Object room){
  boolean same(Binding b){return b!=null&&profile!=null&&b.profile!=null&&profile.sameLoadout(b.profile)&&session!=null&&session==b.session&&life!=null&&life==b.life&&combatProfile!=null&&combatProfile==b.combatProfile&&room!=null&&room==b.room;}}
 public interface Admission{
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter);
  boolean nativeRosterReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  Binding current(class_3218 w,class_3222 p,int tick);
  PrivateNativeCombatInputGate.Authority gateAuthority(class_3218 w,class_3222 p);
  CorrectedRootBondEligibility.Authority bondAuthority(class_3218 w,class_3222 p);
  boolean bindClass(class_3218 w,class_3222 p,Binding profile,PrivateNativeCombatInputGate gate,int tick);
  Handler bondHandler(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,NativeCommand original,Skill skill,int tick);
  boolean acceptedOriginal(class_3218 w,class_3222 p,NativeCommand original,int tick);
  void left(class_3218 w,class_3222 p);
 }
 static final class NativeCommand{
  private final class_3244 handler;private final class_7472 packet;private final class_3222 actor;private final int tick;private final long saved;private final String action,direction;private boolean taken;
  private NativeCommand(class_3244 handler,class_7472 packet,class_3222 actor,int tick,long saved,String action,String direction){this.handler=handler;this.packet=packet;this.actor=actor;this.tick=tick;this.saved=saved;this.action=action;this.direction=direction;}
  class_7472 packet(){return packet;}class_3222 actor(){return actor;}String action(){return action;}String direction(){return direction;}int tick(){return tick;}long saved(){return saved;}
 }
 private record PreparedProof(String adapter,String roots){}
 private static final class Seat{final class_3222 player;final Object handler;final Binding binding;final PrivateNativeCombatInputGate gate;final ArrayList<Job> jobs=new ArrayList<>();Seat(class_3222 p,Binding b,PrivateNativeCombatInputGate g){player=p;handler=p.field_13987;binding=b;gate=g;}}
 private record Job(Cue bond,PrivateNativeCombatInputGate.ClassCue clazz,Phase phase,int due){}
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final Admission admission;private final Path roots;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Token token;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CommandNode<class_2168> node;private boolean retired;private final Map<UUID,Seat> seats=new HashMap<>();private NativeCommand frame;
 private static volatile CorrectedCombatBondCompositionUnit active;
 CorrectedCombatBondCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,Admission admission,Path roots){this.permit=permit;this.files=files;this.code=code;this.adapter=adapter;this.admission=admission;this.roots=roots;}
 public static boolean transformed(){return Mounted.class.isAssignableFrom(class_3244.class);}
 private boolean pin(){return code!=null&&code.matchesActualClassOrigin(getClass())&&code.fields().get("adapterPins") instanceof Map<?,?> p&&adapter!=null&&adapter.equals(p.get("COMBAT_BOND"));}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope x,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||x==null||f==null||!f.accepts(s,x)||admission==null||roots==null||permit==null||files==null||!pin()||!code.matches(permit)||!transformed()||!admission.nativeRosterReady(s,w,x)||!admission.readOnlyReady(s,w,x,adapter)||s.method_3734().method_9235().getRoot().getChild("originscombat")!=null||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  var p=permit.scope();if(!p.exact()||!x.world().equals(p.world())||!x.deployment().equals(p.deployment())||!x.stage().equals(p.reviewStage())||!x.geometry().equals(p.geometry())||!x.packset().equals(p.providerPackset())||!x.runtime().equals(permit.candidateRuntimeSha()))return null;
  try{RootBondPolicy.readExact(roots);}catch(IOException ex){return null;}server=s;world=w;scope=x;fence=f;return prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.COMBAT_BOND,scope,adapter,new PreparedProof(adapter,RootBondPolicy.MANIFEST_PIN),fence);
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;token=inactive;return true;}
 private boolean current(){return !retired&&token!=null&&token.current(server,scope)&&Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence);}
 private boolean actor(class_3222 p){return current()&&p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.method_45163()!=null&&!p.method_45163().method_51466()&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p&&!fence.frozen(p.method_5667());}
 private Binding binding(class_3222 p,int t){if(!actor(p))return null;var b=admission.current(world,p,t);return b!=null&&b.same(b)&&b.profile.correctedSelected()&&b.profile.account().equals(p.method_5667())&&b.profile.current(server,world,p,b.session,b.life,b.combatProfile,b.room,t)&&b.same(admission.current(world,p,t))?b:null;}
 private void remove(UUID owner){var last=seats.remove(owner);if(last!=null){last.gate.close();last.jobs.clear();admission.left(world,last.player);}}
 private Seat inspect(class_3222 p,int t){if(p==null)return null;var b=binding(p,t);var old=seats.get(p.method_5667());if(b==null){remove(p.method_5667());return null;}if(old!=null&&old.player==p&&old.handler==p.field_13987&&old.binding.same(b)&&old.gate.boundTo(server,world,p)&&old.gate.hasClassAt(t))return old;
  remove(p.method_5667());if(seats.size()>=1024)return null;try{var a=admission.gateAuthority(world,p);var bond=admission.bondAuthority(world,p);if(a==null||bond==null)return null;NativeRootBondEligibility.PrivateAdmission session=(ss,ww,pp,tt)->{if(ss!=server||ww!=world||pp!=p)return null;var q=binding(pp,tt);return q==null?null:q.session;};var g=PrivateNativeCombatInputGate.correctedCandidateOnly(server,world,p,session,a,bond,roots);if(!admission.bindClass(world,p,b,g,t)||!g.hasClassAt(t)){g.close();return null;}var seat=new Seat(p,b,g);seats.put(p.method_5667(),seat);return seat;}catch(IOException|RuntimeException|LinkageError ex){return null;}}
 private static boolean caller(List<StackWalker.StackFrame> f,String mergedName){if(f==null||f.size()<3)return false;var m=f.get(0);var e=f.get(1);var q=f.get(2);var l=q.getDeclaringClass();return m.getDeclaringClass()==class_3244.class&&m.getMethodName().contains(mergedName)&&m.getDescriptor().equals("(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")&&e.getDeclaringClass()==class_3244.class&&e.getMethodName().equals("method_44356")&&e.getDescriptor().equals("(Lnet/minecraft/class_7472;)V")&&l.isHidden()&&l.getNestHost()==class_3244.class.getNestHost()&&l.getName().startsWith(class_3244.class.getName()+"$$Lambda")&&q.getMethodName().equals("run")&&q.getDescriptor().equals("()V");}
 private static boolean stack(String name){return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->caller(f.skip(2).limit(3).toList(),name));}
 public static void head(class_3244 h,class_7472 packet){var u=active;if(u==null||h==null||packet==null||!packet.comp_808().matches("originscombat [a-z_0-9]+(?: (?:none|left|right|back))?")||!u.current())return;if(!stack("guardianPlainHead")||u.frame!=null){u.retire();return;}var p=h.method_32311();if(!u.actor(p)||p.field_13987!=h)return;var words=packet.comp_808().split(" ");u.frame=new NativeCommand(h,packet,p,u.server.method_3780(),u.world.method_8510(),words[1],words.length==3?words[2]:"none");}
 public static void tail(class_3244 h,class_7472 packet){var u=active;if(u==null||u.frame==null||u.frame.handler!=h||u.frame.packet!=packet)return;if(!stack("guardianPlainTail")){u.retire();return;}u.frame=null;}
 private static PrivateNativeCombatInputGate.ClassSkill classSkill(String action){try{return PrivateNativeCombatInputGate.ClassSkill.valueOf(action.toUpperCase(Locale.ROOT));}catch(IllegalArgumentException ex){return null;}}
 private static Skill bondSkill(String action){try{return Skill.valueOf(action.toUpperCase(Locale.ROOT));}catch(IllegalArgumentException ex){return null;}}
 private int command(CommandContext<class_2168> ctx,String dir){var original=frame;if(original==null||original.taken||ctx==null||!current())return 0;var src=ctx.getSource();var p=src.method_44023();int t=server.method_3780();String action=StringArgumentType.getString(ctx,"action");if(src.method_9211()!=server||src.method_9225()!=world||p!=original.actor||p.field_13987!=original.handler||original.tick!=t||original.saved!=world.method_8510()||!original.action.equals(action)||!original.direction.equals(dir)||!actor(p))return 0;original.taken=true;
  var seat=inspect(p,t);if(seat==null||seat.jobs.size()>=4||!admission.acceptedOriginal(world,p,original,t))return 0;try{var cls=classSkill(action);if(cls!=null){if(!dir.equals("none"))return 0;var stage=seat.gate.stageClassSkill(original,t);if(stage.state()!=State.STAGED)return 0;var c=stage.cue();if(c==null||c.request().skill()!=cls)return 0;var result=seat.gate.dispatchClassSkill(c,Phase.START,t);if(result==State.STARTED){seat.jobs.add(new Job(null,c,Phase.FINISH,c.due()));return 1;}return result==State.APPLIED||result==State.CONSUMED?1:0;}
   var skill=bondSkill(action);if(skill==null||skill.role==Role.GUARDIAN_RESERVED)return 0;var handler=admission.bondHandler(world,p,seat.gate,original,skill,t);if(handler==null||handler.skill()!=skill)return 0;var stage=seat.gate.stage(original,handler,t);if(stage.state()!=State.STAGED)return 0;var c=stage.cue();if(c==null||c.request().skill()!=skill||!c.request().direction().name().equalsIgnoreCase(dir))return 0;var result=seat.gate.dispatch(c,Phase.START,t);if(result==State.STARTED){seat.jobs.add(new Job(c,null,Phase.FINISH,c.due()));return 1;}return result==State.APPLIED||result==State.CONSUMED||result==State.NO_CHANGE?1:0;
  }catch(RuntimeException|LinkageError ex){remove(p.method_5667());return 0;}}
 private void arm(){if(node!=null)return;if(!current()||!transformed()||active!=null||!admission.nativeRosterReady(server,world,scope))throw new IllegalStateException("COMBAT_BOND native input/controller roster unavailable");var root=LiteralArgumentBuilder.<class_2168>literal("originscombat");var action=RequiredArgumentBuilder.<class_2168,String>argument("action",StringArgumentType.word()).executes(c->command(c,"none"));action.then(RequiredArgumentBuilder.<class_2168,String>argument("direction",StringArgumentType.word()).executes(c->command(c,StringArgumentType.getString(c,"direction"))));root.then(action);node=server.method_3734().method_9235().register(root);active=this;}
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token exact){return exact==token&&current()&&active==this&&transformed()&&node!=null&&server.method_3734().method_9235().getRoot().getChild("originscombat")==node&&admission.nativeRosterReady(server,world,scope);}
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token exact){if(s!=server||!activated(exact))throw new IllegalStateException("COMBAT_BOND not armed before native join");inspect(p,s.method_3780());}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token exact){if(s==server&&exact==token&&p!=null)remove(p.method_5667());}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token exact){if(s!=server||exact!=token||!current())throw new IllegalStateException("incorrect COMBAT_BOND token");arm();int t=s.method_3780();for(var p:List.copyOf(s.method_3760().method_14571())){var seat=inspect(p,t);if(seat==null)continue;seat.gate.advance(t);var jobs=new ArrayList<>(seat.jobs);jobs.sort(Comparator.comparingInt(j->j.phase==Phase.DELIVERY?0:1));for(var j:jobs){if(j.due>t)continue;seat.jobs.remove(j);if(j.due!=t){remove(p.method_5667());break;}var state=j.clazz!=null?seat.gate.dispatchClassSkill(j.clazz,j.phase,t):seat.gate.dispatch(j.bond,j.phase,t);if(state==State.UNKNOWN||state==State.OFF){remove(p.method_5667());break;}if(state==State.PULSING||state==State.DELAYED||state==State.HIT_WITH_RETURN){var phase=state==State.PULSING?Phase.PULSE:Phase.DELIVERY;int due=seat.gate.due(j.bond,phase);if(due<=t){remove(p.method_5667());break;}seat.jobs.add(new Job(j.bond,null,phase,due));}}}}
 public void retire(){if(retired)return;retired=true;frame=null;if(active==this)active=null;for(var owner:List.copyOf(seats.keySet()))remove(owner);}
}
