package origins.equipment;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import origins.huntxp.Stage33ClassProfileView;
/** Read-only actual native ordinary-gear combat stat view. The authority
 * supplies the independently durable item title and the *equipped binding*,
 * never mere carried item metadata or a client score. No damage/effect write. */
public final class Stage33GearCombatView {
 private static final List<String> ROLES=List.of("Warrior","Rogue","Hunter","Mage","Priest");
 private static final Map<String,Integer> CAPS=Map.ofEntries(Map.entry("power",1200),Map.entry("max_health",1200),Map.entry("damage_reduction",840),Map.entry("recovery",400),Map.entry("spirit",1200),Map.entry("movement",500),Map.entry("guard_recovery",500),Map.entry("healing",1200),Map.entry("resource_capacity",1200),Map.entry("aim",900));
 interface Authority{
  Admission current(class_3218 w,class_3222 p,long tick);
  default Stage33BasicVisualStackFactory.Seat visualSeat(Admission a){return null;}
  /** Exact settled slot binding HMAC/receipt digest at the same native profile.
   * Must recheck owner/instance/epoch, title fingerprint, role and required level. */
  String bound(Admission a,Stage33GearSlotProjection.Slot slot,Stage33GearSlotProjection.Identity identity);
 }
 record Admission(Stage33ClassProfileView profile,Object nativeSession,Object admittedSession,Object life,Object combatProfile,Object room,Object currentAuthority,Stage33GearSlotProjection.Authority titles){}
 public static final class Verified{
  private final Stage33GearCombatView reader;private final class_3218 world;private final class_3222 actor;private final Object session,handler;private final long tick;private final Map<String,Integer> stats;private final Stage33ClassProfileView profile;private final Stage33GearSlotProjection.Snapshot exact;private final Map<UUID,String> bindings;
  private Verified(Stage33GearCombatView reader,class_3218 w,class_3222 p,Object session,long tick,Map<String,Integer> stat,Stage33ClassProfileView base,Stage33GearSlotProjection.Snapshot exact,Map<UUID,String> bindings){this.reader=reader;world=w;actor=p;this.session=session;handler=p.field_13987;this.tick=tick;stats=Map.copyOf(stat);profile=base;this.exact=exact;this.bindings=Map.copyOf(bindings);}
  public Map<String,Integer> basisPoints(){return stats;}
  public boolean sameActor(class_3218 w,class_3222 p,long now){if(world!=w||actor!=p||now!=tick||p==null||p.method_45163()!=session||p.field_13987!=handler||!live(w,p,now))return false;
   var current=reader.exact(w,p,now);return current!=null&&profile.sameLoadout(current.profile)&&profile.fields().equals(current.profile.fields())&&stats.equals(current.stats)&&bindings.equals(current.bindings)&&Stage33GearSavedProjection.same(exact,current.exact);}
  public Stage33ClassProfileView earnedProfile(){return profile;}
  public Map<String,Object> earnedFields(){return profile.fields();}
  public Long project(class_3218 w,class_3222 p,long now,Action action,long amount,boolean independentlyMatchingElement,long missingHp){return sameActor(w,p,now)?arithmetic(stats,action,amount,independentlyMatchingElement,missingHp):null;}
 }
 private final boolean visualOnly;private final Authority host;private final Stage33BasicNativeGear.Index book;private final SecretKey key;private final AttachmentType<Map<String,class_1799>> type;
 private Stage33GearCombatView(Authority a,Stage33BasicNativeGear.Index b,SecretKey k,AttachmentType<Map<String,class_1799>> t,boolean visualOnly){host=a;book=b;key=k;type=t;this.visualOnly=visualOnly;}
 static Stage33GearCombatView candidate(boolean on,Authority a,Stage33BasicNativeGear.Index b,SecretKey k,AttachmentType<Map<String,class_1799>> t){
  return candidate(on,a,b,k,t,false);
 }
 static Stage33GearCombatView candidate(boolean on,Authority a,Stage33BasicNativeGear.Index b,SecretKey k,AttachmentType<Map<String,class_1799>> t,boolean visualOnly){
  if(!on)return new Stage33GearCombatView(null,null,null,null,visualOnly);
  if(a==null||b==null||k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||Arrays.equals(k.getEncoded(),new byte[32])||!Stage33GearNativeWriter.gearDescriptor(t))throw new IllegalArgumentException("exact equipped ordinary title/profile authority");
  return new Stage33GearCombatView(a,b,k,t,visualOnly);
 }
 private static boolean hash(String s){return s!=null&&s.matches("[a-f0-9]{64}")&&!s.equals("0".repeat(64));}
 private static boolean live(class_3218 w,class_3222 p,long t){
  return w!=null&&p!=null&&t>=0&&w.method_8510()==t&&w.method_8503().method_18854()&&w.method_8503().method_3828()&&w.method_8503().method_43500()&&!w.method_8503().method_3724()&&p.method_37908()==w&&
   p.method_5805()&&!p.method_31481()&&p.field_13974.method_14257()==class_1934.field_9216&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.method_45163()!=null&&!p.method_45163().method_51466()&&w.method_8503().method_3760().method_14602(p.method_5667())==p;
 }
 private Stage33GearSlotProjection.Snapshot snapshot(class_3222 p){
  var map=((AttachmentTarget)p).getAttached(type);if(map==null)return null;
  var virtual=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);
  try{map.forEach((k,s)->virtual.put(Stage33GearSlotProjection.Slot.valueOf(k),s));var inv=p.method_31548();var raw=new class_1799[41];for(int i=0;i<41;i++)raw[i]=inv.method_5438(i);
   return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,raw,virtual);
  }catch(RuntimeException|LinkageError e){return null;}
 }
 private static boolean profile(Admission a,class_3218 w,class_3222 p,long tick){
  if(a==null||a.profile==null||a.nativeSession!=p.method_45163()||a.admittedSession==null||a.life==null||a.combatProfile==null||a.room==null||a.currentAuthority==null||a.titles==null)return false;
  var f=a.profile.fields();var phase=f.get("phase");var scope=f.get("scope");int role=a.profile.role(),level=a.profile.level();
  return scope instanceof Map<?,?> m&&Stage33GearSlotProjection.STAGE.equals(m.get("stage"))&&
   (a.profile.originOnly()?Set.of("CLASS","MOUTH","FIELD","PAID").contains(phase):Set.of("HUNT_XP","DUNGEON_REWARD").contains(phase))&&a.profile.account().equals(p.method_5667())&&
   p.method_5667().toString().replace("-","").equals(f.get("actor"))&&p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))&&
   f.get("observed") instanceof Long o&&o==tick&&role>=1&&role<=5&&level>=1&&level<=10&&a.profile.nativeProfileSha().equals(f.get("nativeProfileSha"))&&hash(a.profile.nativeProfileSha())&&
   a.profile.current(w.method_8503(),w,p,a.admittedSession,a.life,a.combatProfile,a.room,w.method_8503().method_3780());
 }
 private static boolean same(Admission a,Admission b){return a!=null&&b!=null&&a.profile.sameLoadout(b.profile)&&a.profile.fields().equals(b.profile.fields())&&a.nativeSession==b.nativeSession&&a.admittedSession==b.admittedSession&&a.life==b.life&&a.combatProfile==b.combatProfile&&a.room==b.room&&a.currentAuthority==b.currentAuthority&&a.titles==b.titles;}
 private Map<UUID,String> bindings(Admission a,Stage33GearSlotProjection.Snapshot s){
  var view=Stage33GearSlotProjection.view(s,a.titles);if(view==null)return null;var result=new HashMap<UUID,String>();
  for(var v:view)if(v.identity().item().startsWith("origins_equipment:")){
   if(!v.eligible())return null;String receipt=host.bound(a,v.slot(),v.identity());
   if(!hash(receipt)||result.putIfAbsent(v.identity().instance(),receipt)!=null)return null;
  }
  return Map.copyOf(result);
 }
 private Map<String,Integer> projection(class_3218 w,class_3222 p,Admission a,Stage33GearSlotProjection.Snapshot s,String role,int level){
  if(!visualOnly)return Stage33BasicNativeGear.project(book,s,a.titles,role,level,key);
  var seat=host.visualSeat(a);var session=p.method_45163().comp_1085();
  return seat!=null&&seat.matches(p.method_5667(),session,w.method_30349())?Stage33BasicNativeGear.projectVisual(book,s,a.titles,role,level,key,seat):null;
 }
 public Verified exact(class_3218 w,class_3222 p,long tick){
  if(host==null||!live(w,p,tick))return null;
  try{
   var a=host.current(w,p,tick);if(!profile(a,w,p,tick))return null;
   var before=snapshot(p);if(before==null)return null;var b1=bindings(a,before);if(b1==null)return null;
   int i=a.profile.role(),lv=a.profile.level();
   var first=projection(w,p,a,before,ROLES.get(i-1),lv);
   var after=snapshot(p);var b=host.current(w,p,tick);if(first==null||!same(a,b)||!profile(b,w,p,tick)||!Stage33GearSavedProjection.same(before,after)||!b1.equals(bindings(b,after)))return null;
   var second=projection(w,p,b,after,ROLES.get(i-1),lv);
   return first.equals(second)&&valid(first)&&live(w,p,tick)?new Verified(this,w,p,a.nativeSession,tick,first,a.profile,after,b1):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 public enum Action { PHYSICAL_DIRECT, ELEMENTAL_DIRECT, ALLY_HEAL, INCOMING_DIRECT, SKILL_RECOVERY, GUARD_RECOVERY, HEALTH_CAPACITY, RESOURCE_CAPACITY }
 static boolean valid(Map<String,Integer> v){return v!=null&&v.keySet().equals(CAPS.keySet())&&v.entrySet().stream().allMatch(e->e.getValue()!=null&&e.getValue()>=0&&e.getValue()<=CAPS.get(e.getKey()));}
 /** Pure basis-point arithmetic only; actual writer must independently prove exactly one
  * eligible controlled PvE action and matching native element; no duplicate damage. */
 static Long arithmetic(Map<String,Integer> v,Action action,long amount,boolean matchingElement,long missingHp){
  if(!valid(v)||action==null||amount<1||amount>1_000_000_000L||missingHp<0||missingHp>1_000_000_000L)return null;
  int bps=switch(action){
   case PHYSICAL_DIRECT -> v.get("power");
   case ELEMENTAL_DIRECT -> v.get("power")+(matchingElement?v.get("spirit"):0);
   case ALLY_HEAL -> v.get("healing");
   case INCOMING_DIRECT -> -v.get("damage_reduction");
   case SKILL_RECOVERY -> -v.get("recovery");
   case GUARD_RECOVERY -> -v.get("guard_recovery");
   case HEALTH_CAPACITY -> v.get("max_health");
   case RESOURCE_CAPACITY -> v.get("resource_capacity");
  };
  long result=amount*(10_000L+bps)/10_000L;
  if(action==Action.ALLY_HEAL)return Math.min(missingHp,result);
  if(action==Action.SKILL_RECOVERY||action==Action.GUARD_RECOVERY)return Math.min(amount,Math.max(Math.min(amount,4),result));
  return Math.max(1,result);
 }
}
