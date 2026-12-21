package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import javax.crypto.*;
/** HMAC transport only, public paths need private-constructor actual native event token. */
public final class RenewableBattleReceiptSeal {
    static final String DOMAIN="ORIGINS-RENEWABLE-NATIVE-BATTLE-V1";
    private RenewableBattleReceiptSeal(){}
    public static byte[] sealStart(RenewableNativeBattleBridge.Started start,SecretKey key)throws GeneralSecurityException{
        if(start==null)throw new IllegalStateException("missing actual native accepted start");
        return start.remember(encode("ACTUAL_NATIVE_BATTLE_ACCEPTED",start.scopeFields(),start.fields(),start.tick(),key));
    }
    public static byte[] sealTerminal(RenewableNativeBattleBridge.Terminal end,SecretKey key)throws GeneralSecurityException{
        if(end==null)throw new IllegalStateException("missing actual native terminal");
        return end.remember(encode("EXACT_NATIVE_TERMINAL",end.scopeFields(),end.fields(),end.tick(),key));
    }
    public static byte[] sealSurvived(RenewableNativeBattleBridge.Survived survived,SecretKey key)throws GeneralSecurityException{
        if(survived==null)throw new IllegalStateException("missing actual later native surviving idle proof");
        return survived.remember(encode("NATIVE_ORIGINAL_STILL_ALIVE_IDLE",survived.scopeFields(),survived.fields(),survived.tick(),key));
    }
    static String hex(UUID u){return u.toString().replace("-","");}
    static String sha(String text)throws GeneralSecurityException{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.US_ASCII)));
    }
    private static String atom(Object value){
        if(value instanceof Long||value instanceof Integer)return value.toString();
        if(value instanceof String s&&s.matches("[A-Za-z0-9_:/.-]{1,150}"))return "\""+s+"\"";
        throw new IllegalArgumentException("noncanonical native receipt value");
    }
    private static String json(Map<String,Object> values){
        StringJoiner join=new StringJoiner(",","{","}");
        for(var e:new TreeMap<>(values).entrySet())join.add(atom(e.getKey())+":"+atom(e.getValue()));
        return join.toString();
    }
    static String context(String kind,Map<String,Object> scope,Map<String,Object> fields)throws GeneralSecurityException{
        return sha("["+atom(kind)+","+json(scope)+","+json(fields)+"]");
    }
    private static byte[] encode(String kind,Map<String,Object> scope,Map<String,Object> fields,long tick,SecretKey key)throws GeneralSecurityException{
        if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)
            throw new IllegalStateException("exact separate 32-byte native evidence key required");
        String ctx=context(kind,scope,fields);
        String serial=sha(DOMAIN+"\u0000"+kind+"\u0000"+ctx);
        String body=String.join("\t",DOMAIN,kind,serial,ctx,Long.toString(tick));
        Mac mac=Mac.getInstance("HmacSHA256");mac.init(key);
        byte[] raw=body.getBytes(StandardCharsets.US_ASCII);
        return (body+"\t"+HexFormat.of().formatHex(mac.doFinal(raw))+"\n").getBytes(StandardCharsets.US_ASCII);
    }
}
