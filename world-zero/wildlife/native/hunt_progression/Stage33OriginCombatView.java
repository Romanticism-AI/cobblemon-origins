package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.FiftyOriginMarker;
import origins.nativeproof.FiftyOriginNativeSave;
/** Exact original native CLASS L1 / MOUTH or FIELD L2 / PAID L3 before first earned marker current proof. No manufactured hunt XP or point spend. */
public final class Stage33OriginCombatView implements Stage33ClassProfileView{
 interface Host{
   Stage33NineTalentCombatView.Identity exactClassIdentity(class_3218 w,class_3222 actor,int t);
   boolean legacyTalentWriterOff(class_3218 w,class_3222 actor);
   boolean exactOriginOnlyEmptyNine(class_3218 w,class_3222 actor,FiftyOriginNativeSave.DurableProof proof,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Object connection;
 private final Stage33NineTalentCombatView.Identity identity;private final FiftyOriginNativeSave reader;private final FiftyOriginNativeSave.DurableProof durable;private final FiftyOriginMarker marker;
 private final AttachmentType<FiftyHuntXpPersistentProfile> earned;private final AttachmentType<Stage33NineTalentBudget.Mark> talent;private final Host host;private final int tick;private final long saved;private final Map<String,Object> fields;
 private Stage33OriginCombatView(MinecraftServer s,class_3218 w,class_3222 a,Stage33NineTalentCombatView.Identity i,FiftyOriginNativeSave r,FiftyOriginNativeSave.DurableProof d,AttachmentType<FiftyHuntXpPersistentProfile> e,AttachmentType<Stage33NineTalentBudget.Mark> tn,Host h,int t,long saved,Map<String,Object> fields){
   server=s;world=w;actor=a;connection=a.field_13987;identity=i;reader=r;durable=d;marker=d.marker();earned=e;talent=tn;host=h;tick=t;this.saved=saved;this.fields=Map.copyOf(fields);}
 static boolean originLineage(FiftyOriginMarker m,boolean legacyOff,boolean noEarned,boolean noNine){
   return m!=null&&m.valid()&&legacyOff&&noEarned&&noNine&&m.role()>=1&&m.role()<=5&&m.level()>=1&&m.level()<=3&&Set.of("CLASS","MOUTH","FIELD","PAID").contains(m.phase())&&m.points()==m.level()-1&&m.talents().equals(List.of(0,0,0,0));}
 static Stage33OriginCombatView observe(class_3218 w,class_3222 a,FiftyOriginNativeSave reader,FiftyOriginNativeSave.DurableProof proof,AttachmentType<FiftyHuntXpPersistentProfile> earned,AttachmentType<Stage33NineTalentBudget.Mark> talent,Host host){
   if(w==null||a==null||reader==null||proof==null||host==null||!FiftyHuntXpNativeSave.descriptor(earned)||!Stage33NineTalentSave.descriptor(talent))return null;
   try{var s=w.method_8503();if(s==null||!s.method_18854())return null;int tick=s.method_3780();long saved=w.method_8510();var nativeActor=(AttachmentTarget)a;
     var current=reader.currentRead(w,a,proof);if(current==null||!originLineage(proof.marker(),host.legacyTalentWriterOff(w,a),nativeActor.getAttached(earned)==null,nativeActor.getAttached(talent)==null)||!host.exactOriginOnlyEmptyNine(w,a,proof,tick))return null;
     var id=host.exactClassIdentity(w,a,tick);if(id==null||!id.valid()||!proof.marker().digest().equals(current.fields().get("nativeProfileSha")))return null;
     var v=new Stage33OriginCombatView(s,w,a,id,reader,proof,earned,talent,host,tick,saved,current.fields());return v.current(s,w,a,id.admittedSession(),id.life(),id.combatProfile(),id.room(),tick)?v:null;
   }catch(RuntimeException|LinkageError ex){return null;}
 }
 public int role(){return marker.role();}public int level(){return marker.level();}public int xp(){return marker.xp();}
 public long profileRevision(){return marker.revision();}public String nativeProfileSha(){return marker.digest();}public long talentRevision(){return 0;}
 public int choice(int level){return 0;}public List<Integer> choices(){return Collections.nCopies(9,0);}public UUID account(){return marker.owner();}
 public Map<String,Object> fields(){return fields;}public boolean originOnly(){return true;}
 public boolean sameLoadout(Stage33ClassProfileView a){return a instanceof Stage33OriginCombatView o&&server==o.server&&world==o.world&&actor==o.actor&&connection==o.connection&&identity.same(o.identity)&&marker.equals(o.marker)&&host==o.host&&reader==o.reader&&earned==o.earned&&talent==o.talent;}
 public boolean current(MinecraftServer s,class_3218 w,class_3222 a,Object session,Object life,Object profile,Object room,int t){
   if(s==null||s!=server||w!=world||a!=actor||!s.method_18854()||s.method_3780()!=t||t!=tick||w.method_8510()!=saved||a.field_13987!=connection||!identity.same(new Stage33NineTalentCombatView.Identity(session,life,profile,room)))return false;
   try{var current=reader.currentRead(w,a,durable);var nativeActor=(AttachmentTarget)a;
     return current!=null&&fields.equals(current.fields())&&originLineage(marker,host.legacyTalentWriterOff(w,a),nativeActor.getAttached(earned)==null,nativeActor.getAttached(talent)==null)&&identity.same(host.exactClassIdentity(w,a,t))&&host.exactOriginOnlyEmptyNine(w,a,durable,t)&&a.field_13987==connection&&w.method_8510()==saved;
   }catch(RuntimeException|LinkageError ex){return false;}
 }
}
