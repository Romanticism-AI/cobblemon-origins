package origins.partybond.root;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
/** Candidate MMO combat-resource math and immutable native-free signed frames. */
final class CombatResourceModel{
 static final int CAP=100,TIMEOUT=40;
 enum Pool{STAMINA,MANA} enum Result{READY,INSUFFICIENT,REFUSED} enum Terminal{HELD,SPENT,REFUNDED}
 static Pool pool(int role){return role<1||role>6?null:role==4||role==5?Pool.MANA:Pool.STAMINA;}
 static int regenPeriod(int role){return pool(role)==Pool.MANA?5:4;}
 static int regen(int role,int points,long anchor,long tick){return pool(role)==null||points<0||points>CAP||anchor<0||tick<anchor?-1:(int)Math.min(CAP,(long)points+Math.min(CAP,(tick-anchor)/regenPeriod(role)));}
 static int bondCost(int role,int windup){if(pool(role)==null||windup<0||windup>40)return 0;return (windup<=3?7:windup<=6?11:windup<=9?15:20)+(pool(role)==Pool.MANA?2:0);}
 static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}static boolean hash(String x){return x!=null&&x.matches("[a-f0-9]{64}")&&!x.equals("0".repeat(64));}
 static String sha(String x){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(x.getBytes(StandardCharsets.US_ASCII)));}catch(Exception e){throw new IllegalStateException(e);}}
 static boolean validKey(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 static byte[] sign(SecretKey k,String domain,String wire){if(!validKey(k))throw new IllegalArgumentException("resource signature key");try{var m=Mac.getInstance("HmacSHA256");m.init(k);m.update(("origins/woodland/resource/1/"+domain+"\0").getBytes(StandardCharsets.US_ASCII));return m.doFinal(wire.getBytes(StandardCharsets.US_ASCII));}catch(Exception e){throw new IllegalStateException(e);}}
 static boolean verify(SecretKey k,String d,String w,byte[] tag){return tag!=null&&tag.length==32&&MessageDigest.isEqual(sign(k,d,w),tag);}
 record Subject(UUID world,UUID deployment,UUID owner,UUID session,String profileSha,long profileRevision,long talentRevision,int role,long tick){
  boolean valid(){return id(world)&&id(deployment)&&id(owner)&&id(session)&&hash(profileSha)&&profileRevision>=1&&talentRevision>=0&&pool(role)!=null&&tick>=0;}
  String wire(){return world+"|"+deployment+"|"+owner+"|"+session+"|"+profileSha+"|"+profileRevision+"|"+talentRevision+"|"+role+"|"+tick;}
  boolean sameLoadout(Subject b){return b!=null&&world.equals(b.world)&&deployment.equals(b.deployment)&&owner.equals(b.owner)&&session.equals(b.session)&&profileSha.equals(b.profileSha)&&profileRevision==b.profileRevision&&talentRevision==b.talentRevision&&role==b.role;}}
 record Intent(Subject subject,UUID event,String action,int cost,long expires,byte[] tag){Intent{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}
  boolean valid(){return subject!=null&&subject.valid()&&id(event)&&action!=null&&action.matches("[A-Z0-9_]{1,64}")&&cost>=1&&cost<=CAP&&subject.tick<=Long.MAX_VALUE-TIMEOUT&&expires==subject.tick+TIMEOUT;}
  String wire(){return subject.wire()+"|"+event+"|"+action+"|"+cost+"|"+expires;}}
 record Row(UUID owner,int role,int points,long anchor,long revision){boolean valid(){return id(owner)&&pool(role)!=null&&points>=0&&points<=CAP&&anchor>=0&&revision>=1;}String wire(){return owner+"|"+role+"|"+points+"|"+anchor+"|"+revision;}}
 record Held(UUID event,UUID owner,int role,int cost,long accepted,long revision,String requestSha){boolean valid(){return id(event)&&id(owner)&&pool(role)!=null&&cost>=1&&cost<=CAP&&accepted>=0&&revision>=1&&hash(requestSha);}String wire(){return event+"|"+owner+"|"+role+"|"+cost+"|"+accepted+"|"+revision+"|"+requestSha;}}
 record Reply(Intent intent,Result result,Held held,Row row,byte[] tag){Reply{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}String wire(){return intent.wire()+"|"+result+"|"+(held==null?"-":held.wire())+"|"+(row==null?"-":row.wire());}}
 record Ack(Reply reply,boolean untouched,long saved,byte[] tag){Ack{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}String wire(){return reply.wire()+"|"+untouched+"|"+saved;}}
 record Snapshot(Row row,byte[] tag){Snapshot{tag=tag.clone();}public byte[] tag(){return tag.clone();}}
 record View(Pool pool,int points,int max,long observed,long revision,UUID owner,byte[] tag){View{tag=tag.clone();}public byte[] tag(){return tag.clone();}}
}
