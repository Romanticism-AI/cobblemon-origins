package origins.wilddrops;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentTargetImpl;
import net.minecraft.*;

/** Exact non-DROP persistent Fabric attachment custody projection. Every native
 * persistent codec must encode successfully (never silently skip an attachment).
 * NBT types and ordered lists survive the digest; only compound key order is sorted. */
final class CorrectedDropCustody{
 private static final String DOMAIN="origins/corrected-drop-other-persistent-custody/1";
 private static class_2520 encode(AttachmentType<?> type,Object value,class_7225.class_7874 registry){
  return encodeTyped(type,value,registry);
 }
 @SuppressWarnings("unchecked")
 private static <T> class_2520 encodeTyped(AttachmentType<T> type,Object value,class_7225.class_7874 registry){
  return type.persistenceCodec().encodeStart(registry.method_57093(class_2509.field_11560),(T)value).getOrThrow();
 }
 static String actual(class_3218 world,class_3222 actor){
  try{
   if(world==null||actor==null||actor.method_37908()!=world||!world.method_8503().method_18854()||!(((Object)actor) instanceof AttachmentTargetImpl target))return null;
   var map=target.fabric_getAttachments();var compound=new class_2487();
   if(map!=null)for(var e:map.entrySet()){
    var type=e.getKey();if(type==null||e.getValue()==null)return null;String id=type.identifier().toString();
    if(type.persistenceCodec()==null||CorrectedDropReceipt.ID.equals(id))continue;
    if(!id.matches("[a-z0-9_.-]+:[a-z0-9_./-]+")||compound.method_10545(id))return null;
    compound.method_10566(id,encode(type,e.getValue(),world.method_30349()));
   }
   return digest(compound);
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 static String saved(class_2487 root,UUID owner){
  if(root==null||owner==null||!root.method_25928("UUID")||!owner.equals(root.method_25926("UUID")))return null;
  if(root.method_10545("fabric:attachments")&&!root.method_10573("fabric:attachments",10))return null;
  var copy=root.method_10562("fabric:attachments").method_10553();copy.method_10551(CorrectedDropReceipt.ID);return digest(copy);
 }
 private static void value(DataOutputStream out,class_2520 v,int depth)throws IOException{
  if(v==null||depth>64||v.method_47988()>8*1024*1024)throw new IOException("bounded exact custody");
  out.writeByte(v.method_10711());
  if(v instanceof class_2487 c){var keys=new TreeSet<>(c.method_10541());out.writeInt(keys.size());for(var k:keys){out.writeUTF(k);value(out,c.method_10580(k),depth+1);}}
  else if(v instanceof class_2499 list){out.writeInt(list.size());for(var e:list)value(out,e,depth+1);}
  else v.method_10713(out);
 }
 static String digest(class_2487 compound){
  try{
   if(compound==null||compound.method_47988()>8*1024*1024)return null;
   var bytes=new ByteArrayOutputStream();try(var out=new DataOutputStream(bytes)){out.write((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));value(out,compound,0);}
   return bytes.size()>8*1024*1024?null:CorrectedDropBook.hash(bytes.toByteArray());
  }catch(IOException|RuntimeException|LinkageError denied){return null;}
 }
}
