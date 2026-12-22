package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedOriginMarker;
import origins.nativeproof.CorrectedOriginNativeSave;
/** Corrected Woodland native origin class proof L1/L2/PAID L3, including actual role6 successor.
 * No conversion of old origin or reserved pilot, no early talent spend, current durable save required. */
public final class Stage33CorrectedOriginCombatView implements Stage33ClassProfileView{
 interface Host{
  Stage33NineTalentCombatView.Identity exactClassIdentity(class_3218 w,class_3222 actor,int tick);
  boolean legacyTalentWriterOff(class_3218 w,class_3222 actor);
  boolean exactSelectedEmptyTalentCustody(class_3218 w,class_3222 actor,CorrectedOriginNativeSave.DurableProof current,int tick);
  /** Role6 exact independent durable corrected Guardian class receipt ancestry, not current class score. */
  CorrectedOriginNativeSave.DurableProof correctedGuardianClassLineage(class_3218 w,class_3222 actor,CorrectedOriginNativeSave.DurableProof current,int tick);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Object connection;private final Stage33NineTalentCombatView.Identity identity;
 private final CorrectedOriginNativeSave reader;private final CorrectedOriginNativeSave.DurableProof durable;private final CorrectedOriginMarker marker;
 private final AttachmentType<CorrectedOriginMarker> origin;private final AttachmentType<FiftyHuntXpPersistentProfile> earned;private final AttachmentType<Stage33NineTalentBudget.Mark> legacyNine;
 private final Host host;private final CorrectedOriginNativeSave.DurableProof guardianLineage;private final int tick;private final long saved;private final Map<String,Object> fields;
 private Stage33CorrectedOriginCombatView(MinecraftServer s,class_3218 w,class_3222 a,Stage33NineTalentCombatView.Identity id,CorrectedOriginNativeSave reader,CorrectedOriginNativeSave.DurableProof proof,AttachmentType<CorrectedOriginMarker> origin,AttachmentType<FiftyHuntXpPersistentProfile> earned,AttachmentType<Stage33NineTalentBudget.Mark> old,Host h,CorrectedOriginNativeSave.DurableProof guardian,int t,long saved,Map<String,Object> fields){
  server=s;world=w;actor=a;connection=a.field_13987;identity=id;this.reader=reader;durable=proof;marker=proof.marker();this.origin=origin;this.earned=earned;legacyNine=old;host=h;guardianLineage=guardian;tick=t;this.saved=saved;this.fields=Map.copyOf(fields);}
 static boolean lineage(CorrectedOriginMarker m,boolean legacyOff,boolean noEarned,boolean noOld,boolean noSelected,CorrectedOriginNativeSave.DurableProof guardian){
  return m!=null&&m.valid()&&m.scope().exact()&&m.role()>=1&&m.role()<=6&&m.level()>=1&&m.level()<=3&&Set.of("CLASS","MOUTH","FIELD","PAID").contains(m.phase())&&m.points()==m.level()-1&&m.talents().equals(List.of(0,0,0,0))&&legacyOff&&noEarned&&noOld&&noSelected&&(m.role()==6?guardianClass(m,guardian):guardian==null);}
 static boolean guardianClass(CorrectedOriginMarker m,CorrectedOriginNativeSave.DurableProof proof){
   if(m==null||proof==null)return false;var c=proof.marker();return c!=null&&c.valid()&&c.phase().equals("CLASS")&&c.role()==6&&c.owner().equals(m.owner())&&c.scope().equals(m.scope())&&c.realm()==m.realm()&&c.revision()<=m.revision()&&c.savedTick()<=m.savedTick()&&(!m.phase().equals("CLASS")||c.digest().equals(m.digest()))&&proof.fileSha().matches("[0-9a-f]{64}");}
 static Stage33CorrectedOriginCombatView observe(class_3218 w,class_3222 a,CorrectedOriginNativeSave reader,CorrectedOriginNativeSave.DurableProof proof,AttachmentType<CorrectedOriginMarker> origin,AttachmentType<FiftyHuntXpPersistentProfile> earned,AttachmentType<Stage33NineTalentBudget.Mark> old,Host host){
  if(w==null||a==null||reader==null||proof==null||host==null||!CorrectedOriginNativeSave.descriptor(origin)||!FiftyHuntXpNativeSave.descriptor(earned)||!Stage33NineTalentSave.descriptor(old))return null;
  try{var s=w.method_8503();if(s==null||!s.method_18854())return null;int t=s.method_3780();long saved=w.method_8510();var target=(AttachmentTarget)a;var m=proof.marker();if(m==null||!m.equals(target.getAttached(origin)))return null;
    var guardian=m.role()==6?host.correctedGuardianClassLineage(w,a,proof,t):null;
    if(!lineage(m,host.legacyTalentWriterOff(w,a),target.getAttached(earned)==null,target.getAttached(old)==null,host.exactSelectedEmptyTalentCustody(w,a,proof,t),guardian))return null;
    var c=reader.currentRead(w,a,proof);var id=host.exactClassIdentity(w,a,t);if(c==null||id==null||!id.valid()||!m.digest().equals(c.fields().get("nativeProfileSha")))return null;
    var v=new Stage33CorrectedOriginCombatView(s,w,a,id,reader,proof,origin,earned,old,host,guardian,t,saved,c.fields());return v.current(s,w,a,id.admittedSession(),id.life(),id.combatProfile(),id.room(),t)?v:null;
  }catch(RuntimeException|LinkageError ex){return null;}
 }
 public int role(){return marker.role();}public int level(){return marker.level();}public int xp(){return marker.xp();}public long profileRevision(){return marker.revision();}public String nativeProfileSha(){return marker.digest();}
 public long talentRevision(){return 0;}public int choice(int level){return 0;}public List<Integer> choices(){return Collections.nCopies(9,0);}public UUID account(){return marker.owner();}
 public Map<String,Object> fields(){return fields;}public boolean originOnly(){return true;}public boolean correctedSelected(){return true;}
 public boolean sameLoadout(Stage33ClassProfileView a){return a instanceof Stage33CorrectedOriginCombatView o&&server==o.server&&world==o.world&&actor==o.actor&&connection==o.connection&&identity.same(o.identity)&&marker.equals(o.marker)&&guardianLineage==o.guardianLineage&&host==o.host&&reader==o.reader&&origin==o.origin&&earned==o.earned&&legacyNine==o.legacyNine;}
 public boolean current(MinecraftServer s,class_3218 w,class_3222 a,Object session,Object life,Object profile,Object room,int t){
  if(s==null||s!=server||w!=world||a!=actor||!s.method_18854()||s.method_3780()!=t||t!=tick||w.method_8510()!=saved||a.field_13987!=connection||!identity.same(new Stage33NineTalentCombatView.Identity(session,life,profile,room)))return false;
  try{var target=(AttachmentTarget)a;var c=reader.currentRead(w,a,durable);var guardian=role()==6?host.correctedGuardianClassLineage(w,a,durable,t):null;
    return c!=null&&fields.equals(c.fields())&&marker.equals(target.getAttached(origin))&&guardianLineage==guardian&&lineage(marker,host.legacyTalentWriterOff(w,a),target.getAttached(earned)==null,target.getAttached(legacyNine)==null,host.exactSelectedEmptyTalentCustody(w,a,durable,t),guardian)&&identity.same(host.exactClassIdentity(w,a,t))&&a.field_13987==connection&&w.method_8510()==saved;
  }catch(RuntimeException|LinkageError ex){return false;}
 }
}
