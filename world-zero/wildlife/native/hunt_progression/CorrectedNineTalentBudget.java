package origins.huntxp;

import com.google.gson.Gson;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
/** Exact development nine-point budget, separate from legacy four-choice writer.
 * No class effect activation. Native life and original earned source are separate. */
final class CorrectedNineTalentBudget {
 static final String ID="origins:corrected_woodland_nine_talents_v1",TREE="7bdcce84fcd81486aadced97f711a2b1f472a6150ae1f6220e63968cb778e187";
 static final String STAGE="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",GEOMETRY="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
 static final int[] XP={0,1,3,6,10,15,21,28,36,45};
 static final List<Integer> EMPTY=Collections.nCopies(9,0);
 static final Map<Integer,Integer> PRE=Map.of(3,2,5,4,6,5,8,7,9,8);
 static final List<String> ROLES=List.of("Warrior","Rogue","Hunter","Mage","Priest","Guardian");
 static String sha(byte[] raw){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}catch(Exception e){throw new IllegalStateException(e);}}
 static boolean uuid(UUID u){return u!=null&&(u.getLeastSignificantBits()!=0||u.getMostSignificantBits()!=0);}
 static boolean hash(String x){return x!=null&&x.matches("[a-f0-9]{64}")&&!x.equals("0".repeat(64));}
 static int lvl(int xp){if(xp<0||xp>45)return -1;int l=1;while(l<10&&xp>=XP[l])l++;return l;}
 static final class Book{
  private final Set<Integer> choices;
  Book(byte[] raw){
   if(raw==null||!TREE.equals(sha(raw)))throw new IllegalArgumentException("wrong exact talent tree");
   var tree=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonArray();var out=new HashSet<Integer>();
   if(tree.size()!=6)throw new IllegalArgumentException("roles");
   for(int i=0;i<6;i++){var r=tree.get(i).getAsJsonObject();if(!ROLES.get(i).equals(r.get("role").getAsString()))throw new IllegalArgumentException("role order");
    var nodes=r.getAsJsonArray("nodes");if(nodes.size()!=9)throw new IllegalArgumentException("nodes");
    for(int j=0;j<9;j++){var n=nodes.get(j).getAsJsonObject();int level=j+2;var pre=n.get("requires");var options=n.getAsJsonArray("options");
     if(n.get("level").getAsInt()!=level||!Objects.equals(pre.isJsonNull()?null:pre.getAsInt(),PRE.get(level))||options.size()!=2)throw new IllegalArgumentException("exact node structure");
     for(int b=1;b<=2;b++)if(!out.add((i+1)*100+level*2+b-1))throw new IllegalArgumentException("choice alias");
    }
   }choices=Set.copyOf(out);
  }
  boolean accepts(int role,int node,int branch){return role>=1&&role<=6&&node>=2&&node<=10&&branch>=1&&branch<=2&&choices.contains(role*100+node*2+branch-1);}
 }
 record Scope(UUID owner,UUID world,UUID deployment,UUID session,UUID nonce,String stage,String geometry,String packset,String tree){}
 record Choice(int role,int xp,int level,long profileRevision,String profileSha,long revision,long tick,int node,int branch,List<Integer> before,List<Integer> after){
  Choice{before=List.copyOf(before);after=List.copyOf(after);}
 }
 record Mark(Scope scope,Choice choice){}
 static boolean vector(List<Integer> v,int level){
  if(v==null||v.size()!=9||level<1||level>10)return false;
  for(int i=0;i<v.size();i++){Integer b=v.get(i);int lv=i+2;if(b==null||b<0||b>2||b!=0&&(lv>level||PRE.containsKey(lv)&&v.get(PRE.get(lv)-2)==0))return false;}
  return v.stream().filter(i->i!=0).count()<=level-1;
 }
 static int remaining(List<Integer> v,int level){return vector(v,level)?level-1-(int)v.stream().filter(n->n!=0).count():-1;}
 static boolean valid(Mark m){
  if(m==null||m.scope==null||m.choice==null)return false;var s=m.scope;var c=m.choice;
  var ids=Arrays.asList(s.owner,s.world,s.deployment,s.session,s.nonce);
  if(!ids.stream().allMatch(CorrectedNineTalentBudget::uuid)||new HashSet<>(ids).size()!=5||!STAGE.equals(s.stage)||!GEOMETRY.equals(s.geometry)||!PACKSET.equals(s.packset)||!TREE.equals(s.tree)||
   c.role<1||c.role>6||c.xp<3||c.level!=lvl(c.xp)||c.profileRevision<1||!hash(c.profileSha)||c.revision<1||c.tick<0||c.node<2||c.node>c.level||c.branch<1||c.branch>2||remaining(c.before,c.level)<1||
   !vector(c.after,c.level)||c.before.get(c.node-2)!=0||c.after.get(c.node-2)!=c.branch)return false;
  if(PRE.containsKey(c.node)&&c.before.get(PRE.get(c.node)-2)==0)return false;
  for(int i=0;i<9;i++)if(i!=c.node-2&&!c.before.get(i).equals(c.after.get(i)))return false;
  return remaining(c.after,c.level)==remaining(c.before,c.level)-1;
 }
 static boolean previous(Mark old,Mark next){
  if(!valid(next))return false;var a=next.scope;var y=next.choice;
  if(old==null)return y.revision==1&&y.before.equals(EMPTY);
  if(!valid(old))return false;var b=old.scope;var x=old.choice;
  return a.owner.equals(b.owner)&&a.world.equals(b.world)&&a.deployment.equals(b.deployment)&&!a.nonce.equals(b.nonce)&&x.role==y.role&&x.revision<Long.MAX_VALUE&&x.revision+1==y.revision&&
   x.tick<=y.tick&&x.profileRevision<=y.profileRevision&&x.xp<=y.xp&&x.after.equals(y.before)&&(x.profileRevision!=y.profileRevision||x.profileSha.equals(y.profileSha));
 }
 static String hex(UUID u){return u.toString().replace("-","");}
 static String profileSha(FiftyHuntXpPersistentProfile p){
  if(p==null||!p.valid())return null;
  var v=new TreeMap<String,Object>();v.put("deployment",hex(p.deployment()));v.put("world",hex(p.world()));v.put("archive",p.geometry());v.put("policy",p.policy());v.put("stage",p.stage());v.put("packset",p.packset());
  v.put("owner",hex(p.owner()));v.put("session",hex(p.session()));v.put("claim",p.claim());v.put("terminal",p.terminal());v.put("slot",p.slot());v.put("generation",p.generation());v.put("realm",p.realm());v.put("role",p.role());v.put("xp",p.xp());v.put("level",p.level());v.put("points",p.points());v.put("talents",p.talents());v.put("milestones",p.milestones());v.put("revision",p.revision());v.put("previousXp",p.previousXp());v.put("previousLevel",p.previousLevel());v.put("previousPoints",p.previousPoints());v.put("outcome",p.outcome());
  return sha(new Gson().toJson(v).getBytes(StandardCharsets.US_ASCII));
 }
 /** Exact independent native base profile; cannot spend legacy budget in parallel. */
 static boolean base(Mark m,FiftyHuntXpPersistentProfile p,String exactNativeProfileSha,boolean legacyWriterExplicitlyOff,Book book){
  if(!valid(m)||p==null||!p.valid()||book==null||!legacyWriterExplicitlyOff)return false;var s=m.scope;var c=m.choice;
  return p.selected()&&STAGE.equals(p.stage())&&GEOMETRY.equals(p.geometry())&&PACKSET.equals(p.packset())&&p.owner().equals(s.owner)&&p.world().equals(s.world)&&p.deployment().equals(s.deployment)&&p.role()==c.role&&p.xp()==c.xp&&p.level()==c.level&&p.revision()==c.profileRevision&&
   p.points()==p.level()-1&&p.talents().equals(List.of(0,0,0,0))&&c.profileSha.equals(exactNativeProfileSha)&&c.profileSha.equals(profileSha(p))&&book.accepts(c.role,c.node,c.branch);
 }
 private static final Codec<UUID> U=Codec.STRING.comapFlatMap(x->{try{var u=UUID.fromString(x);return uuid(u)&&u.toString().equals(x)?DataResult.success(u):DataResult.error(()->"UUID");}catch(Exception e){return DataResult.error(()->"UUID");}},UUID::toString);
 static final Codec<Scope> SC=RecordCodecBuilder.create(x->x.group(U.fieldOf("owner").forGetter(Scope::owner),U.fieldOf("world").forGetter(Scope::world),U.fieldOf("deployment").forGetter(Scope::deployment),U.fieldOf("session").forGetter(Scope::session),U.fieldOf("nonce").forGetter(Scope::nonce),Codec.STRING.fieldOf("stage").forGetter(Scope::stage),Codec.STRING.fieldOf("geometry").forGetter(Scope::geometry),Codec.STRING.fieldOf("packset").forGetter(Scope::packset),Codec.STRING.fieldOf("tree").forGetter(Scope::tree)).apply(x,Scope::new));
 static final Codec<Choice> CH=RecordCodecBuilder.create(x->x.group(Codec.INT.fieldOf("role").forGetter(Choice::role),Codec.INT.fieldOf("xp").forGetter(Choice::xp),Codec.INT.fieldOf("level").forGetter(Choice::level),Codec.LONG.fieldOf("profile_revision").forGetter(Choice::profileRevision),Codec.STRING.fieldOf("profile_sha").forGetter(Choice::profileSha),Codec.LONG.fieldOf("revision").forGetter(Choice::revision),Codec.LONG.fieldOf("tick").forGetter(Choice::tick),Codec.INT.fieldOf("node").forGetter(Choice::node),Codec.INT.fieldOf("branch").forGetter(Choice::branch),Codec.INT.listOf().fieldOf("before").forGetter(Choice::before),Codec.INT.listOf().fieldOf("after").forGetter(Choice::after)).apply(x,Choice::new));
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(SC.fieldOf("scope").forGetter(Mark::scope),CH.fieldOf("choice").forGetter(Mark::choice)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid nine-talent budget"));
 static byte[] wire(Mark m,String nativeFile){if(nativeFile!=null)throw new IllegalArgumentException("actual native commit clock required");return wire(m,null,-1);}
 static byte[] wire(Mark m,String nativeFile,long committedTick){
  if(!valid(m)||nativeFile==null&&committedTick!=-1||nativeFile!=null&&(!hash(nativeFile)||committedTick<m.choice.tick||committedTick-m.choice.tick>40))throw new IllegalArgumentException("invalid talent receipt");
  var s=m.scope;var c=m.choice;var v=new TreeMap<String,Object>();
  v.put("schema","origins/corrected-woodland-nine-talent/1");v.put("owner",s.owner.toString());v.put("world",s.world.toString());v.put("deployment",s.deployment.toString());v.put("session",s.session.toString());v.put("nonce",s.nonce.toString());v.put("stage",s.stage);v.put("geometry",s.geometry);v.put("packset",s.packset);v.put("tree",s.tree);
  v.put("role",c.role);v.put("xp",c.xp);v.put("level",c.level);v.put("profileRevision",c.profileRevision);v.put("profileSha",c.profileSha);v.put("revision",c.revision);v.put("tick",c.tick);v.put("node",c.node);v.put("branch",c.branch);v.put("before",c.before);v.put("after",c.after);
  if(nativeFile!=null){v.put("nativeFileSha",nativeFile);v.put("committedTick",committedTick);}return new Gson().toJson(v).getBytes(StandardCharsets.US_ASCII);
 }
 private CorrectedNineTalentBudget(){}
}
