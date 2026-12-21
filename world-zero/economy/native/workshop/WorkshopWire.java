package origins.workshop;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
/** Canonical detached private wire, no transport or authorization. */
final class WorkshopWire{
 static final int MAX_BYTES=32768;
 static final String DOMAIN="origins/workshop-native-cas/1\n",PLAN="origins/workshop-native-plan/1",PROOF="origins/workshop-native-proof/1";
 record Envelope(long tick,UUID previous,WorkshopProgress beforeProgress,WorkshopProgress afterProgress,WorkshopNativeProjection.Plan plan){}
 static final Map<String,String> SELECTORS=Map.ofEntries(
        Map.entry("blackglass_copper:1","d5dffbb3c03d79c63468d87317839d5a6df5d62cf53107895aef880de6615cbb"),
        Map.entry("blackglass_copper:2","2dc2813e3962dee7568de0ef283762949d1e78edcb014d2bc415a4be7ac7f51f"),
        Map.entry("blackglass_copper:3","8a164d8998abdb3952de7b442b54975797b3116edac50abebac2619980264dc9"),
        Map.entry("blackglass_rivet:1","5dc79bfc214ac1b4ac9dd7f6ec9570ebac85b66295b05c9357c6f8b5b6af126b"),
        Map.entry("blackglass_rivet:2","aafb2b77796fb29ec0b906bb654961dd0943d5954e901c1e3f90343eaeb2cb88"),
        Map.entry("blackglass_rivet:3","c2f0f448df78b2eaa91e67c4fad588bc59f0c3d58ebb3b40bdec2717fb3ef55d"),
        Map.entry("cistern_fitting:1","35be66754a72e45e9ca642e7a6cafc68d36f84de5d21fdeca998a07577045913"),
        Map.entry("cistern_fitting:2","02b435624790c0281632e577e39d8f8028b41138c6e8f258d1429c43b218b3ff"),
        Map.entry("cistern_fitting:3","a33f7bec534a918034b3ba2a63a0af396e5c65134f2d3f53e17d31d976692f10"),
        Map.entry("frostiron_brace:1","acfb76f61461c9d6be9951494921162fbae038b41dbf36e39bc738e3385087f7"),
        Map.entry("frostiron_brace:2","4811ac10a22362c637205ae5369e560f5e411a02cda3074b727d6956f5455d84"),
        Map.entry("frostiron_brace:3","950ba9f1d035682a43ba5cba14399c62a22f570a4c6f9416513cd4b22277210f"),
        Map.entry("frostiron_ingot:1","b5078652972598a82b9247ff91986ee110d56845191c968c1ab5163326aa08ad"),
        Map.entry("frostiron_ingot:2","2f687fcc05d46f12dd6d809229a72c53fb760a448226809cd854c13d8be0c37a"),
        Map.entry("frostiron_ingot:3","fb7ae75f7882d3a57f7a41c0d5cf5377018e0dda3687e843beff0dfa757d8bf6"),
        Map.entry("frostpine_timber:1","4414afe3c738f51ec1ee8fa5bbb4fe3c88e793a07c141e70102ddc7ea15583a8"),
        Map.entry("frostpine_timber:2","238aa50a6cffd4897b903e20fa81f81a2798abfafa571fd65109dd916a74c5a3"),
        Map.entry("frostpine_timber:3","8edfd824bbc185acc233af97faa5c61d9172166ebd755cd66447ffc00ec73106"),
        Map.entry("reedlock_poultice:1","28174aab0ac251125df9dba32e34d74459d92724b07d696b1a4c4a5e8b2d363c"),
        Map.entry("reedlock_poultice:2","ea872e34071d0dcdbc9703a23f6cd08780096da3242b0a8259272e6fa011a832"),
        Map.entry("reedlock_poultice:3","76a50d0d46d56b60207fad370f0e95170948d580ba4cadffbcea9dd8ef4a8e9d"),
        Map.entry("stormfern_fiber:1","af800db5203ee60c5e900c1c47eebaf716fdce0ea97d9a68c07db5622abdc768"),
        Map.entry("stormfern_fiber:2","dfdf12d6899c900de322dc5bb7065b43bb5d4c1faf716174236c61d07919b27d"),
        Map.entry("stormfern_fiber:3","6739ec024bff0051d14af6abbd3cec1ed534475694c8725d4262a35d0433b7a0"),
        Map.entry("stormfern_wrap:1","c405a25545d160999c0ef8153ce9a729e5d78ab3cd4308d6b6ec10c6135d09f5"),
        Map.entry("stormfern_wrap:2","ac2ba33b12ac61e8df376ea677a7631d7439e140cc945b7de05fc4b88fd14fe6"),
        Map.entry("stormfern_wrap:3","d436cfa0580cc78ea424bdddb26562abdf106f09d84c49844ae0f7d72c51809a")
 );
 static String sha(String text){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest((DOMAIN+text).getBytes(StandardCharsets.US_ASCII)));}catch(Exception e){throw new IllegalStateException(e);}}
 static String quoted(String s){return s==null?"null":"\""+s+"\"";}
 static String json(List<Integer> n){return n.toString().replace(" ","");}
 static String json(WorkshopProgress p){return "{\"first_paid\":"+json(p.firstPaid())+",\"practice\":"+json(p.practice())+",\"rank\":"+json(p.rank())+",\"xp\":"+json(p.xp())+"}";}
 static String json(WorkshopNativeProjection.Cell c){if(c==null)return "null";String selector=c.key()==null?null:SELECTORS.get(c.key()+":"+c.grade());return "{\"count\":"+c.count()+",\"grade\":"+(c.grade()==null?"null":c.grade())+",\"key\":"+quoted(c.key())+",\"native_unit_sha\":"+quoted(c.digest())+",\"selector_sha\":"+quoted(selector)+"}";}
 static String snapshot(UUID owner,UUID world,UUID session,long rev,UUID previous,int slot,List<WorkshopNativeProjection.Cell> cells,WorkshopProgress progress){
  return sha("{\"cells\":["+String.join(",",cells.stream().map(WorkshopWire::json).toList())+"],\"last_nonce\":"+quoted(previous==null?null:previous.toString())+",\"owner\":"+quoted(owner.toString())+",\"progress\":"+json(progress)+",\"revision\":"+rev+",\"selected\":"+slot+",\"session\":"+quoted(session.toString())+",\"world\":"+quoted(world.toString())+"}");
 }
 static UUID uuid(String s){var id=UUID.fromString(s);if(!id.toString().equals(s)||!WorkshopNativeProjection.uuid(id))throw new IllegalArgumentException("uuid");return id;}
 static long number(String s,long low,long high){long n=Long.parseLong(s);if(n<low||n>high||!Long.toString(n).equals(s))throw new IllegalArgumentException("number");return n;}
 static String[] fields(String s){return s.split("\t",-1);}
 static List<Integer> ints(String raw){if(raw.equals("-"))return List.of();return Arrays.stream(raw.split(",",-1)).map(s->(int)number(s,0,Integer.MAX_VALUE-1)).toList();}
 static WorkshopProgress progress(String row,String prefix){
  String[] f=fields(row);if(f.length!=5||!f[0].equals(prefix))throw new IllegalArgumentException("progress");var p=new WorkshopProgress(ints(f[1]),ints(f[2]),ints(f[3]),ints(f[4]));if(!p.valid())throw new IllegalArgumentException("progress");return p;
 }
 static WorkshopNativeProjection.Cell cell(String row,String prefix,int i){
  String[] f=fields(row);if(f.length<3||!f[0].equals(prefix)||number(f[1],0,40)!=i)throw new IllegalArgumentException("cell");
  if(f.length==3&&f[2].equals("-"))return null;
  if(f.length!=7||!WorkshopNativeProjection.hash(f[2]))throw new IllegalArgumentException("cell");
  int count=(int)number(f[3],1,64);String key=f[4].equals("-")?null:f[4];Integer grade=f[5].equals("-")?null:(int)number(f[5],1,3);
  if(key==null){if(grade!=null||!f[6].equals("-"))throw new IllegalArgumentException("unknown cell");}
  else if(grade==null||!f[6].equals(SELECTORS.get(key+":"+grade)))throw new IllegalArgumentException("selector");
  if(key!=null&&WorkshopNativeProjection.OUTPUT.containsKey(key)&&!f[2].equals(WorkshopNativeProjection.digest(WorkshopNativeProjection.outputText(key,grade))))throw new IllegalArgumentException("craft fingerprint");
  if("frostiron_ingot".equals(key)&&!f[2].equals(WorkshopNativeProjection.digest(WorkshopNativeProjection.commercialIngot(grade))))throw new IllegalArgumentException("commercial fingerprint");
  return new WorkshopNativeProjection.Cell(f[2],count,key,grade);
 }
 static boolean transition(WorkshopNativeProjection.Plan p,WorkshopProgress before,WorkshopProgress after){
  int[] terms=switch(p.recipe()){case "frostiron_brace"->new int[]{0,0,10,10};case "stormfern_wrap"->new int[]{1,0,20,8};case "reedlock_poultice"->new int[]{1,2,30,12};case "blackglass_rivet"->new int[]{2,1,40,8};case "cistern_fitting"->new int[]{2,0,50,12};default->null;};
  if(terms==null)return false;int realm=terms[0],prof=terms[1],code=terms[2],base=terms[3],practice=realm*3+prof;if(before.practice().get(practice)<(p.grade()==3?3:p.grade()==2?1:0))return false;
  var rank=new ArrayList<>(before.rank());rank.set(realm,rank.get(realm)+1);var xp=new ArrayList<>(before.xp());xp.set(prof,Math.min(576,xp.get(prof)+base+2*(p.grade()-1)+(before.firstPaid().contains(code)?0:base)));
  var practiceList=new ArrayList<>(before.practice());practiceList.set(practice,practiceList.get(practice)+1);var first=new TreeSet<>(before.firstPaid());first.add(code);
  if(!after.equals(new WorkshopProgress(rank,practiceList,xp,List.copyOf(first))))return false;
  int free=-1;for(int i=0;i<36;i++)if(p.before().get(i)==null){free=i;break;}if(free!=p.outputSlot())return false;
  var slots=new ArrayList<>(p.before());for(var d:p.debits()){var c=slots.get(d.slot());if(c==null||c.count()<d.count())return false;slots.set(d.slot(),c.count()==d.count()?null:new WorkshopNativeProjection.Cell(c.digest(),c.count()-d.count(),c.key(),c.grade()));}
  slots.set(free,new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(WorkshopNativeProjection.outputText(p.recipe(),p.grade())),1,p.recipe(),p.grade()));
  return slots.equals(p.after());
 }
 static String csv(List<Integer> v){return v.isEmpty()?"-":String.join(",",v.stream().map(String::valueOf).toList());}
 static String line(String... f){return String.join("\t",f);}
 static byte[] encodeProof(Envelope e,WorkshopFabricReceipt.DurableProof nativeProof){
  if(e==null||nativeProof==null||!WorkshopNativeProjection.hash(nativeProof.fileSha())||!Objects.equals(WorkshopFabricReceipt.mark(e.plan(),e.afterProgress()),nativeProof.mark()))return null;
  var p=e.plan();var progress=e.afterProgress();var rows=new ArrayList<String>();rows.add(line(PROOF,p.nonce().toString(),p.owner().toString(),p.world().toString(),p.session().toString(),Long.toString(p.revision()+1),Integer.toString(p.selected()),p.beforeSha(),p.afterSha(),p.stage(),"same-file-forced",nativeProof.fileSha()));rows.add(line("PA",csv(progress.rank()),csv(progress.practice()),csv(progress.xp()),csv(progress.firstPaid())));
  for(int i=0;i<41;i++){var c=p.after().get(i);if(c==null)rows.add(line("A",Integer.toString(i),"-"));else rows.add(line("A",Integer.toString(i),c.digest(),Integer.toString(c.count()),c.key()==null?"-":c.key(),c.grade()==null?"-":c.grade().toString(),c.key()==null?"-":SELECTORS.get(c.key()+":"+c.grade())));}
  byte[] raw=(String.join("\n",rows)+"\n").getBytes(StandardCharsets.US_ASCII);return raw.length<=MAX_BYTES?raw:null;
 }
 static Envelope parse(byte[] raw){
  try{
   if(raw==null||raw.length<1||raw.length>MAX_BYTES)return null;for(byte b:raw)if(b<0||b==13||b<32&&b!=9&&b!=10)return null;
   String[] rows=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);if(rows.length<87||rows.length>90||!rows[rows.length-1].isEmpty())return null;
   String[] h=fields(rows[0]);if(h.length!=15||!h[0].equals(PLAN))return null;UUID nonce=uuid(h[1]),owner=uuid(h[2]),world=uuid(h[3]),session=uuid(h[4]);long tick=number(h[5],0,Long.MAX_VALUE-40),revision=number(h[6],0,Long.MAX_VALUE-1);UUID previous=h[7].equals("-")?null:uuid(h[7]);if((revision==0)!=(previous==null)||nonce.equals(previous))return null;
   int selected=(int)number(h[8],0,8),q=(int)number(h[10],1,3),output=(int)number(h[13],0,35);String recipe=h[9],stage=h[14];if(!Set.of(WorkshopNativeProjection.LEGACY_STAGE,WorkshopNativeProjection.PHYSICAL_STAGE).contains(stage))return null;
   if(!WorkshopNativeProjection.RECIPES.containsKey(recipe)||!WorkshopNativeProjection.hash(h[11])||!WorkshopNativeProjection.hash(h[12]))return null;
   var pb=progress(rows[1],"PB");var pa=progress(rows[2],"PA");var before=new ArrayList<WorkshopNativeProjection.Cell>();var after=new ArrayList<WorkshopNativeProjection.Cell>();
   for(int i=0;i<41;i++){before.add(cell(rows[3+i],"B",i));after.add(cell(rows[44+i],"A",i));}
   if(!h[11].equals(snapshot(owner,world,session,revision,previous,selected,before,pb))||!h[12].equals(snapshot(owner,world,session,revision+1,nonce,selected,after,pa)))return null;
   var debits=new ArrayList<WorkshopNativeProjection.Debit>();
   for(int i=85;i<rows.length-1;i++){String[] f=fields(rows[i]);if(f.length!=5||!f[0].equals("D"))return null;debits.add(new WorkshopNativeProjection.Debit((int)number(f[1],0,40),f[2],(int)number(f[3],1,3),(int)number(f[4],1,64)));}
   if(!debits.equals(WorkshopNativeProjection.orderedDebits(WorkshopNativeProjection.RECIPES.get(recipe),before,q)))return null;
   var p=new WorkshopNativeProjection.Plan(nonce,owner,world,session,revision,selected,recipe,q,h[11],h[12],pb.digest(),pa.digest(),before,after,debits,output,stage);
   return transition(p,pb,pa)?new Envelope(tick,previous,pb,pa,p):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
}
