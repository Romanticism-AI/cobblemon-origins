package origins.huntxp;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
/** Opaque current corrected talent view. Independent durable marker receipt
 * and actual native selected profile; no historical or score-only fallback. */
public final class CorrectedNineTalentCombatProof{
 static final String DOMAIN="origins/corrected-woodland-current-nine-talent/2";
 static final long FRESH_TICKS=20;
 static boolean fresh(long observed,long now){return observed>=0&&now>=observed&&now-observed<=FRESH_TICKS;}
 private static final Gson GSON=new Gson();
 record Claim(UUID owner,UUID session,UUID world,UUID deployment,String stage,String geometry,String packset,String profileSha,long profileRevision,int role,int level,long observed,String markerSha,long talentRevision,String nativeFileSha,String commonReceiptSha){
  Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("owner",owner.toString());m.put("session",session.toString());m.put("world",world.toString());m.put("deployment",deployment.toString());m.put("stage",stage);m.put("geometry",geometry);m.put("packset",packset);m.put("profileSha",profileSha);m.put("profileRevision",profileRevision);m.put("role",role);m.put("level",level);m.put("observed",observed);m.put("markerSha",markerSha);m.put("talentRevision",talentRevision);m.put("nativeFileSha",nativeFileSha);m.put("commonReceiptSha",commonReceiptSha);return m;}
 }
 record Signed(Claim claim,byte[] tag){public Signed{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 interface Authority{
  /** Independent current owner/profile/actual active source and common settled talent receipt. */
  Signed current(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile exact,CorrectedNineTalentBudget.Mark mark,long now);
  boolean historicalTalentAttachmentAbsent(class_3218 w,class_3222 p);
 }
 static byte[] canonical(Claim c){return GSON.toJson(c.fields()).getBytes(StandardCharsets.US_ASCII);}
 static boolean key(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 static boolean verify(Signed s,Claim expected,SecretKey k){
  if(s==null||s.tag()==null||s.tag().length!=32||expected==null||!expected.equals(s.claim())||!key(k))return false;
  try{var m=Mac.getInstance("HmacSHA256");m.init(k);m.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(s.tag(),m.doFinal(canonical(expected)));}catch(Exception e){return false;}
 }
 private final Authority host;private final AttachmentType<CorrectedNineTalentBudget.Mark> talent;private final AttachmentType<FiftyHuntXpPersistentProfile> profile;private final SecretKey key;
 private CorrectedNineTalentCombatProof(Authority h,AttachmentType<CorrectedNineTalentBudget.Mark> t,AttachmentType<FiftyHuntXpPersistentProfile> p,SecretKey k){host=h;talent=t;profile=p;key=k;}
 static CorrectedNineTalentCombatProof candidate(boolean requested,Authority h,AttachmentType<CorrectedNineTalentBudget.Mark> t,AttachmentType<FiftyHuntXpPersistentProfile> p,SecretKey k){
  if(!requested)return new CorrectedNineTalentCombatProof(null,null,null,null);
  if(h==null||!CorrectedNineTalentSave.descriptor(t)||!FiftyHuntXpNativeSave.descriptor(p)||!key(k))throw new IllegalArgumentException("independent corrected nine talent current proof");
  return new CorrectedNineTalentCombatProof(h,t,p,k);
 }
 private static boolean actual(class_3218 w,class_3222 p,long now){return w!=null&&p!=null&&w.method_8510()==now&&w.method_8503().method_18854()&&w.method_8503().method_3828()&&w.method_8503().method_43500()&&!w.method_8503().method_3724()&&p.method_37908()==w&&p.method_5805()&&!p.method_31481()&&p.field_13974.method_14257()==class_1934.field_9216&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.method_45163()!=null&&!p.method_45163().method_51466()&&w.method_8503().method_3760().method_14602(p.method_5667())==p;}
 private static boolean base(FiftyHuntXpPersistentProfile b,class_3222 p){
  return b!=null&&b.valid()&&b.selected()&&CorrectedNineTalentBudget.STAGE.equals(b.stage())&&CorrectedNineTalentBudget.GEOMETRY.equals(b.geometry())&&CorrectedNineTalentBudget.PACKSET.equals(b.packset())&&b.owner().equals(p.method_5667())&&b.role()>=1&&b.role()<=6&&b.level()>=3&&b.level()<=10&&b.points()==b.level()-1&&b.talents().equals(List.of(0,0,0,0));
 }
 private Claim expected(FiftyHuntXpPersistentProfile b,CorrectedNineTalentBudget.Mark m,class_3222 p,long now,Claim supplied){
  if(!base(b,p)||supplied==null||!fresh(supplied.observed(),now))return null;
  String prof=CorrectedNineTalentBudget.profileSha(b);long rev=0;String mark="none",file="none",receipt="none";
  if(m!=null){if(!CorrectedNineTalentBudget.valid(m)||!m.scope().owner().equals(b.owner())||!m.scope().world().equals(b.world())||!m.scope().deployment().equals(b.deployment())||m.choice().role()!=b.role()||m.choice().profileRevision()>b.revision()||m.choice().xp()>b.xp()||m.choice().tick()>now||!CorrectedNineTalentBudget.vector(m.choice().after(),b.level())||!CorrectedNineTalentBudget.hash(supplied.nativeFileSha())||!CorrectedNineTalentBudget.hash(supplied.commonReceiptSha()))return null;
   rev=m.choice().revision();mark=CorrectedNineTalentBudget.sha(CorrectedNineTalentBudget.wire(m,null));file=supplied.nativeFileSha();receipt=supplied.commonReceiptSha();}
  return new Claim(b.owner(),p.method_45163().comp_1085(),b.world(),b.deployment(),b.stage(),b.geometry(),b.packset(),prof,b.revision(),b.role(),b.level(),supplied.observed(),mark,rev,file,receipt);
 }
 public static final class Verified{
  private final CorrectedNineTalentCombatProof owner;private final class_3218 w;private final class_3222 p;private final long tick;private final Object session;private final Claim proof;private final List<Integer> choices;
  private Verified(CorrectedNineTalentCombatProof owner,class_3218 w,class_3222 p,long t,Claim c,List<Integer> v){this.owner=owner;this.w=w;this.p=p;tick=t;session=p.method_45163();proof=c;choices=List.copyOf(v);}
  public int role(){return proof.role();}public int level(){return proof.level();}public long revision(){return proof.talentRevision();}
  public List<Integer> choices(){return choices;}public int choice(int lv){return lv>=2&&lv<=10?choices.get(lv-2):0;}
  public boolean current(class_3218 w,class_3222 p,long tick){if(this.w!=w||this.p!=p||this.tick!=tick||!actual(w,p,tick)||session!=p.method_45163())return false;var x=owner.exact(w,p,tick);return x!=null&&proof.equals(x.proof)&&choices.equals(x.choices);}
  public boolean sameProfile(String sha,long revision){return proof.profileSha().equals(sha)&&proof.profileRevision()==revision;}
 }
 public Verified exact(class_3218 w,class_3222 p,long now){
  if(host==null||!actual(w,p,now)||!host.historicalTalentAttachmentAbsent(w,p))return null;
  try{
   var a=(AttachmentTarget)p;var b=a.getAttached(profile);var m=a.getAttached(talent);var signed=host.current(w,p,b,m,now);if(signed==null)return null;
   var expected=expected(b,m,p,now,signed.claim());if(!verify(signed,expected,key))return null;
   var again=host.current(w,p,a.getAttached(profile),a.getAttached(talent),now);
   if(!Objects.equals(b,a.getAttached(profile))||!Objects.equals(m,a.getAttached(talent))||!host.historicalTalentAttachmentAbsent(w,p)||!verify(again,expected,key)||!actual(w,p,now))return null;
   return new Verified(this,w,p,now,expected,m==null?CorrectedNineTalentBudget.EMPTY:m.choice().after());
  }catch(RuntimeException|LinkageError e){return null;}
 }
}
