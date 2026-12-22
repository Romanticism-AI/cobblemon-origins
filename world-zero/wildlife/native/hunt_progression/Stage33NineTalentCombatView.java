package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Read-only exact native current nine-choice view for class skill effects. No budget, score or attachment writer. */
public final class Stage33NineTalentCombatView implements Stage33ClassProfileView{
 record Identity(Object admittedSession,Object life,Object combatProfile,Object room){
  boolean valid(){return admittedSession!=null&&life!=null&&combatProfile!=null&&room!=null;}
  boolean same(Identity a){return a!=null&&valid()&&a.valid()&&admittedSession==a.admittedSession&&life==a.life&&combatProfile==a.combatProfile&&room==a.room;}
 }
 interface Host extends FiftyCurrentHuntProfileProof.Host{
  Identity exactClassIdentity(class_3218 w,class_3222 actor,int tick);
  /** Independently durable committed choice lineage, including verified empty lineage if no mark. */
  boolean exactSettledTalent(class_3218 w,class_3222 actor,Stage33NineTalentSave.Durable durable,FiftyHuntXpNativeSave.DurableProof profile,int tick);
  boolean legacyTalentWriterOff(class_3218 w,class_3222 actor);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Object connection;private final Identity identity;
 private final FiftyHuntXpPersistentProfile base;private final Stage33NineTalentBudget.Mark mark;
 private final FiftyHuntXpNativeSave.DurableProof baseProof;private final FiftyHuntXpScoreMirror.MirrorProof mirror;private final Stage33NineTalentSave.Durable durable;
 private final AttachmentType<FiftyHuntXpPersistentProfile> profileType;private final AttachmentType<Stage33NineTalentBudget.Mark> type;private final Host host;private final Stage33NineTalentBudget.Book book;
 private final int tick;private final long savedTick;private final List<Integer> choices;private final Map<String,Object> fields;
 private Stage33NineTalentCombatView(MinecraftServer s,class_3218 w,class_3222 a,Identity i,FiftyHuntXpPersistentProfile base,Stage33NineTalentBudget.Mark mark,FiftyHuntXpNativeSave.DurableProof p,FiftyHuntXpScoreMirror.MirrorProof mir,Stage33NineTalentSave.Durable d,AttachmentType<FiftyHuntXpPersistentProfile> pt,AttachmentType<Stage33NineTalentBudget.Mark> tt,Host h,Stage33NineTalentBudget.Book b,int t,long saved,Map<String,Object> fields){
  server=s;world=w;actor=a;connection=a.field_13987;identity=i;this.base=base;this.mark=mark;baseProof=p;mirror=mir;durable=d;profileType=pt;type=tt;host=h;book=b;tick=t;savedTick=saved;this.fields=Map.copyOf(fields);choices=mark==null?Stage33NineTalentBudget.EMPTY:mark.choice().after();}
 /** Old durable choices remain valid after actual earned XP increases, without minting or retroactively rebinding a receipt. */
 static boolean lineage(FiftyHuntXpPersistentProfile base,Stage33NineTalentBudget.Mark mark,boolean legacyOff,Stage33NineTalentBudget.Book book){
  if(base==null||!base.valid()||!legacyOff||book==null||base.role()<1||base.role()>5||base.points()!=base.level()-1||!base.talents().equals(List.of(0,0,0,0)))return false;
  if(mark==null)return true;
  if(!Stage33NineTalentBudget.valid(mark))return false;var s=mark.scope();var c=mark.choice();
  return s.owner().equals(base.owner())&&s.world().equals(base.world())&&s.deployment().equals(base.deployment())&&c.role()==base.role()&&c.xp()<=base.xp()&&c.level()<=base.level()&&c.profileRevision()<=base.revision()
      &&(c.profileRevision()!=base.revision()||c.profileSha().equals(Stage33NineTalentBudget.profileSha(base)))
      &&Stage33NineTalentBudget.vector(c.after(),base.level())&&book.accepts(c.role(),c.node(),c.branch());
 }
 static Stage33NineTalentCombatView observe(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof p,FiftyHuntXpScoreMirror.MirrorProof mirror,Stage33NineTalentSave.Durable d,AttachmentType<FiftyHuntXpPersistentProfile> pt,AttachmentType<Stage33NineTalentBudget.Mark> tt,Stage33NineTalentBudget.Book book,Host h){
  if(w==null||a==null||p==null||mirror==null||book==null||h==null||!FiftyHuntXpNativeSave.descriptor(pt)||!Stage33NineTalentSave.descriptor(tt))return null;
  try{var s=w.method_8503();if(s==null||!s.method_18854())return null;int t=s.method_3780();long saved=w.method_8510();
   var profile=FiftyCurrentHuntProfileProof.observe(w,a,p,mirror,pt,h);if(profile==null)return null;
   var base=p.mark();var owner=(AttachmentTarget)a;var m=owner.getAttached(tt);var i=h.exactClassIdentity(w,a,t);
   if(i==null||!i.valid()||!lineage(base,m,h.legacyTalentWriterOff(w,a),book)||m!=null&&(d==null||!m.equals(d.mark())||!Stage33NineTalentBudget.hash(d.sha())||d.committedTick()<m.choice().tick()||d.committedTick()>saved)||m==null&&d!=null||!h.exactSettledTalent(w,a,d,p,t)
      ||m!=null&&m.choice().tick()>saved||!Objects.equals(profile.fields().get("nativeProfileSha"),Stage33NineTalentBudget.profileSha(base)))return null;
   var v=new Stage33NineTalentCombatView(s,w,a,i,base,m,p,mirror,d,pt,tt,h,book,t,saved,profile.fields());return v.current(s,w,a,i.admittedSession,i.life,i.combatProfile,i.room,t)?v:null;
  }catch(RuntimeException|LinkageError ex){return null;}
 }
 public int role(){return base.role();}
 public int level(){return base.level();}
 public int xp(){return base.xp();}
 public boolean originOnly(){return false;}
 public Map<String,Object> fields(){return fields;}
 public long profileRevision(){return base.revision();}
 public String nativeProfileSha(){return Stage33NineTalentBudget.profileSha(base);}
 public long talentRevision(){return mark==null?0:mark.choice().revision();}
 public int choice(int level){return level>=2&&level<=10?choices.get(level-2):0;}
 public List<Integer> choices(){return choices;}
 public UUID account(){return base.owner();}
 public boolean sameLoadout(Stage33ClassProfileView other){
  return other instanceof Stage33NineTalentCombatView a&&server==a.server&&world==a.world&&actor==a.actor&&connection==a.connection&&identity.same(a.identity)&&base.equals(a.base)&&Objects.equals(mark,a.mark)&&host==a.host&&profileType==a.profileType&&type==a.type;
 }
 public boolean current(MinecraftServer s,class_3218 w,class_3222 a,Object session,Object life,Object profile,Object room,int t){
  if(s==null||s!=server||w!=world||a!=actor||!s.method_18854()||s.method_3780()!=t||t!=tick||w.method_8510()!=savedTick||a.field_13987!=connection||!identity.same(new Identity(session,life,profile,room)))return false;
  try{var exact=FiftyCurrentHuntProfileProof.observe(w,a,baseProof,mirror,profileType,host);var nativeActor=(AttachmentTarget)a;
   return exact!=null&&identity.same(host.exactClassIdentity(w,a,t))&&base.equals(nativeActor.getAttached(profileType))&&Objects.equals(mark,nativeActor.getAttached(type))&&lineage(base,mark,host.legacyTalentWriterOff(w,a),book)&&host.exactSettledTalent(w,a,durable,baseProof,t)&&w.method_8510()==savedTick&&a.field_13987==connection;
  }catch(RuntimeException|LinkageError ex){return false;}
 }
}
