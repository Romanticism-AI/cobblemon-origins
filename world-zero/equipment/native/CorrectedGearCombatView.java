package origins.equipment;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import com.google.gson.Gson;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import origins.huntxp.Stage33ClassProfileView;
/** Separate current corrected Woodland equipped-ordinary gear stat reader.
 * No legacy stage title is accepted and Guardian eligibility is not derived
 * by interpreting a historic role_mask as all six classes. No effect writer. */
public final class CorrectedGearCombatView {
 static final String DOMAIN="origins/corrected-woodland-equipped-role-proof/1";
 private static final Gson GSON=new Gson();
 interface Authority{
  Admission current(class_3218 w,class_3222 p,long tick);
  /** Independently signed current corrected title + actual settled binding. */
  Signed roleProof(Admission a,Stage33GearSlotProjection.Slot slot,Stage33GearSlotProjection.Identity id,String actualFingerprint);
  default Stage33BasicVisualStackFactory.Seat visualSeat(Admission a){return null;}
  /** Independently signed fresh empty title/virtual roster only. */
  default boolean freshEmpty(Admission a){return false;}
 }
 record Admission(Stage33ClassProfileView profile,Object nativeSession,Object admittedSession,Object life,Object combatProfile,Object room,Object currentAuthority,Stage33GearSlotProjection.Authority titles){}
 record Binding(UUID owner,UUID session,UUID instance,String item,String slot,long epoch,int grade,int role,int level,long profileRevision,String nativeProfileSha,long observed,String scopeSha,String fingerprint,String durableTitleReceipt,String durableEquipReceipt,String policySha){
  Map<String,Object> fields(){var m=new TreeMap<String,Object>();
   m.put("owner",owner.toString());m.put("session",session.toString());m.put("instance",instance.toString());m.put("item",item);m.put("slot",slot);m.put("epoch",epoch);m.put("grade",grade);m.put("role",role);m.put("level",level);m.put("profileRevision",profileRevision);m.put("nativeProfileSha",nativeProfileSha);m.put("observed",observed);m.put("scopeSha",scopeSha);m.put("fingerprint",fingerprint);m.put("durableTitleReceipt",durableTitleReceipt);m.put("durableEquipReceipt",durableEquipReceipt);m.put("policySha",policySha);return m;}
 }
 record Signed(Binding binding,byte[] tag){public Signed{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 private static boolean hash(String s){return s!=null&&s.matches("[a-f0-9]{64}")&&!s.equals("0".repeat(64));}
 static String sha(byte[] b){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}catch(Exception e){return null;}}
 static byte[] canonical(Map<String,?> m){return GSON.toJson(new TreeMap<>(m)).getBytes(StandardCharsets.US_ASCII);}
 static String scopeSha(Map<?,?> scope){if(scope==null||!scope.keySet().equals(Set.of("deployment","world","archive","stage","packset","policy","geometryBasis","pairSelection","soloSelection")))return null;var m=new TreeMap<String,Object>();for(var e:scope.entrySet()){if(!(e.getKey() instanceof String k)||!(e.getValue() instanceof String s)||s.isEmpty())return null;m.put(k,s);}return sha(canonical(m));}
 static boolean validKey(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 static boolean authenticate(Signed s,Binding wanted,SecretKey key){
  if(s==null||s.tag()==null||s.tag().length!=32||wanted==null||!wanted.equals(s.binding())||!validKey(key))return false;
  try{var m=Mac.getInstance("HmacSHA256");m.init(key);m.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(s.tag(),m.doFinal(canonical(wanted.fields())));}catch(Exception refused){return false;}
 }
 private final Authority host;private final Stage33BasicNativeGear.Index book;private final CorrectedGearRolePolicy roles;private final SecretKey quality,roleKey;private final AttachmentType<Map<String,class_1799>> correctedType;
 private CorrectedGearCombatView(Authority h,Stage33BasicNativeGear.Index b,CorrectedGearRolePolicy r,SecretKey k,SecretKey roleKey,AttachmentType<Map<String,class_1799>> t){host=h;book=b;roles=r;quality=k;this.roleKey=roleKey;correctedType=t;}
 static CorrectedGearCombatView candidate(boolean requested,Authority host,Stage33BasicNativeGear.Index b,CorrectedGearRolePolicy r,SecretKey quality,SecretKey roleKey,AttachmentType<Map<String,class_1799>> t){
  if(!requested)return new CorrectedGearCombatView(null,null,null,null,null,null);
  if(host==null||b==null||r==null||!validKey(quality)||!validKey(roleKey)||Arrays.equals(quality.getEncoded(),roleKey.getEncoded())||t==null||!CorrectedGearSavedProjection.VIRTUAL.equals(t.identifier().toString())||!t.isPersistent()||t.isSynced()||!t.copyOnDeath()||t.persistenceCodec()!=Stage33GearSlotProjection.VIRTUAL_CODEC)throw new IllegalArgumentException("explicit corrected gear role authority");
  return new CorrectedGearCombatView(host,b,r,quality,roleKey,t);
 }
 private static boolean live(class_3218 w,class_3222 p,long tick){return w!=null&&p!=null&&tick==w.method_8510()&&w.method_8503().method_18854()&&w.method_8503().method_3828()&&w.method_8503().method_43500()&&!w.method_8503().method_3724()&&p.method_37908()==w&&p.method_5805()&&!p.method_31481()&&p.field_13974.method_14257()==class_1934.field_9216&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.method_45163()!=null&&!p.method_45163().method_51466()&&w.method_8503().method_3760().method_14602(p.method_5667())==p;}
 private static boolean profile(Admission a,class_3218 w,class_3222 p,long tick){
  if(a==null||a.profile()==null||!a.profile().correctedSelected()||a.profile().retainedOnly()||a.nativeSession()!=p.method_45163()||a.admittedSession()==null||a.life()==null||a.combatProfile()==null||a.room()==null||a.currentAuthority()==null||a.titles()==null)return false;
  var f=a.profile().fields();if(!(f.get("scope") instanceof Map<?,?> m)||scopeSha(m)==null||!CorrectedGearRolePolicy.STAGE.equals(m.get("stage"))||!CorrectedGearRolePolicy.GEOMETRY.equals(m.get("archive"))||!CorrectedGearRolePolicy.PACKSET.equals(m.get("packset")))return false;
  int role=a.profile().role(),level=a.profile().level();var phase=f.get("phase");return role>=1&&role<=6&&level>=1&&level<=10&&a.profile().account().equals(p.method_5667())&&p.method_5667().toString().replace("-","").equals(f.get("actor"))&&p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))&&f.get("observed") instanceof Long o&&o==tick&&hash(a.profile().nativeProfileSha())&&a.profile().nativeProfileSha().equals(f.get("nativeProfileSha"))&&
    (a.profile().originOnly()?Set.of("CLASS","MOUTH","FIELD","PAID").contains(phase):Set.of("HUNT_XP","DUNGEON_REWARD","SCOPE_MIGRATION").contains(phase))&&a.profile().current(w.method_8503(),w,p,a.admittedSession(),a.life(),a.combatProfile(),a.room(),w.method_8503().method_3780());
 }
 private Stage33GearSlotProjection.Snapshot snapshot(class_3222 p,boolean fresh){
  try{var map=((AttachmentTarget)p).getAttached(correctedType);if(map==null&&!fresh)return null;var v=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);if(map!=null)map.forEach((k,s)->v.put(Stage33GearSlotProjection.Slot.valueOf(k),s));var inv=p.method_31548();var raw=new class_1799[41];for(int i=0;i<41;i++)raw[i]=inv.method_5438(i);return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,raw,v);}catch(RuntimeException|LinkageError e){return null;}
 }
 record Projection(Map<String,Integer> stats,Map<UUID,String> signedBindings){}
 private Projection projection(class_3218 w,class_3222 p,Admission a,Stage33GearSlotProjection.Snapshot snap,long tick){
  var view=CorrectedGearSlotProjection.view(snap,a.titles());if(view==null)return null;var rows=new ArrayList<CorrectedGearRolePolicy.Equipped>();var proofs=new HashMap<UUID,String>();String scope=scopeSha((Map<?,?>)a.profile().fields().get("scope"));
  for(var v:view){
   var id=v.identity();if(!id.item().startsWith("origins_equipment:"))continue;var d=roles.exact(id.item());var stack=snap.slot(v.slot());
   if(d==null||!v.eligible()||!CorrectedGearTitle.correctedOrdinary(stack)||!roles.eligible(id.item(),v.slot(),d.historyMask(),a.profile().role(),a.profile().level()))return null;
   if(a.profile().role()==6&&!CorrectedGearTitle.universalGuardianCandidate(stack)&&!CorrectedGearTitle.historicalWarriorHandCandidate(stack))return null;
   String fp=CorrectedGearSlotProjection.fingerprint(stack,w.method_30349());if(!hash(fp))return null;
   var signed=host.roleProof(a,v.slot(),id,fp);if(signed==null||signed.binding()==null)return null;var got=signed.binding();
   if(!hash(got.durableTitleReceipt())||!hash(got.durableEquipReceipt()))return null;
   var wanted=new Binding(id.owner(),p.method_45163().comp_1085(),id.instance(),id.item(),v.slot().name(),id.epoch(),id.grade(),a.profile().role(),a.profile().level(),a.profile().profileRevision(),a.profile().nativeProfileSha(),tick,scope,fp,got.durableTitleReceipt(),got.durableEquipReceipt(),CorrectedGearRolePolicy.INDEX);
   if(!authenticate(signed,wanted,roleKey)||proofs.putIfAbsent(id.instance(),sha(canonical(wanted.fields())))!=null)return null;
   var expected=CorrectedGearTitle.PLAIN.equals(CorrectedGearTitle.appearance(stack))?CorrectedGearTitle.reconstructPlain(book,id.item(),id.owner(),id.instance(),id.grade(),id.epoch(),quality):null;
   if(CorrectedGearTitle.VISUAL.equals(CorrectedGearTitle.appearance(stack))){var seat=host.visualSeat(a);if(seat==null||!seat.matches(id.owner(),p.method_45163().comp_1085(),w.method_30349()))return null;expected=CorrectedGearTitle.reconstructVisual(book,seat,id.item(),id.owner(),id.instance(),id.grade(),id.epoch(),quality);}
   if(expected==null||!class_1799.method_31577(stack,expected))return null;
   int roll=Stage33BasicNativeGear.quality(id.instance(),id.item(),id.grade(),quality);rows.add(new CorrectedGearRolePolicy.Equipped(id.item(),v.slot(),id.instance(),roll));
  }
  var stat=roles.aggregate(rows,a.profile().role(),a.profile().level());return stat==null?null:new Projection(stat,Map.copyOf(proofs));
 }
 public static final class Verified{
  private final CorrectedGearCombatView owner;private final class_3218 world;private final class_3222 actor;private final long tick;private final Object session,handler;private final Stage33ClassProfileView profile;private final Stage33GearSlotProjection.Snapshot snapshot;private final Projection projection;
  private Verified(CorrectedGearCombatView v,class_3218 w,class_3222 p,long tick,Stage33ClassProfileView profile,Stage33GearSlotProjection.Snapshot s,Projection q){owner=v;world=w;actor=p;this.tick=tick;session=p.method_45163();handler=p.field_13987;this.profile=profile;snapshot=s;projection=q;}
  public Map<String,Integer> basisPoints(){return projection.stats();}
  public Stage33ClassProfileView earnedProfile(){return profile;}
  public boolean sameActor(class_3218 w,class_3222 p,long t){if(w!=world||p!=actor||t!=tick||!live(w,p,t)||session!=p.method_45163()||handler!=p.field_13987)return false;var now=owner.exact(w,p,t);return now!=null&&profile.sameLoadout(now.profile)&&profile.fields().equals(now.profile.fields())&&projection.equals(now.projection)&&Stage33GearSavedProjection.same(snapshot,now.snapshot);}
  public Long project(class_3218 w,class_3222 p,long t,Stage33GearCombatView.Action a,long amount,boolean element,long missing){return sameActor(w,p,t)?Stage33GearCombatView.arithmetic(projection.stats(),a,amount,element,missing):null;}
 }
 public Verified exact(class_3218 w,class_3222 p,long tick){
  if(host==null||!live(w,p,tick))return null;
  try{var a=host.current(w,p,tick);if(!profile(a,w,p,tick))return null;var before=snapshot(p,host.freshEmpty(a));if(before==null)return null;var first=projection(w,p,a,before,tick);if(first==null)return null;
   var b=host.current(w,p,tick);var after=snapshot(p,b!=null&&host.freshEmpty(b));if(!profile(b,w,p,tick)||!a.profile().sameLoadout(b.profile())||!a.profile().fields().equals(b.profile().fields())||a.nativeSession()!=b.nativeSession()||a.admittedSession()!=b.admittedSession()||a.life()!=b.life()||a.combatProfile()!=b.combatProfile()||a.room()!=b.room()||a.currentAuthority()!=b.currentAuthority()||a.titles()!=b.titles()||!Stage33GearSavedProjection.same(before,after))return null;
   var second=projection(w,p,b,after,tick);return first.equals(second)&&live(w,p,tick)?new Verified(this,w,p,tick,b.profile(),after,second):null;
  }catch(RuntimeException|LinkageError e){return null;}
 }
}
