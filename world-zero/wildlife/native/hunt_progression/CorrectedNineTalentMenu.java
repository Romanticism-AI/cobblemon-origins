package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
/** Corrected native six-role request menu. Server-created one-time request only;
 * the durable shared TALENT journal and native save writer remain independent. */
final class CorrectedNineTalentMenu {
 record Selection(int node,int branch,int available){}
 record View(int role,int level,long revision,List<Integer> choices,boolean spendAllowed){
  View(int role,int level,long revision,List<Integer> choices){this(role,level,revision,choices,true);}
  View{choices=List.copyOf(choices);}
  int available(){return CorrectedNineTalentBudget.remaining(choices,level);}
 }
 static Selection select(View v,int code,long displayedRevision,CorrectedNineTalentBudget.Book book){
  if(v==null||!v.spendAllowed()||book==null||v.role()<1||v.role()>6||v.level()<3||v.level()>10||v.revision()<0||v.revision()>9||displayedRevision!=v.revision()||v.available()<1||code/100!=v.role())return null;
  int k=code%100,node=k/2,branch=k%2+1;
  if(!book.accepts(v.role(),node,branch)||node>v.level()||v.choices().get(node-2)!=0)return null;
  var pre=CorrectedNineTalentBudget.PRE.get(node);if(pre!=null&&v.choices().get(pre-2)==0)return null;
  return new Selection(node,branch,v.available());
 }
 interface Host{
  /** Source must be independent of requested code/branch; opaque current native proof. */
  CorrectedNineTalentCombatProof.Verified exactCurrent(class_3218 world,class_3222 actor,long tick);
  boolean legacyWritersOff(class_3218 world,class_3222 actor);
  UUID issueUniqueNonce(class_3218 world,class_3222 actor,long tick);
 }
 private final Host host;private final CorrectedNineTalentBudget.Book book;private final AttachmentType<FiftyHuntXpPersistentProfile> profile;private final AttachmentType<CorrectedNineTalentBudget.Mark> talent;
 private CorrectedNineTalentMenu(Host host,CorrectedNineTalentBudget.Book book,AttachmentType<FiftyHuntXpPersistentProfile> p,AttachmentType<CorrectedNineTalentBudget.Mark> t){this.host=host;this.book=book;profile=p;talent=t;}
 static CorrectedNineTalentMenu candidate(boolean requested,Host h,CorrectedNineTalentBudget.Book book,AttachmentType<FiftyHuntXpPersistentProfile> p,AttachmentType<CorrectedNineTalentBudget.Mark> t){
  if(!requested)return new CorrectedNineTalentMenu(null,null,null,null);
  if(h==null||book==null||!FiftyHuntXpNativeSave.descriptor(p)||!CorrectedNineTalentSave.descriptor(t))throw new IllegalArgumentException("independent corrected menu authority");
  return new CorrectedNineTalentMenu(h,book,p,t);
 }
 private record Snapshot(FiftyHuntXpPersistentProfile profile,CorrectedNineTalentBudget.Mark mark,View view,Object session,Object handler,long tick){}
 private Snapshot current(class_3218 w,class_3222 p){
  if(host==null||w==null||p==null||p.method_37908()!=w||!host.legacyWritersOff(w,p))return null;
  try{long tick=w.method_8510();var proof=host.exactCurrent(w,p,tick);if(proof==null||!proof.current(w,p,tick))return null;var a=(AttachmentTarget)p;
   var q=a.getAttached(profile);var m=a.getAttached(talent);
   if(q==null||!q.valid()||!q.owner().equals(p.method_5667())||!q.selected()||!CorrectedNineTalentBudget.STAGE.equals(q.stage())||!CorrectedNineTalentBudget.GEOMETRY.equals(q.geometry())||!CorrectedNineTalentBudget.PACKSET.equals(q.packset())||!proof.sameProfile(CorrectedNineTalentBudget.profileSha(q),q.revision())||proof.role()!=q.role()||proof.level()!=q.level()||!proof.choices().equals(m==null?CorrectedNineTalentBudget.EMPTY:m.choice().after())||proof.revision()!=(m==null?0:m.choice().revision())||!host.legacyWritersOff(w,p)||!proof.current(w,p,tick))return null;
   return new Snapshot(q,m,new View(q.role(),q.level(),proof.revision(),proof.choices()),p.method_45163(),p.field_13987,tick);
  }catch(RuntimeException|LinkageError e){return null;}
 }
 View view(class_3218 w,class_3222 p){var s=current(w,p);return s==null?null:s.view();}
 static final class Request{
  private final CorrectedNineTalentBudget.Mark mark;private final class_3222 actor;private final Snapshot original;
  private Request(CorrectedNineTalentBudget.Mark m,class_3222 a,Snapshot s){mark=m;actor=a;original=s;}
  CorrectedNineTalentBudget.Mark mark(){return mark;}
  byte[] intent(){return CorrectedNineTalentBudget.wire(mark,null);}
 }
 Request request(class_3218 w,class_3222 p,int code,long displayedRevision){
  var s=current(w,p);if(s==null)return null;var choice=select(s.view(),code,displayedRevision,book);if(choice==null)return null;
  var n=host.issueUniqueNonce(w,p,s.tick());if(!CorrectedNineTalentBudget.uuid(n)||!s.equals(current(w,p)))return null;var q=s.profile();var after=new ArrayList<>(s.view().choices());after.set(choice.node()-2,choice.branch());
  var scope=new CorrectedNineTalentBudget.Scope(q.owner(),q.world(),q.deployment(),p.method_45163().comp_1085(),n,q.stage(),q.geometry(),q.packset(),CorrectedNineTalentBudget.TREE);
  var c=new CorrectedNineTalentBudget.Choice(q.role(),q.xp(),q.level(),q.revision(),CorrectedNineTalentBudget.profileSha(q),s.view().revision()+1,s.tick(),choice.node(),choice.branch(),s.view().choices(),after);
  var m=new CorrectedNineTalentBudget.Mark(scope,c);
  return CorrectedNineTalentBudget.previous(s.mark(),m)&&CorrectedNineTalentBudget.base(m,q,CorrectedNineTalentBudget.profileSha(q),true,book)?new Request(m,p,s):null;
 }
 /** No write authority: exact request remains bound to same life/session and budget.
  * Durable journal must separately reserve and mark STARTED before native save. */
 boolean current(class_3218 w,class_3222 p,Request r){
  if(r==null||p!=r.actor)return false;var s=current(w,p);var o=r.original;
  return s!=null&&s.session()==o.session()&&s.handler()==o.handler()&&s.profile().equals(o.profile())&&Objects.equals(s.mark(),o.mark())&&s.view().equals(o.view())&&s.tick()>=o.tick()&&s.tick()-o.tick()<=40&&CorrectedNineTalentBudget.previous(s.mark(),r.mark);
 }
}
