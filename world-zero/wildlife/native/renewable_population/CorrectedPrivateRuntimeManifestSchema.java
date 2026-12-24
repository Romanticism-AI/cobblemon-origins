package origins.nativeproof;
import java.lang.reflect.*;
import java.nio.file.Path;
import java.security.PublicKey;
import javax.crypto.SecretKey;
import java.util.*;
/** Data-only JSON schema export. Reflection sees exact typed record fields;
 * no provider, private key file, native actor or permit is opened. */
public final class CorrectedPrivateRuntimeManifestSchema{
 private static Map<String,Object> obj(String t){return Map.of("type",t);}
 private static Map<String,Object> fileRef(String desc){
  return Map.of("type","object","description",desc,"required",List.of("path","sha256"),"additionalProperties",false,"properties",Map.of("path",Map.of("type","string","pattern","^/"),"sha256",Map.of("type","string","pattern","^[0-9a-f]{64}$")));
 }
 private static final Set<String> OPTIONAL=Set.of("classField","classFieldV3","fieldRetaliation","support","abra","signatureReview","fieldCooldown","retirement","fishing","unreturned");
 private static final Set<String> FORBIDDEN=Set.of("parties","fieldWrites","defense");
 static Map<String,Object> schema(Type type,Set<Type> path){
  if(type==String.class)return obj("string");if(type==boolean.class||type==Boolean.class)return obj("boolean");if(type==long.class||type==Long.class||type==int.class||type==Integer.class)return obj("integer");
  if(type==UUID.class)return Map.of("type","string","format","uuid");
  if(type==Path.class)return Map.of("type","string","pattern","^/","description","Absolute normalized actual operator path");
  if(type==byte[].class)return fileRef("Independently pinned private mode0600 data bytes");
  if(type==SecretKey.class)return fileRef("Private mode0600 exact nonzero 32-byte HMAC key");
  if(type==PublicKey.class)return fileRef("Pinned private file containing Ed25519 public DER");
  if(type instanceof ParameterizedType p){
   var raw=p.getRawType();var args=p.getActualTypeArguments();
   if(raw==Map.class){if(args[0]!=String.class)throw new IllegalArgumentException("non-string map key");return Map.of("type","object","additionalProperties",schema(args[1],path));}
   if(raw==Set.class||raw==List.class)return Map.of("type","array","items",schema(args[0],path),"uniqueItems",raw==Set.class);
  }
  if(type instanceof Class<?> c&&c.isRecord()){
   if(!path.add(type))throw new IllegalArgumentException("recursive operator record");var fields=new TreeMap<String,Object>();var required=new ArrayList<String>();
   for(var f:c.getRecordComponents()){String n=f.getName();required.add(n);if(FORBIDDEN.contains(n)){fields.put(n,obj("null"));continue;}var s=schema(f.getGenericType(),path);if(c==CorrectedPrivateRuntimeManifest.Fishing.class&&n.equals("keys")){var keys=new TreeMap<String,Object>();for(String key:List.of("request","ack","cue","ready","actor","prepared","spawn","entity","empty","xp","terminal","physical"))keys.put(key,fileRef("Independent exact nonzero 32-byte Fishing key"));s=Map.of("type","object","properties",keys,"required",List.copyOf(keys.keySet()),"additionalProperties",false);}fields.put(n,OPTIONAL.contains(n)?Map.of("anyOf",List.of(obj("null"),s)):s);}
   path.remove(type);return Map.of("type","object","additionalProperties",false,"required",required,"properties",fields);
  }
  throw new IllegalArgumentException("unsupported private data shape: "+type.getTypeName());
 }
 private static com.google.gson.JsonElement ordered(com.google.gson.JsonElement e){
  if(e.isJsonObject()){var o=new com.google.gson.JsonObject();for(String k:new TreeSet<>(e.getAsJsonObject().keySet()))o.add(k,ordered(e.getAsJsonObject().get(k)));return o;}
  if(e.isJsonArray()){var a=new com.google.gson.JsonArray();for(var v:e.getAsJsonArray())a.add(ordered(v));return a;}return e;
 }
 public static void main(String[] args){
  var root=new TreeMap<String,Object>(schema(CorrectedPrivateRuntimeManifest.Document.class,new HashSet<>()));root.put("$schema","https://json-schema.org/draft/2020-12/schema");root.put("title","ORIGINS exact private operator data (no activation)");
  var gson=new com.google.gson.GsonBuilder().setPrettyPrinting().create();System.out.println(gson.toJson(ordered(gson.toJsonTree(root))));
 }
}
