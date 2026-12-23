package origins.nativeproof;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Exact Python sort_keys/separators ASCII wire for new origin ACK, spool
 * and gate documents, including explicit booleans, # score holders and
 * canonical Base64. Historical restrictive native codecs remain unchanged. */
final class CorrectedOriginWire {
 private static final Gson GSON=new GsonBuilder().disableHtmlEscaping().create();
 private CorrectedOriginWire(){}
 static byte[] canonical(Object o){return json(o).getBytes(StandardCharsets.US_ASCII);}
 private static String json(Object o){
  if(o==null)return "null";
  if(o instanceof String s){if(s.length()>1_000_000||s.chars().anyMatch(c->c<32||c>126))throw new IllegalArgumentException("bounded ASCII native origin value");return GSON.toJson(s);}
  if(o instanceof Integer||o instanceof Long||o instanceof Boolean)return o.toString();
  if(o instanceof List<?> list){var out=new StringJoiner(",","[","]");for(var v:list)out.add(json(v));return out.toString();}
  if(o instanceof Map<?,?> map){var sorted=new TreeMap<String,Object>();for(var e:map.entrySet()){if(!(e.getKey() instanceof String key)||sorted.containsKey(key))throw new IllegalArgumentException("exact string origin field");sorted.put(key,e.getValue());}var out=new StringJoiner(",","{","}");for(var e:sorted.entrySet())out.add(json(e.getKey())+":"+json(e.getValue()));return out.toString();}
  throw new IllegalArgumentException("wrong native origin wire value");
 }
}
