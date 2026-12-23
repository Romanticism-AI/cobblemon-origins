package origins.huntxp;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedCaptureActorGate;
import origins.nativeproof.CorrectedWoodlandRuntimeOperator;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Exact transaction-only read of the actual authenticated character identity during
 * the exact shared CAPTURE_STOCK, GEAR or claimed SIGNATURE_CRAFT freeze. Cannot authorize combat or gear stats.
 * No score fallback, no new owner/session, no mutation or release. */
final class Stage33RetainedCaptureProfile implements Stage33ClassProfileView {
 record State(Map<String,Object> fields,List<Integer> choices,long talentRevision,Object session,Object life,Object profile,Object room,boolean origin){
  State{fields=Map.copyOf(fields);choices=List.copyOf(choices);}
  boolean same(State q){return q!=null&&fields.equals(q.fields)&&choices.equals(q.choices)&&talentRevision==q.talentRevision&&session==q.session&&life==q.life&&profile==q.profile&&room==q.room&&origin==q.origin;}
 }
 interface Source{State read(class_3218 w,class_3222 p,int tick,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken token);}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final int tick;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerPermit.Plan plan;private final CorrectedNativeOwnerFence.WriteToken write;private final Source source;private final State state;private final Object handler;
 private Stage33RetainedCaptureProfile(MinecraftServer s,class_3218 w,class_3222 p,int t,CorrectedNativeOwnerFence f,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write,Source source,State x){server=s;world=w;actor=p;tick=t;fence=f;this.plan=plan;this.write=write;this.source=source;state=x;handler=p.field_13987;}
 static boolean exactPlan(MinecraftServer s,class_3218 w,class_3222 a,int tick,CorrectedNativeOwnerFence f,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(s==null||w==null||a==null||f==null||plan==null||!s.method_18854()||s.method_3780()!=tick||!f.accepts(s,f.scope())||!Set.of("CAPTURE_STOCK","GEAR","SIGNATURE_CRAFT").contains(plan.lane())||"SIGNATURE_CRAFT".equals(plan.lane())&&(write==null||!a.method_5805())||!plan.owner().equals(a.method_5667())||a.method_45163()==null||!plan.session().equals(a.method_45163().comp_1085())||!CorrectedWoodlandRuntimeOperator.authenticatedNative(s,w,a))return false;
  var x=f.scope();if(!x.world().equals(plan.world())||!x.deployment().equals(plan.deployment())||!x.stage().equals(plan.stage())||!x.geometry().equals(plan.geometry())||!x.packset().equals(plan.packset()))return false;
  return write==null?(f.reservedExact(a,plan)||f.startedExactUnclaimed(a,plan)):(write.plan().equals(plan)&&f.stillFrozen(write));
 }
 private static boolean valid(State x,class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan){
  if(x==null||x.session()!=p.method_45163()||x.life()!=p||x.profile()==null||x.room()==null||x.talentRevision()<0)return false;
  var f=x.fields();try{
   var sc=(Map<?,?>)f.get("scope");int role=((Number)f.get("role")).intValue(),lv=((Number)f.get("characterLevel")).intValue(),xp=((Number)f.get("xp")).intValue();
   return (!"SIGNATURE_CRAFT".equals(plan.lane())||role==3&&lv>=3)&&role>=1&&role<=6&&lv>=1&&lv<=10&&CorrectedNineTalentBudget.lvl(xp)==lv&&((Number)f.get("profileRevision")).longValue()>0&&CorrectedNineTalentBudget.hash((String)f.get("nativeProfileSha"))&&((Number)f.get("observed")).longValue()==w.method_8510()&&CorrectedNineTalentBudget.hex(p.method_5667()).equals(f.get("actor"))&&CorrectedNineTalentBudget.hex(p.method_45163().comp_1085()).equals(f.get("session"))&&sc!=null&&CorrectedNineTalentBudget.hex(plan.world()).equals(sc.get("world"))&&CorrectedNineTalentBudget.hex(plan.deployment()).equals(sc.get("deployment"))&&plan.stage().equals(sc.get("stage"))&&plan.geometry().equals(sc.get("archive"))&&plan.packset().equals(sc.get("packset"))&&CorrectedNineTalentBudget.vector(x.choices(),lv)&&(!x.origin()||lv<=3&&x.talentRevision()==0&&x.choices().equals(CorrectedNineTalentBudget.EMPTY));
  }catch(RuntimeException refused){return false;}
 }
 static CorrectedCaptureActorGate.Profile observe(MinecraftServer s,class_3218 w,class_3222 p,int tick,CorrectedNativeOwnerFence f,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write,Source source){
  if(source==null||!exactPlan(s,w,p,tick,f,plan,write))return null;
  try{var a=source.read(w,p,tick,plan,write);if(!valid(a,w,p,plan))return null;var v=new Stage33RetainedCaptureProfile(s,w,p,tick,f,plan,write,source,a);
   return v.current(s,w,p,a.session(),a.life(),a.profile(),a.room(),tick)?new CorrectedCaptureActorGate.Profile(v,a.session(),a.life(),a.profile(),a.room()):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 public int role(){return ((Number)state.fields().get("role")).intValue();}
 public int level(){return ((Number)state.fields().get("characterLevel")).intValue();}
 public int xp(){return ((Number)state.fields().get("xp")).intValue();}
 public long profileRevision(){return ((Number)state.fields().get("profileRevision")).longValue();}
 public String nativeProfileSha(){return (String)state.fields().get("nativeProfileSha");}
 public long talentRevision(){return state.talentRevision();}
 public int choice(int level){return level>=2&&level<=10?choices().get(level-2):0;}public List<Integer> choices(){return state.choices();}
 public UUID account(){return actor.method_5667();}public Map<String,Object> fields(){return state.fields();}
 public boolean originOnly(){return state.origin();}public boolean correctedSelected(){return true;}public boolean captureOnly(){return "CAPTURE_STOCK".equals(plan.lane());}public boolean gearOnly(){return "GEAR".equals(plan.lane());}public boolean signatureOnly(){return "SIGNATURE_CRAFT".equals(plan.lane());}
 public boolean sameLoadout(Stage33ClassProfileView view){return view instanceof Stage33RetainedCaptureProfile v&&actor==v.actor&&handler==v.handler&&world==v.world&&server==v.server&&plan.equals(v.plan)&&state.profile()==v.state.profile()&&state.session()==v.state.session()&&state.life()==v.state.life()&&state.room()==v.state.room()&&state.choices().equals(v.state.choices())&&nativeProfileSha().equals(v.nativeProfileSha())&&talentRevision()==v.talentRevision();}
 public boolean current(MinecraftServer s,class_3218 w,class_3222 p,Object session,Object life,Object profile,Object room,int t){
  if(s!=server||w!=world||p!=actor||t!=tick||handler!=p.field_13987||session!=state.session()||life!=state.life()||profile!=state.profile()||room!=state.room()||!exactPlan(s,w,p,t,fence,plan,write))return false;
  try{var a=source.read(w,p,t,plan,write);return valid(a,w,p,plan)&&state.same(a)&&exactPlan(s,w,p,t,fence,plan,write);}catch(RuntimeException|LinkageError refused){return false;}
 }
}
