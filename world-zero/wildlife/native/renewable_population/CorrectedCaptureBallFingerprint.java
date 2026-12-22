package origins.nativeproof;
import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.*;
/** Count-one native item codec fingerprint shared with independent paid Ball issuer. */
public final class CorrectedCaptureBallFingerprint {
 private CorrectedCaptureBallFingerprint(){}
 static String canonical(JsonElement e){if(e.isJsonObject()){var keys=new TreeSet<>(e.getAsJsonObject().keySet());var j=new StringJoiner(",","{","}");for(var k:keys)j.add(new JsonPrimitive(k)+":"+canonical(e.getAsJsonObject().get(k)));return j.toString();}if(e.isJsonArray()){var j=new StringJoiner(",","[","]");for(var v:e.getAsJsonArray())j.add(canonical(v));return j.toString();}return e.toString();}
 static String digest(JsonElement e){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(("ORIGINS-STAGE33-CORRECTED-POKE-BALL-UNIT-V1\0"+canonical(e)).getBytes(StandardCharsets.UTF_8)));}catch(Exception ex){throw new IllegalStateException(ex);}}
 public static String fingerprint(class_1799 item,class_7225.class_7874 registry){try{if(item==null||item.method_7960()||registry==null)return null;var copy=item.method_7972();copy.method_7939(1);var json=class_1799.field_24671.encodeStart(class_6903.method_46632(JsonOps.INSTANCE,registry),copy).getOrThrow();if(!json.isJsonObject()||!"cobblemon:poke_ball".equals(json.getAsJsonObject().get("id").getAsString()))return null;return digest(json);}catch(RuntimeException|LinkageError denied){return null;}}
}
