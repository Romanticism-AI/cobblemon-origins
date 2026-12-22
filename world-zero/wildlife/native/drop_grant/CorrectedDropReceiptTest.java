package origins.wilddrops;
import java.nio.file.*;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.*;
final class CorrectedDropReceiptTest{
 static int n;static void need(boolean b){n++;if(!b)throw new AssertionError("corrected DROP "+n);}static UUID u(int n){return new UUID(0,n);}
 static class_2487 saved(CorrectedDropReceipt.Mark m,class_1799[] after,class_7225.class_7874 reg){
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",m.scope().owner());root.method_10569("SelectedItemSlot",m.detail().selected());var inv=new class_2499();for(int i=0;i<41;i++)if(!after[i].method_7960()){var row=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),after[i]).getOrThrow();row.method_10567("Slot",(byte)(i<36?i:i<40?i+64:150));inv.add(row);}root.method_10566("Inventory",inv);
  var att=new class_2487();att.method_10566(CorrectedDropReceipt.ID,CorrectedDropReceipt.CODEC.encodeStart(reg.method_57093(class_2509.field_11560),m).getOrThrow());root.method_10566("fabric:attachments",att);return root;
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var index=new CorrectedDropBook(Files.readAllBytes(Path.of(args[0])));need(index.identities().size()==153);
  for(var item:index.identities()){var s=index.decode(item,reg);need(!s.method_7960()&&s.method_7947()==1&&s.method_7914()==64);var rt=class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),s).getOrThrow()).getOrThrow();need(class_1799.method_7973(s,rt));}
  var type=AttachmentRegistry.<CorrectedDropReceipt.Mark>create(class_2960.method_60654(CorrectedDropReceipt.ID),b->b.persistent(CorrectedDropReceipt.CODEC).copyOnDeath());need(CorrectedDropReceipt.descriptor(type));
  long now=(1L<<33)+100;var scope=new CorrectedDropReceipt.Scope(u(1),u(2),u(3),u(4),u(5),CorrectedDropBook.STAGE,CorrectedDropBook.GEOMETRY,CorrectedDropBook.PACKSET,"a".repeat(64),3,now,now+40);
  String common="origins:drop_shared_glacial_shard",rare="origins:drop_f028_scentstone_nodule",foreign="origins:drop_f001_basalt_knuckle";
  var claim=new CorrectedDropReceipt.Claim("b".repeat(64),"c".repeat(64),"d".repeat(64),"F028","cobblemon:swinub","articuno","frostpine-hollow/bed-01",7,CorrectedDropInventory.hexid(u(6)),CorrectedDropInventory.hexid(u(7)),CorrectedDropInventory.hexid(u(8)),CorrectedDropBook.POLICY,CorrectedDropBook.INDEX);
  var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);before[4]=index.decode(common,reg).method_46651(63);before[40]=index.decode(foreign,reg);
  var quote=new CorrectedDropReceipt.Quote(claim,List.of(rare,common));var p=CorrectedDropReceipt.propose(scope,quote,before,0,index,reg);need(p!=null&&scope.matches(p.common(),CorrectedDropReceipt.planSha(p.mark())));
  need(p.after()[0].method_7947()==1&&class_1799.method_7973(p.after()[0],index.decode(rare,reg))&&p.after()[4].method_7947()==64&&class_1799.method_7973(p.after()[40],before[40])&&before[4].method_7947()==63);
  need(CorrectedDropInventory.same(p.after(),CorrectedDropReceipt.project(p.mark(),before,index,reg)));
  var full=new class_1799[41];Arrays.fill(full,index.decode(foreign,reg).method_46651(64));full[4]=before[4];need(CorrectedDropReceipt.propose(scope,quote,full,0,index,reg)==null);
  need(CorrectedDropReceipt.propose(scope,new CorrectedDropReceipt.Quote(claim,List.of(foreign)),before,0,index,reg)==null&&CorrectedDropReceipt.propose(scope,new CorrectedDropReceipt.Quote(claim,List.of()),before,0,index,reg)==null);
  var root=saved(p.mark(),p.after(),reg);need(p.mark().equals(CorrectedDropReceipt.read(root,reg))&&CorrectedDropReceipt.readback(p.mark(),root,p.after(),reg));
  var wrong=before.clone();wrong[40]=class_1799.field_8037;need(CorrectedDropReceipt.project(p.mark(),wrong,index,reg)==null);
  var mutated=root.method_10553();mutated.method_10569("SelectedItemSlot",1);need(!CorrectedDropReceipt.readback(p.mark(),mutated,p.after(),reg));
  need(CorrectedDropNativeWriter.candidate(false,null,null,null,null,null,null)==null);
  if(args.length>1){Path out=Path.of(args[1]);Files.createDirectories(out);Files.write(out.resolve("drop-plan.json"),CorrectedDropReceipt.canonical(p.mark(),null,-1));Files.write(out.resolve("drop-receipt.json"),CorrectedDropReceipt.canonical(p.mark(),"e".repeat(64),now+4));}
  System.out.println("PASS "+n+" exact corrected DROP canonical 153 native codec, two-row merge/empty placement, full bag/foreign/empty refusal, same-file marker and all41 readback; detached only");
 }
}
