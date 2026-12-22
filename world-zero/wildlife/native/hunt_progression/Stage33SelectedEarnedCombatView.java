package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedOriginNativeSave;
import origins.nativeproof.CorrectedOriginScope;
/** Independently selected corrected earned profile only, never old reserved role6 or a scoreboard fallback.
 * Reads the independent corrected nine-choice proof, not historical direct score or attachment. */
public final class Stage33SelectedEarnedCombatView implements Stage33ClassProfileView{
 interface Host extends FiftyCurrentHuntProfileProof.Host{
  Stage33NineTalentCombatView.Identity exactClassIdentity(class_3218 w,class_3222 actor,int tick);
  boolean legacyTalentWriterOff(class_3218 w,class_3222 actor);
  CorrectedNineTalentCombatProof.Verified exactCorrectedTalentCustody(class_3218 w,class_3222 actor,FiftyHuntXpNativeSave.DurableProof profile,int tick);
  /** Current selected Guardian earned branch must retain separately authenticated corrected native class origin lineage. */
  CorrectedOriginNativeSave.DurableProof exactGuardianOriginLineage(class_3218 w,class_3222 actor,FiftyHuntXpNativeSave.DurableProof profile,int tick);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Object connection;private final Stage33NineTalentCombatView.Identity identity;
 private final FiftyHuntXpNativeSave.DurableProof durable;private final FiftyHuntXpScoreMirror.MirrorProof mirror;private final AttachmentType<FiftyHuntXpPersistentProfile> type;private final AttachmentType<Stage33NineTalentBudget.Mark> legacyNine;
 private final CorrectedNineTalentCombatProof.Verified talents;private final Host host;private final FiftyHuntXpPersistentProfile marker;private final CorrectedOriginNativeSave.DurableProof guardianLineage;private final int tick;private final long saved;private final Map<String,Object> fields;
 private Stage33SelectedEarnedCombatView(MinecraftServer s,class_3218 w,class_3222 a,Stage33NineTalentCombatView.Identity id,FiftyHuntXpNativeSave.DurableProof p,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> pt,AttachmentType<Stage33NineTalentBudget.Mark> old,Host h,CorrectedOriginNativeSave.DurableProof lineage,CorrectedNineTalentCombatProof.Verified talents,int t,long saved,Map<String,Object> fields){
  server=s;world=w;actor=a;connection=a.field_13987;identity=id;durable=p;this.mirror=mirror;type=pt;legacyNine=old;host=h;marker=p.mark();guardianLineage=lineage;this.talents=talents;tick=t;this.saved=saved;this.fields=Map.copyOf(fields);}
 static boolean base(FiftyHuntXpPersistentProfile p,boolean legacyOff,boolean noOld,boolean selectedProof,CorrectedOriginNativeSave.DurableProof guardianLineage){
  return p!=null&&correctedBase(p)&&p.role()>=1&&p.role()<=6&&p.level()>=3&&p.xp()>=3&&p.points()==p.level()-1&&p.talents().equals(List.of(0,0,0,0))&&legacyOff&&noOld&&selectedProof&&(p.role()==6?guardianOrigin(p,guardianLineage):guardianLineage==null);}
 static boolean exactTalent(class_3218 w,class_3222 a,long saved,FiftyHuntXpPersistentProfile profile,Map<String,Object> fields,CorrectedNineTalentCombatProof.Verified proof){
   return profile!=null&&fields!=null&&fields.get("nativeProfileSha") instanceof String sha&&proof!=null&&proof.role()==profile.role()&&proof.level()==profile.level()&&proof.sameProfile(sha,profile.revision())&&proof.current(w,a,saved);
 }
 static boolean guardianOrigin(FiftyHuntXpPersistentProfile p,CorrectedOriginNativeSave.DurableProof lineage){
   if(p==null||lineage==null)return false;var m=lineage.marker();return m!=null&&m.valid()&&m.scope().exact()&&m.role()==6&&m.phase().equals("PAID")&&m.owner().equals(p.owner())&&m.realm()==p.realm()&&m.scope().world().equals(p.world())&&m.scope().deployment().equals(p.deployment())&&m.scope().archive().equals(p.geometry())&&m.scope().stage().equals(p.stage())&&m.scope().packset().equals(p.packset())&&m.scope().policy().equals(p.policy())&&lineage.fileSha().matches("[0-9a-f]{64}");}
 static boolean correctedBase(FiftyHuntXpPersistentProfile p){
   if(p==null||!p.valid()||!p.selected())return false;return new CorrectedOriginScope(p.deployment(),p.world(),p.geometry(),p.stage(),p.packset(),p.policy(),FiftyHuntXpPersistentProfile.GEOMETRY,FiftyHuntXpPersistentProfile.SELECTED_PAIR,FiftyHuntXpPersistentProfile.SELECTED_SOLO).exact();}
 static Stage33SelectedEarnedCombatView observe(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof p,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> pt,AttachmentType<Stage33NineTalentBudget.Mark> old,Host h){
  if(w==null||a==null||p==null||mirror==null||h==null||!FiftyHuntXpNativeSave.descriptor(pt)||!Stage33NineTalentSave.descriptor(old))return null;
  try{var s=w.method_8503();if(s==null||!s.method_18854())return null;int t=s.method_3780();long saved=w.method_8510();var m=p.mark();if(m==null)return null;
    var lineage=m.role()==6?h.exactGuardianOriginLineage(w,a,p,t):null;var target=(AttachmentTarget)a;
    var current=FiftyCurrentHuntProfileProof.observe(w,a,p,mirror,pt,h);var id=h.exactClassIdentity(w,a,t);if(current==null||id==null||!id.valid())return null;
    var talent=h.exactCorrectedTalentCustody(w,a,p,t);if(!base(m,h.legacyTalentWriterOff(w,a),target.getAttached(old)==null,exactTalent(w,a,saved,m,current.fields(),talent),lineage))return null;
    var v=new Stage33SelectedEarnedCombatView(s,w,a,id,p,mirror,pt,old,h,lineage,talent,t,saved,current.fields());return v.current(s,w,a,id.admittedSession(),id.life(),id.combatProfile(),id.room(),t)?v:null;
  }catch(RuntimeException|LinkageError ex){return null;}
 }
 public int role(){return marker.role();}public int level(){return marker.level();}public int xp(){return marker.xp();}public long profileRevision(){return marker.revision();}public String nativeProfileSha(){return (String)fields.get("nativeProfileSha");}
 public long talentRevision(){return talents.revision();}public int choice(int level){return talents.choice(level);}public List<Integer> choices(){return talents.choices();}public UUID account(){return marker.owner();}public Map<String,Object> fields(){return fields;}
 public boolean originOnly(){return false;}public boolean correctedSelected(){return true;}
 public boolean sameLoadout(Stage33ClassProfileView a){return a instanceof Stage33SelectedEarnedCombatView o&&server==o.server&&world==o.world&&actor==o.actor&&connection==o.connection&&identity.same(o.identity)&&marker.equals(o.marker)&&guardianLineage==o.guardianLineage&&talentRevision()==o.talentRevision()&&choices().equals(o.choices())&&host==o.host&&type==o.type&&legacyNine==o.legacyNine;}
 public boolean current(MinecraftServer s,class_3218 w,class_3222 a,Object session,Object life,Object profile,Object room,int t){
  if(s==null||s!=server||w!=world||a!=actor||!s.method_18854()||s.method_3780()!=t||t!=tick||w.method_8510()!=saved||a.field_13987!=connection||!identity.same(new Stage33NineTalentCombatView.Identity(session,life,profile,room)))return false;
  try{var c=FiftyCurrentHuntProfileProof.observe(w,a,durable,mirror,type,host);var target=(AttachmentTarget)a;var lineage=role()==6?host.exactGuardianOriginLineage(w,a,durable,t):null;
    var fresh=host.exactCorrectedTalentCustody(w,a,durable,t);return c!=null&&fields.equals(c.fields())&&guardianLineage==lineage&&base(marker,host.legacyTalentWriterOff(w,a),target.getAttached(legacyNine)==null,exactTalent(w,a,saved,marker,fields,talents)&&exactTalent(w,a,saved,marker,fields,fresh)&&fresh.revision()==talents.revision()&&fresh.choices().equals(talents.choices()),lineage)&&identity.same(host.exactClassIdentity(w,a,t))&&a.field_13987==connection&&w.method_8510()==saved;
  }catch(RuntimeException|LinkageError ex){return false;}
 }
}
