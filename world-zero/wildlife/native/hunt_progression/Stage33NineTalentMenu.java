package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
/** Typed ingress to exact request-only nine-node data pack and absolute presentation mirror.
 * Scoreboard data only identifies a choice; current saved profile/custody remain authoritative. */
final class Stage33NineTalentMenu {
 static final int MISSING=Integer.MIN_VALUE;
 record Stamp(int code,int displayRevision,int available,int stampedRevision,int stampedRole,int stampedLevel,int stampedRealm,int stampedLeave,int liveLeave){}
 record Selected(int node,int branch,int role,int earnedLevel,int available){}
 static Selected select(Stamp s,int role,int lv,int realm,long revision,List<Integer> branches,Stage33NineTalentBudget.Book book){
  if(s==null||book==null||role<1||role>5||lv<3||lv>10||realm<1||realm>3||revision<0||revision>9||
    s.displayRevision!=revision||s.stampedRevision!=revision||s.stampedRole!=role||s.stampedLevel!=lv||s.stampedRealm!=realm||s.stampedLeave<0||s.stampedLeave!=s.liveLeave||
    s.available!=Stage33NineTalentBudget.remaining(branches,lv)||s.available<1||s.code/100!=role)return null;
  int code=s.code%100,node=code/2,branch=code%2+1;
  if(!book.accepts(role,node,branch)||node>lv||branches.get(node-2)!=0)return null;
  Integer pre=Stage33NineTalentBudget.PRE.get(node);if(pre!=null&&branches.get(pre-2)==0)return null;
  return new Selected(node,branch,role,lv,s.available);
 }
 private static int score(class_269 b,class_9015 holder,String name){
  var objective=b.method_1170(name);if(objective==null||objective.method_1116()!=class_274.field_1468)return MISSING;
  var value=b.method_55430(holder,objective);return value==null?MISSING:value.method_55397();
 }
 private static int leave(class_269 b,class_9015 who){
  var o=b.method_1170("ot33_leave");if(o==null||!"minecraft.custom:minecraft.leave_game".equals(o.method_1116().method_1225()))return MISSING;
  var v=b.method_55430(who,o);return v==null?MISSING:v.method_55397();
 }
 private static boolean put(class_269 b,class_9015 who,String name,int value){
  var o=b.method_1170(name);if(o==null||o.method_1116()!=class_274.field_1468)return false;b.method_55425(who,o,false).method_55410(value);return score(b,who,name)==value;
 }
 interface Host{
  boolean authenticCurrent(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof base,FiftyHuntXpScoreMirror.MirrorProof mirror);
  boolean exactSettledTalent(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark current);
  boolean legacyTalentWriterOff(class_3218 w,class_3222 p);
  boolean exactPresentationWrite(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark current);
 }
 static final class Pending{
  private final class_3222 actor;private final Object handler,session;private final FiftyHuntXpPersistentProfile profile;private final Stage33NineTalentBudget.Mark old;private final Stamp stamp;private final Selected selected;private final long observed;
  private Pending(class_3222 a,Object h,Object s,FiftyHuntXpPersistentProfile p,Stage33NineTalentBudget.Mark old,Stamp stamp,Selected choice,long t){actor=a;handler=h;session=s;profile=p;this.old=old;this.stamp=stamp;selected=choice;observed=t;}
  Selected selected(){return selected;}long observed(){return observed;}
 }
 private static boolean scope(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof base,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> profile,AttachmentType<Stage33NineTalentBudget.Mark> talent,Host host){
  if(w==null||p==null||base==null||mirror==null||!mirror.exact(base)||host==null||!FiftyHuntXpNativeSave.descriptor(profile)||!Stage33NineTalentSave.descriptor(talent))return false;
  var s=w.method_8503();var m=base.mark();var a=(AttachmentTarget)p;var old=a.getAttached(talent);
  if(m==null||!m.valid()||m.role()>5||m.points()!=m.level()-1||!m.talents().equals(List.of(0,0,0,0))||!m.owner().equals(p.method_5667())||!m.equals(a.getAttached(profile))||
   !s.method_18854()||!s.method_3828()||!s.method_43500()||s.method_3724()||p.method_37908()!=w||!p.method_5805()||p.method_31481()||s.method_3760().method_14602(p.method_5667())!=p||p.method_45163()==null||
   p.method_45163().method_51466()||!host.authenticCurrent(w,p,base,mirror)||!host.legacyTalentWriterOff(w,p)||!host.exactSettledTalent(w,p,old))return false;
  if(old!=null){var c=old.choice();var z=old.scope();if(!Stage33NineTalentBudget.valid(old)||!z.owner().equals(m.owner())||!z.world().equals(m.world())||!z.deployment().equals(m.deployment())||c.role()!=m.role()||c.profileRevision()>m.revision()||c.xp()>m.xp()||!Stage33NineTalentBudget.vector(c.after(),m.level()))return false;}
  var b=w.method_8428();var armed=class_9015.method_55422("#armed");
  return score(b,armed,"ot33_gate")==1&&score(b,class_9015.method_55422("#native_host"),"ot33_host")==1&&score(b,class_9015.method_55422("#talents"),"owtal_gate")==0&&
   score(b,p,"owzp_class")==m.role()&&score(b,p,"owzp_lv")==m.level()&&score(b,p,"owzp_xp")==m.xp()&&score(b,p,"owzp_pt")==m.points()&&score(b,p,"owz_realm")==m.realm()&&score(b,p,"owz_entry_safe")==0&&
   List.of(score(b,p,"owzp_t2"),score(b,p,"owzp_t4"),score(b,p,"owzp_t7"),score(b,p,"owzp_t10")).equals(m.talents());
 }
 private static Stamp stamp(class_269 b,class_3222 p){return new Stamp(score(b,p,"ot33_pending"),score(b,p,"ot33_revision"),score(b,p,"ot33_available"),score(b,p,"ot33_p_rev"),score(b,p,"ot33_p_class"),score(b,p,"ot33_p_lv"),score(b,p,"ot33_p_realm"),score(b,p,"ot33_p_leave"),leave(b,p));}
 static Pending read(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof base,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> profile,AttachmentType<Stage33NineTalentBudget.Mark> talent,Host host,Stage33NineTalentBudget.Book book){
  if(!scope(w,p,base,mirror,profile,talent,host))return null;
  var old=((AttachmentTarget)p).getAttached(talent);var m=base.mark();long rev=old==null?0:old.choice().revision();var vector=old==null?Stage33NineTalentBudget.EMPTY:old.choice().after();
  var b=w.method_8428();var stamp=stamp(b,p);var c=select(stamp,m.role(),m.level(),m.realm(),rev,vector,book);
  return c!=null&&stamp.equals(stamp(b,p))&&scope(w,p,base,mirror,profile,talent,host)?new Pending(p,p.field_13987,p.method_45163(),m,old,stamp,c,w.method_8510()):null;
 }
 static Stage33NineTalentBudget.Mark project(Pending request,class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof base,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> profile,AttachmentType<Stage33NineTalentBudget.Mark> talent,Host host,Stage33NineTalentBudget.Book book,UUID serverIssuedNonce){
  if(request==null||request.actor!=p||request.handler!=p.field_13987||request.session!=p.method_45163()||!Stage33NineTalentBudget.uuid(serverIssuedNonce)||!scope(w,p,base,mirror,profile,talent,host)||!request.profile.equals(base.mark())||!Objects.equals(request.old,((AttachmentTarget)p).getAttached(talent))||
   w.method_8510()<request.observed||w.method_8510()-request.observed>40||!request.stamp.equals(stamp(w.method_8428(),p)))return null;
  var m=base.mark();var prev=request.old;var c=request.selected;var before=prev==null?Stage33NineTalentBudget.EMPTY:prev.choice().after();var after=new ArrayList<>(before);after.set(c.node-2,c.branch);
  var scope=new Stage33NineTalentBudget.Scope(m.owner(),m.world(),m.deployment(),p.method_45163().comp_1085(),serverIssuedNonce,m.stage(),m.geometry(),Stage33NineTalentBudget.TREE);
  var choice=new Stage33NineTalentBudget.Choice(m.role(),m.xp(),m.level(),m.revision(),Stage33NineTalentBudget.profileSha(m),prev==null?1:prev.choice().revision()+1,request.observed,c.node,c.branch,before,after);
  var next=new Stage33NineTalentBudget.Mark(scope,choice);return Stage33NineTalentBudget.previous(prev,next)&&Stage33NineTalentBudget.base(next,m,Stage33NineTalentBudget.profileSha(m),true,book)?next:null;
 }
 /** Only absolute display values from settled native custody; no canonical XP/point edits. */
 static boolean mirror(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof base,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> profile,AttachmentType<Stage33NineTalentBudget.Mark> talent,Host host){
  if(!scope(w,p,base,mirror,profile,talent,host))return false;var old=((AttachmentTarget)p).getAttached(talent);if(!host.exactPresentationWrite(w,p,old))return false;
  var b=w.method_8428();var vector=old==null?Stage33NineTalentBudget.EMPTY:old.choice().after();int revision=old==null?0:(int)old.choice().revision(),available=Stage33NineTalentBudget.remaining(vector,base.mark().level());
  if(!put(b,p,"ot33_revision",revision)||!host.exactPresentationWrite(w,p,old)||!put(b,p,"ot33_available",available))return false;
  int pending=score(b,p,"ot33_pending");if(pending==MISSING)return put(b,p,"ot33_pending",0);
  // Do not discard a newer choice. Clear only the exact completed stamped request.
  if(old!=null&&pending==old.choice().role()*100+old.choice().node()*2+old.choice().branch()-1&&score(b,p,"ot33_p_rev")==revision-1)
   return host.exactPresentationWrite(w,p,old)&&put(b,p,"ot33_pending",0);
  return pending==0;
 }
}
