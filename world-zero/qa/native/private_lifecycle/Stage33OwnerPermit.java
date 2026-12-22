package origins.qa.lifecycle;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;

/** Exact coordinator-signed cross-lane lock, not an inventory writer authorization by itself. */
final class Stage33OwnerPermit {
    static final String SCHEMA="origins/stage33-owner-fence/1";
    static final String STAGE=Stage33RuntimeComposition.STAGE;
    static final Set<String> LANES=Set.of("GEAR","GEAR_CRAFT","DROP","XP","TALENT","CAPTURE_STOCK","WORKSHOP","HARVEST","FIELD_USE","TITLE_TRANSFER","CAPTURE_BARTER","BOND","DUNGEON_REWARD","COOK","TOOL_ISSUE","ALCHEMY","FOOD_HARVEST","ALCHEMY_USE","FISHING");
    private static final byte[] DOMAIN=(SCHEMA+"\0PERMIT\0").getBytes(StandardCharsets.US_ASCII);
    private static final Gson GSON=new Gson();
    record Plan(UUID world,UUID deployment,UUID owner,UUID session,UUID nonce,String lane,long revision,long observed,long expires,String intent){
        boolean valid(){
            var ids=Arrays.asList(world,deployment,owner,session,nonce);
            return ids.stream().allMatch(Stage33OwnerPermit::uuid)&&new HashSet<>(ids).size()==5&&LANES.contains(lane)&&revision>0&&observed>=0&&expires>=observed&&expires-observed<=80&&hash(intent);
        }
        Map<String,Object> fields(){
            var m=new TreeMap<String,Object>();m.put("schema",SCHEMA);m.put("stage",STAGE);
            m.put("world",world.toString());m.put("deployment",deployment.toString());m.put("owner",owner.toString());
            m.put("session",session.toString());m.put("nonce",nonce.toString());m.put("lane",lane);m.put("revision",revision);m.put("observed",observed);m.put("expires",expires);m.put("intent",intent);return m;
        }
    }
    record Permit(Plan plan,String phase,long tick,String receipt){
        boolean valid(){
            if(plan==null||!plan.valid()||tick<plan.observed)return false;
            return switch(phase){
                case "RESERVED","STARTED" -> tick<=plan.expires&&receipt==null;
                case "SETTLED" -> hash(receipt);
                case "EXPIRED" -> tick==plan.expires&&receipt==null;
                default -> false;
            };
        }
        byte[] canonical(){
            if(!valid())throw new IllegalArgumentException("invalid stage owner fence");
            var m=new TreeMap<String,Object>();m.put("plan",plan.fields());m.put("phase",phase);m.put("tick",tick);if(receipt!=null)m.put("receipt",receipt);
            return GSON.toJson(m).getBytes(StandardCharsets.US_ASCII);
        }
    }
    private static boolean uuid(UUID u){return u!=null&&(u.getLeastSignificantBits()!=0||u.getMostSignificantBits()!=0);}
    static boolean hash(String s){return s!=null&&s.matches("[a-f0-9]{64}")&&!s.equals("0".repeat(64));}
    private static String text(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException("not string");return v.getAsString();}
    private static long number(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("not canonical integer");return Long.parseLong(v.getAsString());}
    private static UUID id(JsonObject o,String k){String s=text(o,k);UUID u=UUID.fromString(s);if(!s.equals(u.toString())||!uuid(u))throw new IllegalArgumentException("bad UUID");return u;}
    static Permit decode(byte[] raw){
        if(raw==null||raw.length<1||raw.length>4096)return null;
        try{
            var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
            String phase=text(o,"phase");
            if(!o.keySet().equals(phase.equals("SETTLED")?Set.of("plan","phase","tick","receipt"):Set.of("plan","phase","tick")))return null;
            var p=o.getAsJsonObject("plan");
            if(p==null||!p.keySet().equals(Set.of("schema","stage","world","deployment","owner","session","nonce","lane","revision","observed","expires","intent"))||
                !SCHEMA.equals(text(p,"schema"))||!STAGE.equals(text(p,"stage")))return null;
            var plan=new Plan(id(p,"world"),id(p,"deployment"),id(p,"owner"),id(p,"session"),id(p,"nonce"),text(p,"lane"),number(p,"revision"),number(p,"observed"),number(p,"expires"),text(p,"intent"));
            var q=new Permit(plan,phase,number(o,"tick"),phase.equals("SETTLED")?text(o,"receipt"):null);
            return q.valid()&&Arrays.equals(raw,q.canonical())?q:null;
        }catch(RuntimeException refused){return null;}
    }
    static Permit verify(byte[] raw,byte[] seal,SecretKey key){
        if(raw==null||raw.length<1||raw.length>4096||seal==null||seal.length!=32||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)return null;
        try{var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update(DOMAIN);if(!MessageDigest.isEqual(seal,mac.doFinal(raw)))return null;return decode(raw);}
        catch(Exception refused){return null;}
    }
    private Stage33OwnerPermit(){}
}
