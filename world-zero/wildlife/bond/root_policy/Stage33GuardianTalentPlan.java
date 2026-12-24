package origins.partybond.root;
import java.io.IOException;
import java.security.MessageDigest;
import java.util.*;
import origins.huntxp.Stage33ClassProfileView;
/** Exact corrected Woodland Guardian talent projection: strongest per effect category, independent of old score. */
final class Stage33GuardianTalentPlan{
 static final String PIN="7bdcce84fcd81486aadced97f711a2b1f472a6150ae1f6220e63968cb778e187";
 enum Effect{FIRST_BPS,GUARD_TICKS,RECOVERY_TICKS,LEASE_TICKS}
 record Node(int level,int branch,NativeStage33GuardianAction.Skill skill,Effect effect,int magnitude){}
 private static final List<Node> NODES=List.of(
 n(2,1,"BRACE","FIRST_BPS",300),n(2,2,"CHALLENGE","LEASE_TICKS",8),n(3,1,"LINK","GUARD_TICKS",8),n(3,2,"LINK","RECOVERY_TICKS",2),
 n(4,1,"BRACE","GUARD_TICKS",8),n(4,2,"CHALLENGE","RECOVERY_TICKS",3),n(5,1,"LINK","FIRST_BPS",400),n(5,2,"CHALLENGE","LEASE_TICKS",8),
 n(6,1,"LINE","FIRST_BPS",500),n(6,2,"LINE","GUARD_TICKS",8),n(7,1,"LINE","RECOVERY_TICKS",2),n(7,2,"BRACE","FIRST_BPS",400),
 n(8,1,"LINK","GUARD_TICKS",8),n(8,2,"LINE","GUARD_TICKS",6),n(9,1,"SHELTER","FIRST_BPS",300),n(9,2,"SHELTER","GUARD_TICKS",8),
 n(10,1,"BRACE","FIRST_BPS",500),n(10,2,"SHELTER","FIRST_BPS",500));
 private static Node n(int level,int branch,String skill,String effect,int magnitude){return new Node(level,branch,NativeStage33GuardianAction.Skill.valueOf(skill),Effect.valueOf(effect),magnitude);}
 record Plan(int first,int guard,int recovery,int lease){boolean valid(){return first>=0&&first<=500&&first%100==0&&guard>=0&&guard<=8&&recovery>=0&&recovery<=3&&lease>=0&&lease<=8;}}
 static Plan base(){return new Plan(0,0,0,0);}
 static void requireTree(byte[] exact)throws IOException{try{if(exact==null||!PIN.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(exact))))throw new IOException("wrong corrected Woodland Guardian talent tree");}catch(java.security.NoSuchAlgorithmException ex){throw new IOException(ex);}}
 static Plan plan(Stage33ClassProfileView p,NativeStage33GuardianAction.Skill skill){return p!=null&&p.correctedSelected()&&!p.retainedOnly()&&p.role()==6?project(p.level(),p.choices(),skill):null;}
 static Plan project(int level,List<Integer> choices,NativeStage33GuardianAction.Skill skill){
  if(level<1||level>10||choices==null||choices.size()!=9||skill==null)return null;
  var out=new EnumMap<Effect,Integer>(Effect.class);for(int i=0;i<9;i++){Integer b=choices.get(i);if(b==null||b<0||b>2||i+2>level&&b!=0)return null;if(b==0)continue;int lv=i+2;
   if((lv==3||lv==5||lv==6||lv==8||lv==9)&&choices.get(i-1)==0)return null;
   var node=NODES.get(i*2+b-1);if(node.level!=lv||node.branch!=b)return null;if(node.skill==skill)out.merge(node.effect,node.magnitude,Math::max);}
  var p=new Plan(out.getOrDefault(Effect.FIRST_BPS,0),out.getOrDefault(Effect.GUARD_TICKS,0),out.getOrDefault(Effect.RECOVERY_TICKS,0),out.getOrDefault(Effect.LEASE_TICKS,0));return p.valid()?p:null;
 }
}
